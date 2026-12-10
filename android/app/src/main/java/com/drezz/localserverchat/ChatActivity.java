package com.drezz.localserverchat;

import android.app.Activity;
import android.os.Bundle;
import android.view.ViewGroup;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * Chat untuk host Android. Memuat halaman chat yang sama dengan yang dipakai
 * browser lain lewat loopback, jadi host ikut chat lewat WebSocket yang sama.
 */
public class ChatActivity extends Activity {

    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true); // localStorage untuk simpan username
        webView.setWebViewClient(new WebViewClient());

        setContentView(webView);

        // restoreState() bisa mengembalikan null (tidak ada halaman tersimpan):
        // kalau begitu, muat ulang dari awal supaya layar tidak kosong.
        if (savedInstanceState == null || webView.restoreState(savedInstanceState) == null) {
            webView.loadUrl("http://127.0.0.1:" + ServerService.PORT + "/?as=host");
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (webView != null) {
            webView.saveState(outState);
        }
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            ViewGroup parent = (ViewGroup) webView.getParent();
            if (parent != null) {
                parent.removeView(webView);
            }
            webView.stopLoading();
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
