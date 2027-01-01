package fr.planning.commandes;

import android.app.Activity;
import android.app.KeyguardManager;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Écran du réveil (ouvert par la notification d'alarme, même téléphone verrouillé) : heure, libellé,
 * « Arrêter » et « Répéter ». Le son vient de SonnerieReveil (ou de la notification si le service est refusé).
 */
public class ActiviteReveil extends Activity {

    @Override
    @SuppressWarnings("deprecation")
    protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        if (Build.VERSION.SDK_INT >= 27) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
            KeyguardManager km = (KeyguardManager) getSystemService(KEYGUARD_SERVICE);
            if (km != null) km.requestDismissKeyguard(this, null);
        } else {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED
                    | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON | WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        construire(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        construire(intent);
    }

    private void construire(Intent intent) {
        String libelle = intent == null ? null : intent.getStringExtra(ReveilsPlanning.EXTRA_LIBELLE);
        final String texte = libelle == null || libelle.isEmpty() ? "Réveil" : libelle;
        float d = getResources().getDisplayMetrics().density;
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER);
        l.setBackgroundColor(Color.rgb(0x21, 0x21, 0x21));
        int m = (int) (24 * d);
        l.setPadding(m, m, m, m);

        TextView heure = new TextView(this);
        heure.setText(new SimpleDateFormat("HH:mm", Locale.FRANCE).format(new Date()));
        heure.setTextColor(Color.WHITE);
        heure.setTextSize(72);
        heure.setTypeface(Typeface.DEFAULT_BOLD);
        heure.setGravity(Gravity.CENTER);
        l.addView(heure);

        TextView t = new TextView(this);
        t.setText(texte);
        t.setTextColor(Color.rgb(0xDD, 0xDD, 0xDD));
        t.setTextSize(20);
        t.setGravity(Gravity.CENTER);
        t.setPadding(0, (int) (12 * d), 0, (int) (36 * d));
        l.addView(t);

        int rm = 5;
        try {
            rm = Math.max(1, new org.json.JSONObject(getSharedPreferences(ReveilsPlanning.PREFS, MODE_PRIVATE)
                    .getString("config", "{}")).optInt("repeter", 5));
        } catch (Exception e) {
            rm = 5;
        }
        Button arreter = bouton("Arrêter", Color.rgb(0x7F, 0xB2, 0xEE), Color.rgb(0x10, 0x20, 0x30), d);
        arreter.setOnClickListener(v -> {
            ReveilsPlanning.arreter(this);
            finish();
        });
        l.addView(arreter);
        Button repeter = bouton("Répéter dans " + rm + " min", Color.rgb(0x42, 0x42, 0x42), Color.WHITE, d);
        repeter.setOnClickListener(v -> {
            ReveilsPlanning.repeter(this, texte);
            finish();
        });
        l.addView(repeter);
        setContentView(l);
    }

    private Button bouton(String texte, int fond, int couleur, float d) {
        Button b = new Button(this);
        b.setText(texte);
        b.setAllCaps(false);
        b.setTextSize(22);
        b.setTextColor(couleur);
        b.setBackgroundColor(fond);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, (int) (72 * d));
        p.setMargins(0, (int) (10 * d), 0, (int) (10 * d));
        b.setLayoutParams(p);
        return b;
    }

    @Override
    public void onBackPressed() {
        // retour = arrêter aussi (évite de laisser sonner par erreur)
        ReveilsPlanning.arreter(this);
        super.onBackPressed();
    }
}
