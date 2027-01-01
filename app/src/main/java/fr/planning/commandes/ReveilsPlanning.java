package fr.planning.commandes;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.media.AudioAttributes;
import android.media.RingtoneManager;
import android.net.Uri;
import android.os.Build;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Réveils avant les services du matin (demande de l'utilisateur, 2.30.0).
 * La page calcule la liste des réveils (app.js : reveilsAVenir) et l'envoie par la passerelle (reveilsProgrammer) :
 * {liste: [{t: heure en ms, l: libellé, j: jour}], sonnerie: uri (vide = sonnerie d'alarme du téléphone),
 *  vibreur: bool, repeter: minutes}. Chaque réveil est une alarme exacte (AlarmManager.setAlarmClock, visible dans la
 * barre d'état) ; quand elle sonne : service SonnerieReveil (son en boucle à l'intensité choisie, vibreur) et
 * notification d'alarme qui ouvre l'écran ActiviteReveil (Arrêter / Répéter). Si Android refuse le service : notification
 * sonore insistante (ancienne méthode, volume du téléphone). Tout est reprogrammé après un redémarrage (WidgetReveil).
 * 2.31.0 : intensité (config « intensite ») et réveil de secours (élément x: 1 de la liste) : il ne sonne que si aucun
 * réveil de son jour (j) n'a été arrêté par « Arrêter » (pref « arrete_jour ») ; « Répéter » ne compte pas.
 */
public class ReveilsPlanning extends BroadcastReceiver {

    static final String PREFS = "reveils";
    static final String ACTION_SONNER = "fr.planning.commandes.REVEIL_SONNER";
    static final String ACTION_ARRETER = "fr.planning.commandes.REVEIL_ARRETER";
    static final String ACTION_REPETER = "fr.planning.commandes.REVEIL_REPETER";
    static final String EXTRA_LIBELLE = "libelle";
    static final String EXTRA_JOUR = "jour";
    static final String EXTRA_SECOURS = "secours";
    static final int NOTIF = 7001;
    private static final int MAX = 60;                 // réveils programmés au plus (14 jours × quelques réveils)
    private static final int CODE_BASE = 7100;         // codes des PendingIntent : CODE_BASE + rang
    private static final int CODE_REPETER = 7099;
    private static final int CODE_ESSAI = 7098;

    // ------------------------------------------------------------------ programmation

    /** Remplace tous les réveils programmés par ceux de la liste (réveils passés ignorés). Renvoie l'état. */
    static JSONObject programmer(Context c, String json) {
        try {
            JSONObject o = new JSONObject(json == null ? "{}" : json);
            SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            p.edit().putString("config", o.toString()).apply();
            annulerTout(c);
            return planifier(c, o);
        } catch (Exception e) {
            return etat(c, "erreur : " + e.getMessage());
        }
    }

    /** Après un redémarrage, un changement d'heure ou une mise à jour : reprogramme la dernière liste reçue. */
    static void reprogrammer(Context c) {
        try {
            String s = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("config", null);
            if (s != null) planifier(c, new JSONObject(s));
        } catch (Exception e) {
            // rien : la page renverra la liste à la prochaine ouverture
        }
    }

    private static JSONObject planifier(Context c, JSONObject o) throws org.json.JSONException {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        JSONArray liste = o.optJSONArray("liste");
        long maintenant = System.currentTimeMillis(), prochain = 0;
        int n = 0;
        String erreur = null;
        if (liste != null && am != null) {
            for (int i = 0; i < liste.length() && n < MAX; i++) {
                JSONObject r = liste.getJSONObject(i);
                long t = r.optLong("t");
                if (t <= maintenant + 5000) continue;
                try {
                    alarme(c, am, CODE_BASE + n, t, r.optString("l", "Réveil"), r.optString("j", ""), r.optInt("x", 0) == 1);
                    n++;
                    if (prochain == 0 || t < prochain) prochain = t;
                } catch (SecurityException e) {
                    erreur = "alarmes exactes refusées";
                    break;
                }
            }
        }
        c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putInt("nombre", n).putLong("prochain", prochain).apply();
        JSONObject e = etat(c, erreur);
        e.put("programmes", n);
        e.put("prochain", prochain);
        return e;
    }

    private static void alarme(Context c, AlarmManager am, int code, long t, String libelle, String jour, boolean secours) {
        Intent i = new Intent(c, ReveilsPlanning.class).setAction(ACTION_SONNER).putExtra(EXTRA_LIBELLE, libelle)
                .putExtra(EXTRA_JOUR, jour).putExtra(EXTRA_SECOURS, secours);
        PendingIntent pi = PendingIntent.getBroadcast(c, code, i, drapeaux());
        PendingIntent voir = PendingIntent.getActivity(c, code, new Intent(c, MainActivity.class)
                .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP), drapeaux());
        am.setAlarmClock(new AlarmManager.AlarmClockInfo(t, voir), pi);
    }

    private static void annulerTout(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        for (int k = 0; k < MAX; k++) {
            Intent i = new Intent(c, ReveilsPlanning.class).setAction(ACTION_SONNER);
            PendingIntent pi = PendingIntent.getBroadcast(c, CODE_BASE + k, i, drapeaux() | PendingIntent.FLAG_NO_CREATE);
            if (pi != null) {
                am.cancel(pi);
                pi.cancel();
            }
        }
    }

    /** Réveil d'essai dans quelques secondes (bouton « Essayer »). */
    static JSONObject essayer(Context c, int secondes) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        try {
            alarme(c, am, CODE_ESSAI, System.currentTimeMillis() + Math.max(3, secondes) * 1000L, "Essai du réveil", "essai", false);
            return etat(c, null);
        } catch (SecurityException e) {
            return etat(c, "alarmes exactes refusées");
        }
    }

    static int drapeaux() {
        return PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
    }

    /** {exact, notifications, pleinEcran, erreur} : ce qui peut empêcher un réveil de sonner. */
    static JSONObject etat(Context c, String erreur) {
        JSONObject e = new JSONObject();
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            e.put("exact", Build.VERSION.SDK_INT < 31 || (am != null && am.canScheduleExactAlarms()));
            e.put("notifications", nm == null || Build.VERSION.SDK_INT < 24 || nm.areNotificationsEnabled());
            e.put("pleinEcran", Build.VERSION.SDK_INT < 34 || (nm != null && nm.canUseFullScreenIntent()));
            SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            e.put("programmes", p.getInt("nombre", 0));
            e.put("prochain", p.getLong("prochain", 0));
            if (erreur != null) e.put("erreur", erreur);
        } catch (org.json.JSONException x) {
            // impossible
        }
        return e;
    }

    // ------------------------------------------------------------------ sonnerie

    @Override
    public void onReceive(Context c, Intent i) {
        String a = i.getAction();
        if (ACTION_SONNER.equals(a)) {
            String jour = i.getStringExtra(EXTRA_JOUR);
            boolean secours = i.getBooleanExtra(EXTRA_SECOURS, false);
            if (secours && jour != null && jour.equals(c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("arrete_jour", null)))
                return;   // un réveil de ce jour a été arrêté : pas de secours
            sonner(c, i.getStringExtra(EXTRA_LIBELLE), jour, secours);
        } else if (ACTION_ARRETER.equals(a)) arreter(c);
        else if (ACTION_REPETER.equals(a)) repeter(c, i.getStringExtra(EXTRA_LIBELLE));
    }

    static JSONObject config(Context c) {
        try {
            return new JSONObject(c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("config", "{}"));
        } catch (Exception e) {
            return new JSONObject();
        }
    }

    static void sonner(Context c, String libelle, String jour, boolean secours) {
        if (!SonnerieReveil.demarrer(c, libelle, jour, secours)) notifierAvecSon(c, libelle, secours);
    }

    /** Notification d'alarme. avecSon = ancienne méthode (son de la notification, FLAG_INSISTENT) ; sinon canal muet :
     *  le son vient de SonnerieReveil. Écran plein (ActiviteReveil) si le téléphone est verrouillé. */
    @SuppressWarnings("deprecation")
    static Notification notification(Context c, String libelle, boolean secours, boolean avecSon) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        JSONObject cfg = config(c);
        String s = cfg.optString("sonnerie", "");
        boolean vib = cfg.optBoolean("vibreur", true) || secours;
        Uri son = s.isEmpty() ? RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM) : Uri.parse(s);
        if (son == null) son = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE);
        long[] motif = {0, 800, 600, 800, 600};
        String canal = avecSon ? "reveil_" + Integer.toHexString((s + vib).hashCode()) : "reveils_muet";
        if (Build.VERSION.SDK_INT >= 26 && nm != null) {
            for (NotificationChannel ancien : nm.getNotificationChannels())
                if (ancien.getId().startsWith("reveil_") && !ancien.getId().equals(canal)) nm.deleteNotificationChannel(ancien.getId());
            if (nm.getNotificationChannel(canal) == null) {
                NotificationChannel ch = new NotificationChannel(canal, avecSon ? "Réveils (secours)" : "Réveils", NotificationManager.IMPORTANCE_HIGH);
                ch.setDescription("Réveils avant les services du matin");
                if (avecSon) {
                    ch.setSound(son, new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
                    ch.enableVibration(vib);
                    if (vib) ch.setVibrationPattern(motif);
                } else {
                    ch.setSound(null, null);
                    ch.enableVibration(false);
                }
                ch.setBypassDnd(true);
                ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
                nm.createNotificationChannel(ch);
            }
        }
        String texte = libelle == null || libelle.isEmpty() ? "Réveil" : libelle;
        Intent ecran = new Intent(c, ActiviteReveil.class).putExtra(EXTRA_LIBELLE, texte)
                .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_NO_USER_ACTION);
        PendingIntent plein = PendingIntent.getActivity(c, NOTIF, ecran, drapeaux());
        PendingIntent stop = PendingIntent.getBroadcast(c, NOTIF + 1,
                new Intent(c, ReveilsPlanning.class).setAction(ACTION_ARRETER), drapeaux());
        PendingIntent rep = PendingIntent.getBroadcast(c, NOTIF + 2,
                new Intent(c, ReveilsPlanning.class).setAction(ACTION_REPETER).putExtra(EXTRA_LIBELLE, texte), drapeaux());
        int rm = Math.max(1, cfg.optInt("repeter", 5));
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, canal) : new Notification.Builder(c);
        b.setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(secours ? "Réveil de secours" : "Réveil")
                .setContentText(texte)
                .setCategory(Notification.CATEGORY_ALARM)
                .setOngoing(true)
                .setAutoCancel(false)
                .setContentIntent(plein)
                .setFullScreenIntent(plein, true)
                .setVisibility(Notification.VISIBILITY_PUBLIC)
                .addAction(0, "Arrêter", stop)
                .addAction(0, "Répéter (" + rm + " min)", rep);
        if (Build.VERSION.SDK_INT >= 26) {
            if (avecSon) b.setTimeoutAfter(10 * 60 * 1000L);
        } else {
            b.setPriority(Notification.PRIORITY_MAX);
            if (avecSon) {
                b.setSound(son, android.media.AudioManager.STREAM_ALARM);
                if (vib) b.setVibrate(motif);
            }
        }
        Notification n = b.build();
        if (avecSon) n.flags |= Notification.FLAG_INSISTENT;
        return n;
    }

    /** Ancienne méthode, si le service de sonnerie est refusé : son de la notification au volume du téléphone. */
    static void notifierAvecSon(Context c, String libelle, boolean secours) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        try {
            nm.notify(NOTIF, notification(c, libelle, secours, true));
        } catch (SecurityException e) {
            // notifications refusées : l'état est montré dans les réglages
        }
    }

    /** « Arrêter » : coupe la sonnerie et retient le jour (le réveil de secours de ce jour ne sonnera pas). */
    static void arreter(Context c) {
        SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        String j = p.getString("en_cours_jour", "");
        if (!j.isEmpty()) p.edit().putString("arrete_jour", j).apply();
        couper(c);
    }

    private static void couper(Context c) {
        c.stopService(new Intent(c, SonnerieReveil.class));
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.cancel(NOTIF);
    }

    static void repeter(Context c, String libelle) {
        String j = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("en_cours_jour", "");
        couper(c);
        int m = Math.max(1, config(c).optInt("repeter", 5));
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        try {
            alarme(c, am, CODE_REPETER, System.currentTimeMillis() + m * 60000L, libelle == null ? "Réveil" : libelle, j, false);
        } catch (SecurityException e) {
            // alarmes exactes refusées
        }
    }
}
