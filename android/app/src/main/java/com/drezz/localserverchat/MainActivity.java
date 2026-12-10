package com.drezz.localserverchat;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;

public class MainActivity extends Activity {

    private TextView statusView;
    private TextView urlView;
    private final Handler handler = new Handler(Looper.getMainLooper());

    private final Runnable refresh = new Runnable() {
        @Override
        public void run() {
            updateUi();
            handler.postDelayed(this, 1000);
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        int pad = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        root.setPadding(pad, pad, pad, pad);

        TextView title = new TextView(this);
        title.setText("Drezz Local Server-Chat");
        title.setTextSize(22);
        root.addView(title);

        statusView = new TextView(this);
        statusView.setTextSize(16);
        statusView.setPadding(0, pad, 0, pad / 2);
        root.addView(statusView);

        urlView = new TextView(this);
        urlView.setTextSize(16);
        urlView.setTextIsSelectable(true);
        urlView.setPadding(0, 0, 0, pad);
        root.addView(urlView);

        Button copyLinkBtn = new Button(this);
copyLinkBtn.setText("Salin Link");

copyLinkBtn.setOnClickListener(v -> {
    if (!ServerService.running) {
        Toast.makeText(this, "Nyalakan server dulu", Toast.LENGTH_SHORT).show();
        return;
    }

    String ip = NetworkUtils.getLocalIp();

    if (ip == null) {
        Toast.makeText(this, "IP lokal tidak ditemukan", Toast.LENGTH_SHORT).show();
        return;
    }

    String link = "http://" + ip + ":" + ServerService.PORT;

    ClipboardManager clipboard =
        (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);

    if (clipboard != null) {
        clipboard.setPrimaryClip(
            ClipData.newPlainText("Link Drezz Chat", link)
        );
        Toast.makeText(this, "Link berhasil disalin", Toast.LENGTH_SHORT).show();
    }
});

root.addView(copyLinkBtn);

        Button chatBtn = new Button(this);
        chatBtn.setText("Buka Chat (Host)");
        chatBtn.setOnClickListener(v -> {
            if (!ServerService.running) {
                Toast.makeText(this, "Nyalakan server dulu", Toast.LENGTH_SHORT).show();
                return;
            }
            startActivity(new Intent(this, ChatActivity.class));
        });
        root.addView(chatBtn);

        Button startBtn = new Button(this);
        startBtn.setText("Start Server");
        startBtn.setOnClickListener(v -> {
            Intent i = new Intent(this, ServerService.class).setAction(ServerService.ACTION_START);
            startForegroundService(i);
        });
        root.addView(startBtn);

        Button stopBtn = new Button(this);
        stopBtn.setText("Stop Server");
        stopBtn.setOnClickListener(v -> {
            Intent i = new Intent(this, ServerService.class).setAction(ServerService.ACTION_STOP);
            startService(i);
        });
        root.addView(stopBtn);

        setContentView(root);
    }

    @Override
    protected void onResume() {
        super.onResume();
        handler.post(refresh);
    }

    @Override
    protected void onPause() {
        handler.removeCallbacks(refresh);
        super.onPause();
    }

    private void updateUi() {
        statusView.setText(ServerService.lastMessage);
        if (ServerService.running) {
            String ip = NetworkUtils.getLocalIp();
            urlView.setText(ip != null
                    ? "Buka di HP/PC lain:\nhttp://" + ip + ":" + ServerService.PORT
                    : "IP lokal tidak ketemu. Nyalakan Wi-Fi atau hotspot.");
        } else {
            urlView.setText("");
        }
    }
}
