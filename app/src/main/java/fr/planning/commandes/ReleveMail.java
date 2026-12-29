package fr.planning.commandes;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/**
 * Relevé automatique des commandes dans la boîte mail (Free par défaut : imap.free.fr:993).
 *   - Tâche Android (JobScheduler) toutes les heures, quand le téléphone a Internet, même après un redémarrage.
 *   - Les PDF trouvés (pièces jointes des messages des expéditeurs choisis) sont rangés dans
 *     files/commandes_mail/ ; une notification « Nouvelle commande » est affichée.
 *   - À l'ouverture de l'application, la page les reprend (Android.commandesMail) et les importe
 *     comme un bulletin ajouté à la main ; ils sont alors effacés (Android.commandesMailTraitees).
 * Réglages dans les préférences « mail » ; mot de passe chiffré (CoffreMail).
 */
public class ReleveMail extends JobService {

    /** Fonction présente seulement dans la version « mail » (PlanningCommandes-mail.apk, build.gradle).
     *  Version « manuel » : rien n'est relevé, et une tâche laissée par la version mail est annulée. */
    static final boolean ACTIF = BuildConfig.RELEVE_MAIL;
    static final String PREFS = "mail";
    static final int ID_TACHE = 42, ID_NOTIF = 43;
    static final String CANAL = "commandes";
    static final String ACTION_COMMANDES = "fr.planning.commandes.COMMANDES_MAIL";
    static final String SERVEUR_DEFAUT = "imap.free.fr";
    static final int PORT_DEFAUT = 993;
    private static final Object VERROU = new Object();

    @Override
    public boolean onStartJob(final JobParameters params) {
        if (!ACTIF) {
            programmer(getApplicationContext());           // version manuelle : la tâche s'annule
            return false;
        }
        new Thread(() -> {
            Context c = getApplicationContext();
            if (prefs(c).getBoolean("actif", false)) relever(c);
            if (AccusesDII.aSuivre(c)) AccusesDII.verifier(c, true);      // accusés des DII envoyées
            else programmer(c);                                             // plus rien à suivre : la tâche s'arrête si besoin
            jobFinished(params, false);
        }).start();
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters params) {
        return true;                      // interrompu (plus de réseau…) : réessayer plus tard
    }

    static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static File dossier(Context c) {
        File d = new File(c.getFilesDir(), "commandes_mail");
        if (!d.exists()) d.mkdirs();
        return d;
    }

    static List<String> expediteurs(SharedPreferences p) {
        List<String> l = new ArrayList<>();
        for (String e : p.getString("expediteurs", "").split("[\\n,;]+")) if (!e.trim().isEmpty()) l.add(e.trim());
        return l;
    }

    /** Réglages pour la page (sans le mot de passe). */
    static JSONObject reglages(Context c) {
        SharedPreferences p = prefs(c);
        JSONObject o = new JSONObject();
        try {
            o.put("actif", p.getBoolean("actif", false));
            o.put("adresse", p.getString("adresse", ""));
            o.put("serveur", p.getString("serveur", SERVEUR_DEFAUT));
            o.put("port", p.getInt("port", PORT_DEFAUT));
            o.put("smtp", p.getString("smtp", ""));
            o.put("portSmtp", p.getInt("port_smtp", 465));
            o.put("expediteurs", new JSONArray(expediteurs(p)));
            o.put("motDePasse", !p.getString("mdp", "").isEmpty());
            o.put("etat", p.getString("etat", ""));
            o.put("enAttente", enAttente(c).length);
        } catch (org.json.JSONException e) {
            // impossible
        }
        return o;
    }

    /** Enregistre les réglages venus de la page ; « motDePasse » vide = inchangé. */
    static void enregistrer(Context c, JSONObject o) throws Exception {
        SharedPreferences p = prefs(c);
        SharedPreferences.Editor ed = p.edit();
        String adresse = o.optString("adresse", "").trim();
        if (!adresse.equalsIgnoreCase(p.getString("adresse", ""))) {    // autre boîte : on repart de zéro
            ed.remove("uidvalidite").remove("dernier_uid");
        }
        ed.putString("adresse", adresse);
        String serveur = o.optString("serveur", "").trim();
        ed.putString("serveur", serveur.isEmpty() ? SERVEUR_DEFAUT : serveur);
        ed.putInt("port", o.optInt("port", PORT_DEFAUT) > 0 ? o.optInt("port", PORT_DEFAUT) : PORT_DEFAUT);
        if (o.has("smtp")) ed.putString("smtp", o.optString("smtp", "").trim());           // envoi des confirmations
        if (o.optInt("portSmtp", 0) > 0) ed.putInt("port_smtp", o.optInt("portSmtp", 465));
        JSONArray ex = o.optJSONArray("expediteurs");
        StringBuilder b = new StringBuilder();
        if (ex != null) for (int i = 0; i < ex.length(); i++) {
            String e = ex.optString(i, "").trim();
            if (!e.isEmpty()) b.append(e).append('\n');
        }
        ed.putString("expediteurs", b.toString().trim());
        ed.putBoolean("actif", ACTIF && o.optBoolean("actif", false));
        String mdp = o.optString("motDePasse", "");
        if (!mdp.isEmpty()) ed.putString("mdp", CoffreMail.chiffrer(mdp));
        if (o.optBoolean("oublier", false)) ed.remove("mdp").putBoolean("actif", false);
        ed.apply();
        programmer(c);
    }

    /** Tâche toutes les heures si le relevé est activé, sinon annulée. */
    static void programmer(Context c) {
        JobScheduler js = (JobScheduler) c.getSystemService(Context.JOB_SCHEDULER_SERVICE);
        if (js == null) return;
        SharedPreferences p = prefs(c);
        if (!ACTIF || (!p.getBoolean("actif", false) && !AccusesDII.aSuivre(c))) {
            js.cancel(ID_TACHE);
            return;
        }
        JobInfo info = new JobInfo.Builder(ID_TACHE, new ComponentName(c, ReleveMail.class))
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPeriodic(60 * 60 * 1000L)
                .setPersisted(true)                          // garde la tâche après un redémarrage
                .build();
        js.schedule(info);
    }

    /** Relève la boîte ; renvoie {ok, texte, nouveaux}. Ne lance jamais d'exception. */
    static JSONObject relever(Context c) {
        synchronized (VERROU) {
            SharedPreferences p = prefs(c);
            JSONObject res = new JSONObject();
            String heure = new SimpleDateFormat("dd/MM HH:mm", Locale.FRANCE).format(new Date());
            String texte;
            int nouveaux = 0;
            boolean ok = false;
            try {
                String adresse = p.getString("adresse", ""), mdpChiffre = p.getString("mdp", "");
                if (adresse.isEmpty() || mdpChiffre.isEmpty()) throw new IOException("adresse ou mot de passe manquant");
                List<String> exp = expediteurs(p);
                if (exp.isEmpty()) throw new IOException("aucun expéditeur indiqué");
                String mdp;
                try {
                    mdp = CoffreMail.dechiffrer(mdpChiffre);
                } catch (Exception e) {                    // copie restaurée sur un autre téléphone…
                    throw new IOException("mot de passe à ressaisir dans les réglages");
                }
                CourrierImap.Resultat r = new CourrierImap().relever(p.getString("serveur", SERVEUR_DEFAUT),
                        p.getInt("port", PORT_DEFAUT), adresse, mdp, exp,
                        p.getLong("uidvalidite", 0), p.getLong("dernier_uid", 0));
                File d = dossier(c);
                int k = 0;
                for (CourrierImap.Piece piece : r.pieces) {
                    File f = new File(d, piece.uid + "-" + (k++) + "-" + piece.nom);
                    try (FileOutputStream out = new FileOutputStream(f)) {
                        out.write(piece.octets);
                    }
                    // à côté du PDF : de quoi répondre à l'expéditeur (confirmation de réception)
                    try (FileOutputStream out = new FileOutputStream(infos(f))) {
                        JSONObject x = new JSONObject();
                        x.put("expediteur", piece.repondreA);
                        x.put("messageId", piece.messageId);
                        x.put("sujet", piece.sujet);
                        x.put("date", piece.date);
                        out.write(x.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                    } catch (Exception e) {
                        // sans ces infos, la confirmation proposera les expéditeurs réglés
                    }
                    nouveaux++;
                }
                p.edit().putLong("uidvalidite", r.uidValidite).putLong("dernier_uid", r.dernierUid).apply();
                texte = "Relevé le " + heure + " : " + (nouveaux == 0 ? "aucune nouvelle commande"
                        : nouveaux + (nouveaux > 1 ? " nouvelles commandes" : " nouvelle commande"));
                ok = true;
            } catch (Exception e) {
                String m = e.getMessage();
                if (e instanceof java.net.UnknownHostException) m = "pas d'Internet ou serveur introuvable";
                else if (e instanceof java.net.SocketTimeoutException) m = "le serveur ne répond pas";
                texte = "Relevé le " + heure + " : échec (" + (m == null || m.isEmpty() ? e.getClass().getSimpleName() : m) + ")";
            }
            p.edit().putString("etat", texte).apply();
            if (nouveaux > 0) notifier(c, nouveaux);
            try {
                res.put("ok", ok);
                res.put("texte", texte);
                res.put("nouveaux", nouveaux);
            } catch (org.json.JSONException e) {
                // impossible
            }
            return res;
        }
    }

    /**
     * « Trouver les expéditeurs » : qui envoie des bulletins dans cette boîte ? Réglages venus de la page
     * ({adresse, motDePasse, serveur, port}) ; mot de passe vide = celui enregistré (même adresse).
     * Renvoie {ok, texte, expediteurs: [{adresse, nom, nb, dernier}]}. Ne lance jamais d'exception.
     */
    static JSONObject chercherExpediteurs(Context c, JSONObject o) {
        JSONObject res = new JSONObject();
        try {
            SharedPreferences p = prefs(c);
            String adresse = o.optString("adresse", "").trim();
            String mdp = o.optString("motDePasse", "");
            if (adresse.isEmpty()) throw new IOException("indiquez d'abord l'adresse mail");
            if (mdp.isEmpty()) {
                String chiffre = p.getString("mdp", "");
                if (chiffre.isEmpty() || !adresse.equalsIgnoreCase(p.getString("adresse", "")))
                    throw new IOException("indiquez d'abord le mot de passe de la boîte");
                try {
                    mdp = CoffreMail.dechiffrer(chiffre);
                } catch (Exception e) {
                    throw new IOException("mot de passe à ressaisir");
                }
            }
            String serveur = o.optString("serveur", "").trim();
            int port = o.optInt("port", PORT_DEFAUT) > 0 ? o.optInt("port", PORT_DEFAUT) : PORT_DEFAUT;
            List<CourrierImap.Expediteur> l = new CourrierImap().chercherExpediteurs(
                    serveur.isEmpty() ? SERVEUR_DEFAUT : serveur, port, adresse, mdp);
            JSONArray a = new JSONArray();
            for (CourrierImap.Expediteur e : l) {
                JSONObject x = new JSONObject();
                x.put("adresse", e.adresse);
                x.put("nom", e.nom);
                x.put("nb", e.nb);
                x.put("dernier", e.dernier);
                a.put(x);
            }
            res.put("ok", true);
            res.put("expediteurs", a);
            res.put("texte", l.isEmpty() ? "Aucun message avec un bulletin de commande (PDF « bulletin de commande » ou « contrairement ») dans les 12 derniers mois."
                    : l.size() + (l.size() > 1 ? " expéditeurs trouvés." : " expéditeur trouvé."));
        } catch (Exception e) {
            String m = e.getMessage();
            if (e instanceof java.net.UnknownHostException) m = "pas d'Internet ou serveur introuvable";
            else if (e instanceof java.net.SocketTimeoutException) m = "le serveur ne répond pas";
            try {
                res.put("ok", false);
                res.put("texte", "Recherche impossible : " + (m == null || m.isEmpty() ? e.getClass().getSimpleName() : m));
                res.put("expediteurs", new JSONArray());
            } catch (org.json.JSONException ignore) {
                // impossible
            }
        }
        return res;
    }

    /**
     * Commandes manquantes : recherche approfondie dans tous les dossiers de la boîte (réglages enregistrés).
     * o = {depuis: "AAAA-MM-JJ", connus: [empreintes déjà importées]}. Les PDF trouvés vont dans le dossier des
     * commandes en attente (« 0-n-nom »), avec « verifier » dans leurs infos s'ils n'ont pas un nom de bulletin.
     * Renvoie {ok, texte, nouveaux, examines, deja, limite, dossiers [{nom, messages, trouves}], autres [{adresse, nb}]}.
     */
    static JSONObject rechercherManquantes(Context c, JSONObject o) {
        synchronized (VERROU) {
            JSONObject res = new JSONObject();
            try {
                SharedPreferences p = prefs(c);
                String adresse = p.getString("adresse", ""), mdpChiffre = p.getString("mdp", "");
                if (adresse.isEmpty() || mdpChiffre.isEmpty()) throw new IOException("réglez d'abord la boîte mail (adresse et mot de passe)");
                List<String> exp = expediteurs(p);
                if (exp.isEmpty()) throw new IOException("aucun expéditeur indiqué");
                String mdp;
                try {
                    mdp = CoffreMail.dechiffrer(mdpChiffre);
                } catch (Exception e) {
                    throw new IOException("mot de passe à ressaisir dans les réglages");
                }
                long depuis;
                try {
                    depuis = new SimpleDateFormat("yyyy-MM-dd", Locale.FRANCE).parse(o.optString("depuis", "")).getTime();
                } catch (Exception e) {
                    depuis = System.currentTimeMillis() - 365L * 86400000L;
                }
                java.util.Set<String> connus = new java.util.HashSet<>();
                JSONArray a = o.optJSONArray("connus");
                if (a != null) for (int i = 0; i < a.length(); i++) connus.add(a.optString(i));
                CourrierImap.Recherche r = new CourrierImap().rechercher(p.getString("serveur", SERVEUR_DEFAUT),
                        p.getInt("port", PORT_DEFAUT), adresse, mdp, exp, depuis, connus);
                File d = dossier(c);
                int k = 0;
                for (CourrierImap.Piece piece : r.pieces) {
                    File f = new File(d, String.format(Locale.ROOT, "0-%04d-%s", k++, piece.nom));
                    try (FileOutputStream out = new FileOutputStream(f)) {
                        out.write(piece.octets);
                    }
                    try (FileOutputStream out = new FileOutputStream(infos(f))) {
                        JSONObject x = new JSONObject();
                        x.put("expediteur", piece.repondreA);
                        x.put("messageId", piece.messageId);
                        x.put("sujet", piece.sujet);
                        x.put("date", piece.date);
                        x.put("dossier", piece.dossier);
                        if (!piece.nomOk) x.put("verifier", true);
                        out.write(x.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                    } catch (Exception e) {
                        // sans ces infos, la confirmation proposera les expéditeurs réglés
                    }
                }
                JSONArray ds = new JSONArray();
                for (int i = 0; i < r.dossiers.size(); i++) {
                    JSONObject x = new JSONObject();
                    x.put("nom", r.dossiers.get(i));
                    x.put("messages", r.messages.get(i));
                    x.put("trouves", r.trouves.get(i));
                    ds.put(x);
                }
                JSONArray au = new JSONArray();
                for (java.util.Map.Entry<String, Integer> e : r.autres.entrySet()) {
                    JSONObject x = new JSONObject();
                    x.put("adresse", e.getKey());
                    x.put("nb", e.getValue());
                    au.put(x);
                }
                res.put("ok", true);
                res.put("nouveaux", r.pieces.size());
                res.put("examines", r.examines);
                res.put("deja", r.deja);
                res.put("limite", r.limite);
                res.put("dossiers", ds);
                res.put("autres", au);
                res.put("texte", "");
            } catch (Exception e) {
                String m = e.getMessage();
                if (e instanceof java.net.UnknownHostException) m = "pas d'Internet ou serveur introuvable";
                else if (e instanceof java.net.SocketTimeoutException) m = "le serveur ne répond pas";
                try {
                    res.put("ok", false);
                    res.put("texte", "Recherche impossible : " + (m == null || m.isEmpty() ? e.getClass().getSimpleName() : m));
                } catch (org.json.JSONException ignore) {
                    // impossible
                }
            }
            return res;
        }
    }

    /** PDF reçus et pas encore importés, du plus ancien au plus récent. */
    /** Infos du mail reçu (expéditeur, Message-ID, sujet), gardées à côté du PDF : « <pdf>.json ». */
    static File infos(File pdf) {
        return new File(pdf.getPath() + ".json");
    }

    static JSONObject lireInfos(File pdf) {
        File f = infos(pdf);
        if (!f.exists()) return new JSONObject();
        try (java.io.FileInputStream in = new java.io.FileInputStream(f)) {
            java.io.ByteArrayOutputStream b = new java.io.ByteArrayOutputStream();
            byte[] bloc = new byte[4096];
            int n;
            while ((n = in.read(bloc)) > 0) b.write(bloc, 0, n);
            return new JSONObject(new String(b.toByteArray(), java.nio.charset.StandardCharsets.UTF_8));
        } catch (Exception e) {
            return new JSONObject();
        }
    }

    /**
     * Confirmation de réception envoyée par l'application (SMTP), avec l'adresse et le mot de passe du relevé.
     * @param o {a, sujet, corps, enReponseA}. Renvoie {ok, texte}. Ne lève jamais d'exception.
     */
    static JSONObject confirmer(Context c, JSONObject o) {
        JSONObject res = new JSONObject();
        boolean ok = false;
        String texte;
        try {
            if (!ACTIF) throw new IOException("envoi direct seulement dans la version « mail »");
            SharedPreferences p = prefs(c);
            String adresse = p.getString("adresse", ""), mdpChiffre = p.getString("mdp", "");
            if (adresse.isEmpty() || mdpChiffre.isEmpty()) throw new IOException("adresse ou mot de passe de la boîte non enregistré (Réglages › Commandes par mail)");
            String mdp;
            try {
                mdp = CoffreMail.dechiffrer(mdpChiffre);
            } catch (Exception e) {
                throw new IOException("mot de passe à ressaisir dans les réglages");
            }
            String smtp = p.getString("smtp", "");
            if (smtp.isEmpty()) throw new IOException("serveur d'envoi (SMTP) non réglé (Réglages › Commandes par mail)");
            String a = o.optString("a", "").trim();
            String pieceB64 = o.optString("pieceB64", "");
            byte[] piece = pieceB64.isEmpty() ? null : android.util.Base64.decode(pieceB64, android.util.Base64.DEFAULT);
            EnvoiMail envoi = new EnvoiMail();
            envoi.accuse = o.optBoolean("accuse", false);
            envoi.envoyer(smtp, p.getInt("port_smtp", 465), adresse, mdp, a,
                    o.optString("sujet", ""), o.optString("corps", ""), o.optString("enReponseA", ""),
                    piece == null ? null : o.optString("pieceNom", "document.pdf"), piece);
            ok = true;
            if (piece != null) {                       // DII (ou autre formulaire) : gardé pour le suivi des accusés
                try {
                    AccusesDII.ajouter(c, new JSONObject().put("id", envoi.messageId).put("a", a).put("sujet", o.optString("sujet", ""))
                            .put("nom", o.optString("pieceNom", "")).put("jour", o.optString("jour", "")).put("le", System.currentTimeMillis())
                            .put("accuse", envoi.accuse).put("remiseDemandee", envoi.remiseDemandee)
                            .put("greveAuRetour", o.optBoolean("greveAuRetour", false)));
                    programmer(c);
                } catch (org.json.JSONException e) {
                    // impossible
                }
            }
            texte = (piece == null ? "Confirmation envoyée à " : "Envoyé à ") + a + " le "
                    + new java.text.SimpleDateFormat("dd/MM/yyyy 'à' HH:mm", java.util.Locale.FRANCE).format(new java.util.Date()) + ".";
            if (envoi.accuse) texte += envoi.remiseDemandee
                    ? " Accusé de réception demandé : avis de remise du serveur et accusé de lecture si le destinataire l'accepte."
                    : " Accusé de lecture demandé (si le destinataire l'accepte) ; votre serveur d'envoi ne propose pas l'avis de remise.";
            if (piece != null && envoi.accuse) texte += " L'application vous préviendra à leur arrivée.";
        } catch (Exception e) {
            String m = e.getMessage();
            if (e instanceof java.net.UnknownHostException) m = "pas d'Internet ou serveur introuvable";
            else if (e instanceof java.net.SocketTimeoutException) m = "le serveur ne répond pas";
            texte = (o.optString("pieceB64", "").isEmpty() ? "Confirmation non envoyée : " : "Non envoyé : ") + (m == null || m.isEmpty() ? e.getClass().getSimpleName() : m) + ".";
        }
        try {
            res.put("ok", ok);
            res.put("texte", texte);
        } catch (org.json.JSONException e) {
            // impossible
        }
        return res;
    }

    /** Envoi direct possible : version « mail », adresse, mot de passe et serveur SMTP enregistrés. */
    static boolean peutConfirmer(Context c) {
        SharedPreferences p = prefs(c);
        return ACTIF && !p.getString("adresse", "").isEmpty() && !p.getString("mdp", "").isEmpty()
                && !p.getString("smtp", "").isEmpty();
    }

    static File[] enAttente(Context c) {
        File[] f = dossier(c).listFiles((dir, nom) -> nom.toLowerCase(Locale.ROOT).endsWith(".pdf"));
        if (f == null) return new File[0];
        Arrays.sort(f, (a, b) -> {
            long ua = uid(a.getName()), ub = uid(b.getName());
            return ua != ub ? Long.compare(ua, ub) : a.getName().compareTo(b.getName());
        });
        return f;
    }

    static long uid(String nom) {
        try {
            return Long.parseLong(nom.substring(0, nom.indexOf('-')));
        } catch (RuntimeException e) {
            return 0;
        }
    }

    /** Nom affiché d'un fichier en attente : sans le préfixe « uid-n- ». */
    static String nomAffiche(String fichier) {
        String[] x = fichier.split("-", 3);
        return x.length == 3 ? x[2] : fichier;
    }

    private static void notifier(Context c, int nouveaux) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel canal = new NotificationChannel(CANAL, "Nouvelles commandes", NotificationManager.IMPORTANCE_DEFAULT);
            canal.setDescription("Un bulletin de commande est arrivé par mail.");
            nm.createNotificationChannel(canal);
        }
        Intent ouvrir = new Intent(c, MainActivity.class);
        ouvrir.setAction(ACTION_COMMANDES);
        ouvrir.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        PendingIntent pi = PendingIntent.getActivity(c, 7, ouvrir, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        File[] attente = enAttente(c);
        int total = attente.length;
        boolean contrairement = false;                       // un « Contrairement » : dit tout de suite dans le titre
        for (File f : attente) if (f.getName().toLowerCase(java.util.Locale.ROOT).contains("contrairement")) contrairement = true;
        @SuppressWarnings("deprecation")
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CANAL) : new Notification.Builder(c);
        b.setSmallIcon(R.drawable.ic_notif_commande)
                .setContentTitle(contrairement ? (total > 1 ? "Contrairement reçu (+ " + (total - 1) + " autre" + (total > 2 ? "s" : "") + ")" : "Contrairement reçu")
                        : total > 1 ? total + " nouvelles commandes" : "Nouvelle commande")
                .setContentText(contrairement ? "Votre service change : touchez pour voir les jours modifiés." : "Touchez pour mettre à jour le planning.")
                .setColor(contrairement ? 0xFFC62828 : 0xFF1C4F8F)
                .setContentIntent(pi)
                .setAutoCancel(true);
        try {
            nm.notify(ID_NOTIF, b.build());
        } catch (SecurityException e) {
            // notifications refusées : la commande sera reprise à la prochaine ouverture
        }
    }

    static void effacerNotification(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.cancel(ID_NOTIF);
    }
}
