package fr.planning.commandes;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ServiceInfo;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.media.RingtoneManager;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.VibrationEffect;
import android.os.Vibrator;

import org.json.JSONObject;

/**
 * Sonnerie d'un réveil (2.31.0) : service au premier plan qui joue la sonnerie en boucle (MediaPlayer, flux alarme)
 * à l'intensité choisie dans les réglages (config « intensite » en % : le volume du flux alarme est réglé pendant
 * le réveil puis remis comme avant ; 0 = volume du téléphone inchangé), avec le vibreur. Réveil de secours :
 * 100 % et vibreur. Arrêt : ReveilsPlanning.arreter (stopService), « Répéter », ou au bout de 10 minutes.
 */
public class SonnerieReveil extends Service {

    static final String EXTRA_SECOURS = "secours";
    private static final long DUREE_MAX = 10 * 60 * 1000L;

    private MediaPlayer lecteur;
    private Vibrator vibreur;
    private final Handler h = new Handler(Looper.getMainLooper());
    private final Runnable fin = this::stopSelf;

    /** Lance la sonnerie ; false si Android refuse le service (la notification sonore de secours est alors utilisée). */
    static boolean demarrer(Context c, String libelle, String jour, boolean secours) {
        Intent i = new Intent(c, SonnerieReveil.class).putExtra(ReveilsPlanning.EXTRA_LIBELLE, libelle)
                .putExtra(ReveilsPlanning.EXTRA_JOUR, jour).putExtra(EXTRA_SECOURS, secours);
        try {
            if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i);
            else c.startService(i);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String libelle = intent == null ? null : intent.getStringExtra(ReveilsPlanning.EXTRA_LIBELLE);
        String jour = intent == null ? null : intent.getStringExtra(ReveilsPlanning.EXTRA_JOUR);
        boolean secours = intent != null && intent.getBooleanExtra(EXTRA_SECOURS, false);
        JSONObject cfg = ReveilsPlanning.config(this);
        Notification n = ReveilsPlanning.notification(this, libelle, secours, false);
        try {
            if (Build.VERSION.SDK_INT >= 29) startForeground(ReveilsPlanning.NOTIF, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);
            else startForeground(ReveilsPlanning.NOTIF, n);
        } catch (Exception e) {
            ReveilsPlanning.notifierAvecSon(this, libelle, secours);
            stopSelf();
            return START_NOT_STICKY;
        }
        getSharedPreferences(ReveilsPlanning.PREFS, MODE_PRIVATE).edit().putString("en_cours_jour", jour == null ? "" : jour).apply();
        arreterSon();
        volume(secours ? 100 : cfg.optInt("intensite", 0));
        jouer(cfg.optString("sonnerie", ""));
        if (secours || cfg.optBoolean("vibreur", true)) vibrer();
        h.removeCallbacks(fin);
        h.postDelayed(fin, DUREE_MAX);
        return START_NOT_STICKY;
    }

    /** Règle le flux alarme à p % (volume d'avant gardé une seule fois, même si plusieurs réveils s'enchaînent). */
    private void volume(int p) {
        if (p <= 0) return;
        AudioManager am = (AudioManager) getSystemService(AUDIO_SERVICE);
        if (am == null) return;
        SharedPreferences sp = getSharedPreferences(ReveilsPlanning.PREFS, MODE_PRIVATE);
        try {
            if (sp.getInt("volume_avant", -1) < 0) sp.edit().putInt("volume_avant", am.getStreamVolume(AudioManager.STREAM_ALARM)).apply();
            int max = am.getStreamMaxVolume(AudioManager.STREAM_ALARM);
            am.setStreamVolume(AudioManager.STREAM_ALARM, Math.max(1, Math.round(max * Math.min(100, p) / 100f)), 0);
        } catch (Exception e) {
            // volume non modifiable (mode Ne pas déranger, restrictions) : on garde celui du téléphone
        }
    }

    private void remettreVolume() {
        SharedPreferences sp = getSharedPreferences(ReveilsPlanning.PREFS, MODE_PRIVATE);
        int v = sp.getInt("volume_avant", -1);
        if (v < 0) return;
        sp.edit().remove("volume_avant").apply();
        AudioManager am = (AudioManager) getSystemService(AUDIO_SERVICE);
        try {
            if (am != null) am.setStreamVolume(AudioManager.STREAM_ALARM, v, 0);
        } catch (Exception e) {
            // rien
        }
    }

    private void jouer(String s) {
        Uri[] essais = {s.isEmpty() ? null : Uri.parse(s), RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM),
                RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE), RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)};
        for (Uri u : essais) {
            if (u == null) continue;
            MediaPlayer mp = new MediaPlayer();
            try {
                mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
                mp.setDataSource(this, u);
                mp.setLooping(true);
                mp.prepare();
                mp.start();
                lecteur = mp;
                return;
            } catch (Exception e) {
                mp.release();
            }
        }
    }

    @SuppressWarnings("deprecation")
    private void vibrer() {
        vibreur = (Vibrator) getSystemService(VIBRATOR_SERVICE);
        if (vibreur == null || !vibreur.hasVibrator()) return;
        long[] motif = {0, 800, 600};
        AudioAttributes aa = new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).build();
        if (Build.VERSION.SDK_INT >= 26) vibreur.vibrate(VibrationEffect.createWaveform(motif, 0), aa);
        else vibreur.vibrate(motif, 0, aa);
    }

    private void arreterSon() {
        if (lecteur != null) {
            try {
                lecteur.stop();
            } catch (Exception e) {
                // déjà arrêté
            }
            lecteur.release();
            lecteur = null;
        }
        if (vibreur != null) {
            vibreur.cancel();
            vibreur = null;
        }
    }

    @Override
    public void onDestroy() {
        h.removeCallbacks(fin);
        arreterSon();
        remettreVolume();
        if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE);
        else stopForeground(true);
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm != null) nm.cancel(ReveilsPlanning.NOTIF);
        super.onDestroy();
    }
}
