package io.github.terminator2424.rogdeck;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.*;

/** Muestra el panel del PC. Mientras hay datos: pantalla encendida y brillo máximo. */
public class MainActivity extends Activity {
    private static final String URL = "http://localhost:8765/";
    private WebView web;
    private final Runnable retry = new Runnable() {
        public void run() { load(); }
    };

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED
                | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON
                | WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
        web = new WebView(this);
        web.setBackgroundColor(0xFF090606);
        web.getSettings().setJavaScriptEnabled(true);
        web.addJavascriptInterface(this, "Panel");
        web.setWebViewClient(new WebViewClient() {
            @Override
            @SuppressWarnings("deprecation")
            public void onReceivedError(WebView v, int code, String text, String url) {
                online(false);
                v.loadData("", "text/html", "utf-8");
                v.removeCallbacks(retry);
                v.postDelayed(retry, 3000);
            }
        });
        setContentView(web);
        online(true);
        save(getIntent());
        load();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        save(intent);
        load();
    }

    private void save(Intent intent) {
        String token = intent.getStringExtra("token");
        if (token != null && token.matches("[0-9a-f]{48}"))
            getPreferences(MODE_PRIVATE).edit().putString("token", token).apply();
    }

    private void load() {
        web.loadUrl(URL + "#" + getPreferences(MODE_PRIVATE).getString("token", ""));
    }

    /** La llama la página. El brillo solo cambia en esta ventana: al salir vuelve solo. */
    @JavascriptInterface
    public void online(final boolean on) {
        runOnUiThread(new Runnable() {
            public void run() {
                Window w = getWindow();
                WindowManager.LayoutParams p = w.getAttributes();
                p.screenBrightness = on ? 1f : -1f;
                w.setAttributes(p);
                if (on) w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                else w.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            }
        });
    }

    @Override
    public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }

    @Override
    protected void onDestroy() {
        web.removeCallbacks(retry);
        web.destroy();
        super.onDestroy();
    }
}
