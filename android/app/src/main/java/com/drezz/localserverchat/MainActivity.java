package com.drezz.localserverchat;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.StatFs;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.util.Locale;

public class MainActivity extends Activity {

    private final Handler handler = new Handler(Looper.getMainLooper());

    private TextView statusView;
    private TextView ipView;
    private TextView uptimeView;
    private TextView storageView;
    private TextView appSizeView;

    private long openedAt;

    private final Runnable refresh = new Runnable() {
        @Override
        public void run() {
            updateDashboard();
            handler.postDelayed(this, 2000);
        }
    };

    private int dp(float value) {
        return (int) (
            value * getResources().getDisplayMetrics().density
        );
    }

    private GradientDrawable background(
        int color,
        int strokeColor
    ) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadius(dp(9));
        drawable.setStroke(dp(1), strokeColor);
        return drawable;
    }

    private TextView text(
        String value,
        int size,
        int color,
        boolean bold
    ) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        view.setGravity(Gravity.CENTER_VERTICAL);

        if (bold) {
            view.setTypeface(
                Typeface.MONOSPACE,
                Typeface.BOLD
            );
        } else {
            view.setTypeface(Typeface.MONOSPACE);
        }

        return view;
    }

    private LinearLayout vertical() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        return layout;
    }

    private LinearLayout horizontal() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.HORIZONTAL);
        layout.setGravity(Gravity.CENTER_VERTICAL);
        return layout;
    }

    private LinearLayout.LayoutParams params(
        int width,
        int height
    ) {
        return new LinearLayout.LayoutParams(width, height);
    }

    private void addSpace(LinearLayout parent, int height) {
        View space = new View(this);
        parent.addView(space, params(1, dp(height)));
    }

    private void addSection(
        LinearLayout parent,
        String title
    ) {
        TextView heading = text(
            title,
            12,
            Color.rgb(0, 217, 255),
            true
        );

        heading.setPadding(0, dp(10), 0, dp(10));
        parent.addView(heading);
    }

    private void addMetric(
        LinearLayout parent,
        String label,
        TextView value
    ) {
        LinearLayout card = vertical();
        card.setPadding(dp(12), dp(10), dp(12), dp(10));
        card.setBackground(background(
            Color.rgb(14, 23, 31),
            Color.rgb(32, 52, 64)
        ));

        TextView title = text(
            label,
            10,
            Color.rgb(120, 144, 156),
            true
        );

        value.setTextSize(17);
        value.setTextColor(Color.rgb(0, 255, 163));

        card.addView(title);
        addSpace(card, 7);
        card.addView(value);

        LinearLayout.LayoutParams lp =
            params(0, dp(78));

        lp.weight = 1;
        lp.setMargins(dp(3), 0, dp(3), 0);

        parent.addView(card, lp);
    }

    private void addButton(
        LinearLayout parent,
        String label,
        int color,
        Runnable action
    ) {
        Button button = new Button(this);
        button.setText(label);
        button.setTextColor(color);
        button.setTextSize(12);
        button.setAllCaps(false);
        button.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        button.setBackground(background(
            Color.rgb(16, 37, 31),
            Color.rgb(23, 99, 75)
        ));

        button.setOnClickListener(v -> action.run());

        LinearLayout.LayoutParams lp =
            params(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(48)
            );

        lp.setMargins(0, dp(4), 0, dp(4));
        parent.addView(button, lp);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        openedAt = System.currentTimeMillis();

        getWindow().getDecorView().setBackgroundColor(
            Color.rgb(8, 13, 18)
        );

        ScrollView scroll = new ScrollView(this);

        LinearLayout root = vertical();
        root.setPadding(dp(15), dp(18), dp(15), dp(20));

        scroll.addView(root);

        TextView title = text(
            "DREZZ // NETWORK",
            22,
            Color.rgb(0, 255, 163),
            true
        );

        root.addView(title);

        TextView subtitle = text(
            "LOCAL SERVER CONTROL PANEL",
            10,
            Color.rgb(120, 144, 156),
            false
        );

        root.addView(subtitle);
        addSpace(root, 18);

        LinearLayout statusCard = vertical();
        statusCard.setPadding(dp(13), dp(12), dp(13), dp(12));
        statusCard.setBackground(background(
            Color.rgb(14, 23, 31),
            Color.rgb(32, 52, 64)
        ));

        statusView = text(
            "INITIALIZING...",
            13,
            Color.rgb(255, 200, 87),
            true
        );

        statusCard.addView(statusView);
        root.addView(statusCard);

        addSection(root, "SYSTEM METRICS");

        LinearLayout metrics = horizontal();

        uptimeView = text("--", 17, Color.WHITE, true);
        storageView = text("--", 17, Color.WHITE, true);
        appSizeView = text("--", 17, Color.WHITE, true);

        addMetric(metrics, "APP UPTIME", uptimeView);
        addMetric(metrics, "FREE STORAGE", storageView);
        addMetric(metrics, "APP DATA", appSizeView);

        root.addView(metrics);

        addSection(root, "NETWORK INFORMATION");

        LinearLayout networkCard = vertical();
        networkCard.setPadding(dp(12), dp(12), dp(12), dp(12));
        networkCard.setBackground(background(
            Color.rgb(14, 23, 31),
            Color.rgb(32, 52, 64)
        ));

        ipView = text(
            "IP: NOT AVAILABLE",
            12,
            Color.rgb(0, 217, 255),
            true
        );

        networkCard.addView(ipView);
        addSpace(networkCard, 8);

        TextView port = text(
            "PORT: " + ServerService.PORT,
            12,
            Color.rgb(0, 255, 163),
            true
        );

        networkCard.addView(port);

        root.addView(networkCard);

        addSection(root, "SERVER CONTROL");

        addButton(
            root,
            "START SERVER",
            Color.rgb(0, 255, 163),
            this::startServer
        );

        addButton(
            root,
            "STOP SERVER",
            Color.rgb(255, 82, 99),
            this::stopServer
        );

        addButton(
            root,
            "OPEN CHAT + DASHBOARD + QR",
            Color.rgb(0, 217, 255),
            this::openDashboard
        );

        addButton(
            root,
            "COPY SERVER LINK",
            Color.rgb(0, 255, 163),
            this::copyLink
        );

        addSection(root, "DEVICE INFORMATION");

        TextView device = text(
            "PLATFORM: ANDROID\n" +
            "APP: DREZZ LOCAL SERVER-CHAT\n" +
            "MODE: LOCAL NETWORK\n" +
            "MONITOR: ACTIVE",
            11,
            Color.rgb(120, 144, 156),
            false
        );

        device.setPadding(
            dp(12), dp(12), dp(12), dp(12)
        );

        device.setBackground(background(
            Color.rgb(14, 23, 31),
            Color.rgb(32, 52, 64)
        ));

        root.addView(device);

        addSpace(root, 15);

        TextView footer = text(
            "DREZZ // LOCAL SERVER SYSTEM",
            10,
            Color.rgb(80, 99, 109),
            true
        );

        footer.setGravity(Gravity.CENTER);
        root.addView(footer);

        setContentView(scroll);
    }

    private void startServer() {
        Intent intent = new Intent(
            this,
            ServerService.class
        );

        intent.setAction(ServerService.ACTION_START);

        startForegroundService(intent);

        Toast.makeText(
            this,
            "Starting server...",
            Toast.LENGTH_SHORT
        ).show();

        handler.postDelayed(this::updateDashboard, 500);
    }

    private void stopServer() {
        Intent intent = new Intent(
            this,
            ServerService.class
        );

        intent.setAction(ServerService.ACTION_STOP);

        startService(intent);

        Toast.makeText(
            this,
            "Stopping server...",
            Toast.LENGTH_SHORT
        ).show();

        handler.postDelayed(this::updateDashboard, 500);
    }

    private void openDashboard() {
        if (!ServerService.running) {
            Toast.makeText(
                this,
                "Start server terlebih dahulu.",
                Toast.LENGTH_SHORT
            ).show();
            return;
        }

        startActivity(
            new Intent(this, ChatActivity.class)
        );
    }

    private void copyLink() {
        if (!ServerService.running) {
            Toast.makeText(
                this,
                "Nyalakan server dulu.",
                Toast.LENGTH_SHORT
            ).show();
            return;
        }

        String ip = NetworkUtils.getLocalIp();

        if (ip == null) {
            Toast.makeText(
                this,
                "IP lokal tidak ditemukan.",
                Toast.LENGTH_SHORT
            ).show();
            return;
        }

        String link = "http://" + ip + ":" + ServerService.PORT;

        ClipboardManager clipboard =
            (ClipboardManager) getSystemService(
                Context.CLIPBOARD_SERVICE
            );

        if (clipboard != null) {
            clipboard.setPrimaryClip(
                ClipData.newPlainText(
                    "Drezz Server Link",
                    link
                )
            );

            Toast.makeText(
                this,
                "Link berhasil disalin.",
                Toast.LENGTH_SHORT
            ).show();
        }
    }

    private void updateDashboard() {
        if (statusView == null) {
            return;
        }

        boolean running = ServerService.running;

        statusView.setText(
            running
                ? "[ ONLINE ] " + ServerService.lastMessage
                : "[ OFFLINE ] " + ServerService.lastMessage
        );

        statusView.setTextColor(
            running
                ? Color.rgb(0, 255, 163)
                : Color.rgb(255, 82, 99)
        );

        String ip = NetworkUtils.getLocalIp();

        ipView.setText(
            "IP: " + (ip != null ? ip : "NOT AVAILABLE") +
            "\nPORT: " + ServerService.PORT
        );

        long elapsed =
            (System.currentTimeMillis() - openedAt) / 1000;

        uptimeView.setText(
            String.format(
                Locale.US,
                "%02d:%02d",
                elapsed / 3600,
                (elapsed % 3600) / 60
            )
        );

        try {
            StatFs stat = new StatFs(getFilesDir().getAbsolutePath());

            long free = stat.getAvailableBytes();

            storageView.setText(formatBytes(free));

        } catch (Exception e) {
            storageView.setText("N/A");
        }

        appSizeView.setText(
            formatBytes(directorySize(getFilesDir()))
        );
    }

    private long directorySize(File file) {
        if (file == null || !file.exists()) {
            return 0;
        }

        if (file.isFile()) {
            return file.length();
        }

        long total = 0;
        File[] files = file.listFiles();

        if (files != null) {
            for (File child : files) {
                total += directorySize(child);
            }
        }

        return total;
    }

    private String formatBytes(long bytes) {
        if (bytes < 1024) {
            return bytes + " B";
        }

        if (bytes < 1024 * 1024) {
            return String.format(
                Locale.US,
                "%.1f KB",
                bytes / 1024.0
            );
        }

        if (bytes < 1024L * 1024L * 1024L) {
            return String.format(
                Locale.US,
                "%.1f MB",
                bytes / (1024.0 * 1024.0)
            );
        }

        return String.format(
            Locale.US,
            "%.2f GB",
            bytes / (1024.0 * 1024.0 * 1024.0)
        );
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
    }
