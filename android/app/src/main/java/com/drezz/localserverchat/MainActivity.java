package com.drezz.localserverchat;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.wifi.WifiManager;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.StatFs;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {

    private static int BG = Color.rgb(12, 16, 24);
    private static int PANEL = Color.rgb(25, 31, 43);
    private static int PANEL_ALT = Color.rgb(37, 45, 61);
    private static int BORDER = Color.rgb(55, 65, 81);
    private static int CYAN = Color.rgb(166, 198, 255);
    private static int GREEN = Color.rgb(190, 214, 255);
    private static int MUTED = Color.rgb(177, 185, 201);
    private static int RED = Color.rgb(255, 180, 171);
    private static int WHITE = Color.rgb(239, 241, 249);
    private boolean lightTheme = false;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final ExecutorService network = Executors.newSingleThreadExecutor();

    private LinearLayout root;
    private LinearLayout content;
    private LinearLayout navigation;

    private TextView serverStatus;
    private TextView statusAddress;
    private TextView networkAddress;
    private TextView onlineValue;
    private TextView messageValue;
    private TextView fileValue;
    private TextView storageValue;
    private TextView uptimeValue;
    private TextView terminalOutput;
    private EditText commandInput;
    private ImageView qrImage;

    private TextView phoneRam;
    private TextView phoneStorage;
    private TextView phoneBattery;
    private TextView phoneTemperature;
    private TextView phoneCpu;
    private TextView phoneAndroid;
    private TextView phoneWifi;
    private TextView phoneDevice;

    private int selectedTab = 0;
    private boolean activityVisible = false;

    private final Runnable refreshTask = new Runnable() {
        @Override
        public void run() {
            if (!activityVisible) return;

            if (selectedTab == 0) {
                refreshDashboard();
            } else if (selectedTab == 1) {
                refreshTerminal();
            } else {
                refreshPhoneStatus();
            }

            handler.postDelayed(this, selectedTab == 1 ? 900 : 3000);
        }
    };

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density);
    }

    private GradientDrawable shape(int color, int stroke, int radius) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadius(dp(radius));

        if (stroke != 0) {
            drawable.setStroke(dp(1), stroke);
        }

        return drawable;
    }

    private TextView makeText(String value, int size, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        view.setGravity(Gravity.CENTER_VERTICAL);
        view.setTypeface(
                Typeface.create(
                        bold ? "sans-serif-medium" : "sans-serif",
                        bold ? Typeface.BOLD : Typeface.NORMAL
                )
        );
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

    private LinearLayout.LayoutParams lp(int width, int height) {
        return new LinearLayout.LayoutParams(width, height);
    }

    private void space(LinearLayout parent, int height) {
        View view = new View(this);
        parent.addView(view, lp(1, dp(height)));
    }

    private TextView label(String value) {
        TextView view = makeText(value.toUpperCase(Locale.US), 11, CYAN, true);
        view.setLetterSpacing(0.08f);
        view.setPadding(0, dp(8), 0, dp(9));
        return view;
    }

    private LinearLayout card() {
        LinearLayout layout = vertical();
        layout.setPadding(dp(14), dp(13), dp(14), dp(13));
        layout.setBackground(shape(PANEL, BORDER, 15));
        return layout;
    }

    private void addCard(LinearLayout parent, View child) {
        LinearLayout.LayoutParams params = lp(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
        );
        params.setMargins(0, 0, 0, dp(10));
        parent.addView(child, params);
    }

    private void addMetric(LinearLayout parent, String title, TextView value) {
        LinearLayout box = vertical();
        box.setPadding(dp(11), dp(12), dp(11), dp(12));
        box.setBackground(shape(PANEL, BORDER, 13));

        TextView heading = makeText(title, 10, MUTED, true);

        value.setTextSize(19);
        value.setTextColor(GREEN);
        value.setTypeface(Typeface.DEFAULT_BOLD);

        box.addView(heading);
        space(box, 7);
        box.addView(value);

        LinearLayout.LayoutParams params = lp(0, dp(76));
        params.weight = 1;
        params.setMargins(dp(3), 0, dp(3), 0);
        parent.addView(box, params);
    }

    private Button makeButton(String title, int textColor, Runnable action) {
        Button button = new Button(this);
        button.setText(title);
        button.setTextSize(12);
        button.setTextColor(textColor);
        button.setAllCaps(false);
        button.setTypeface(Typeface.DEFAULT_BOLD);
        button.setBackground(shape(PANEL_ALT, BORDER, 12));
        button.setOnClickListener(v -> action.run());
        return button;
    }

    private void addButtonRow(
            LinearLayout parent,
            String first,
            String second,
            Runnable firstAction,
            Runnable secondAction
    ) {
        LinearLayout row = horizontal();

        Button a = makeButton(first, GREEN, firstAction);
        Button b = makeButton(second, RED, secondAction);

        LinearLayout.LayoutParams p1 = lp(0, dp(48));
        p1.weight = 1;
        p1.setMargins(0, 0, dp(5), 0);

        LinearLayout.LayoutParams p2 = lp(0, dp(48));
        p2.weight = 1;
        p2.setMargins(dp(5), 0, 0, 0);

        row.addView(a, p1);
        row.addView(b, p2);
        parent.addView(row);
    }

    private void addInfo(LinearLayout parent, String name, String value) {
        LinearLayout row = horizontal();

        TextView left = makeText(name, 12, MUTED, false);
        TextView right = makeText(value, 12, WHITE, true);
        right.setGravity(Gravity.RIGHT);

        LinearLayout.LayoutParams leftParams =
                new LinearLayout.LayoutParams(0, dp(30), 1);

        LinearLayout.LayoutParams rightParams =
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.WRAP_CONTENT,
                        dp(30)
                );

        row.addView(left, leftParams);
        row.addView(right, rightParams);
        parent.addView(row);
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);

        lightTheme = getPreferences(MODE_PRIVATE).getBoolean("light_theme", false);
        applyThemePalette();
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(PANEL);
        getWindow().getDecorView().setSystemUiVisibility(
                lightTheme ? View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR
                        | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR : 0
        );

        root = vertical();
        root.setBackgroundColor(BG);

        buildHeader();

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setClipToPadding(false);

        content = vertical();
        content.setPadding(dp(14), dp(10), dp(14), dp(20));
        scroll.addView(content);

        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        buildNavigation();
        setContentView(root);
        showTab(0);
    }

    private void buildHeader() {
        LinearLayout header = horizontal();
        header.setPadding(dp(17), dp(14), dp(17), dp(12));

        LinearLayout branding = vertical();

        TextView title = makeText("DREZZ SERVER", 19, GREEN, true);
        TextView subtitle = makeText(
                "LOCAL SERVER CONTROL CENTER",
                9,
                MUTED,
                true
        );

        branding.addView(title);
        branding.addView(subtitle);

        TextView version = makeText("v0.9 BETA", 10, CYAN, true);
        version.setPadding(dp(10), dp(7), dp(10), dp(7));
        version.setBackground(shape(PANEL_ALT, BORDER, 30));
        version.setOnClickListener(v -> toggleTheme());
        version.setContentDescription("Switch light or dark appearance");

        header.addView(branding, new LinearLayout.LayoutParams(0, -2, 1));
        header.addView(version);
        root.addView(header);
    }

    private void applyThemePalette() {
        if (lightTheme) {
            BG = Color.rgb(247, 247, 252);
            PANEL = Color.rgb(255, 255, 255);
            PANEL_ALT = Color.rgb(232, 235, 245);
            BORDER = Color.rgb(218, 222, 235);
            CYAN = Color.rgb(55, 82, 145);
            GREEN = Color.rgb(45, 67, 112);
            MUTED = Color.rgb(92, 99, 117);
            RED = Color.rgb(179, 38, 30);
            WHITE = Color.rgb(29, 32, 40);
        } else {
            BG = Color.rgb(12, 16, 24);
            PANEL = Color.rgb(25, 31, 43);
            PANEL_ALT = Color.rgb(37, 45, 61);
            BORDER = Color.rgb(55, 65, 81);
            CYAN = Color.rgb(166, 198, 255);
            GREEN = Color.rgb(190, 214, 255);
            MUTED = Color.rgb(177, 185, 201);
            RED = Color.rgb(255, 180, 171);
            WHITE = Color.rgb(239, 241, 249);
        }
    }

    private void toggleTheme() {
        lightTheme = !lightTheme;
        getPreferences(MODE_PRIVATE).edit()
                .putBoolean("light_theme", lightTheme)
                .apply();
        recreate();
    }

    private void buildNavigation() {
        navigation = horizontal();
        navigation.setPadding(dp(7), dp(7), dp(7), dp(7));
        navigation.setBackground(shape(PANEL, BORDER, 22));

        addNavigationItem("MAIN", 0);
        addNavigationItem("TERMINAL", 1);
        addNavigationItem("PHONE", 2);

        root.addView(navigation);
    }

    private void addNavigationItem(String title, int tab) {
        TextView item = makeText(title, 10, MUTED, true);
        item.setGravity(Gravity.CENTER);
        item.setPadding(0, dp(15), 0, dp(15));
        item.setLetterSpacing(0.03f);
        item.setOnClickListener(v -> showTab(tab));

        LinearLayout.LayoutParams params =
                new LinearLayout.LayoutParams(0, -2, 1);

        navigation.addView(item, params);
        item.setTag("tab_" + tab);
    }

    private void updateNavigation() {
        for (int i = 0; i < navigation.getChildCount(); i++) {
            View view = navigation.getChildAt(i);
            if (!(view instanceof TextView)) continue;

            TextView item = (TextView) view;

            item.setTextColor(selectedTab == i ? GREEN : MUTED);
            item.setBackground(
                    selectedTab == i
                            ? shape(PANEL_ALT, BORDER, 18)
                            : shape(Color.TRANSPARENT, 0, 18)
            );
        }
    }

    private void showTab(int tab) {
        selectedTab = tab;
        updateNavigation();
        content.removeAllViews();

        if (tab == 0) {
            buildMainTab();
            refreshDashboard();
        } else if (tab == 1) {
            buildTerminalTab();
            refreshTerminal();
        } else {
            buildPhoneTab();
            refreshPhoneStatus();
        }
    }

    // MAIN TAB

    private void buildMainTab() {
        content.addView(label("SERVER OVERVIEW"));

        LinearLayout status = card();

        TextView heading = makeText("SERVER STATUS", 11, MUTED, true);
        serverStatus = makeText("CHECKING...", 25, CYAN, true);
        statusAddress = makeText("IP: --", 12, WHITE, false);

        status.addView(heading);
        space(status, 8);
        status.addView(serverStatus);
        space(status, 7);
        status.addView(statusAddress);
        space(status, 14);

        addButtonRow(
                status,
                "START SERVER",
                "STOP SERVER",
                this::startServer,
                this::stopServer
        );

        addCard(content, status);

        content.addView(label("LIVE STATISTICS"));

        LinearLayout row1 = horizontal();
        onlineValue = makeText("0", 19, GREEN, true);
        messageValue = makeText("0", 19, GREEN, true);

        addMetric(row1, "ONLINE USERS", onlineValue);
        addMetric(row1, "MESSAGES", messageValue);
        content.addView(row1);

        space(content, 7);

        LinearLayout row2 = horizontal();
        fileValue = makeText("0", 19, GREEN, true);
        storageValue = makeText("--", 19, GREEN, true);

        addMetric(row2, "FILES", fileValue);
        addMetric(row2, "FILE STORAGE", storageValue);
        content.addView(row2);

        content.addView(label("NETWORK ACCESS"));

        LinearLayout networkCard = card();

        networkAddress = makeText("http://--:8080", 13, CYAN, true);
        networkCard.addView(networkAddress);
        space(networkCard, 10);

        LinearLayout actions = horizontal();

        Button copy = makeButton("COPY LINK", CYAN, this::copyServerLink);
        Button open = makeButton("OPEN CHAT", GREEN, this::openBrowserChat);

        LinearLayout.LayoutParams actionParams =
                new LinearLayout.LayoutParams(0, dp(46), 1);
        actionParams.setMargins(0, 0, dp(5), 0);
        actions.addView(copy, actionParams);

        LinearLayout.LayoutParams openParams =
                new LinearLayout.LayoutParams(0, dp(46), 1);
        openParams.setMargins(dp(5), 0, 0, 0);
        actions.addView(open, openParams);

        networkCard.addView(actions);
        space(networkCard, 12);

        qrImage = new ImageView(this);
        qrImage.setAdjustViewBounds(true);
        qrImage.setScaleType(ImageView.ScaleType.FIT_CENTER);
        qrImage.setBackground(shape(Color.WHITE, BORDER, 10));
        qrImage.setPadding(dp(8), dp(8), dp(8), dp(8));

        LinearLayout.LayoutParams qrParams =
                new LinearLayout.LayoutParams(dp(170), dp(170));
        qrParams.gravity = Gravity.CENTER;
        networkCard.addView(qrImage, qrParams);

        TextView qrLabel = makeText(
                "SCAN TO JOIN LOCAL CHAT",
                10,
                MUTED,
                true
        );
        qrLabel.setGravity(Gravity.CENTER);
        networkCard.addView(qrLabel);

        addCard(content, networkCard);

        content.addView(label("SERVER INFORMATION"));

        LinearLayout info = card();

        uptimeValue = makeText("--", 12, GREEN, true);
        addInfo(info, "Server uptime", "--");
        addInfo(info, "Port", String.valueOf(ServerService.PORT));
        addInfo(info, "Mode", "LOCAL NETWORK");

        addCard(content, info);
    }

    private void refreshDashboard() {
        if (selectedTab != 0) return;

        if (!ServerService.running) {
            if (serverStatus != null) {
                serverStatus.setText("OFFLINE");
                serverStatus.setTextColor(RED);
            }

            if (statusAddress != null) statusAddress.setText("IP: --");
            if (networkAddress != null) networkAddress.setText("Server offline");
            if (onlineValue != null) onlineValue.setText("0");
            if (messageValue != null) messageValue.setText("0");
            if (fileValue != null) fileValue.setText("0");
            if (storageValue != null) storageValue.setText("--");
            if (qrImage != null) qrImage.setImageDrawable(null);
            return;
        }

        request("GET", "/api/dashboard", null, result -> {
            if (selectedTab != 0) return;

            try {
                JSONObject networkData = result.optJSONObject("network");
                JSONObject clients = result.optJSONObject("clients");
                JSONObject database = result.optJSONObject("database");
                JSONObject server = result.optJSONObject("server");

                String url = networkData != null
                        ? networkData.optString("join_url", "")
                        : "";

                int online = clients != null
                        ? clients.optInt("online", 0)
                        : 0;

                int messages = database != null
                        ? database.optInt("messages", 0)
                        : 0;

                int files = database != null
                        ? database.optInt("files", 0)
                        : 0;

                long bytes = database != null
                        ? database.optLong("file_bytes", 0)
                        : 0;

                long uptime = server != null
                        ? server.optLong("uptime_seconds", 0)
                        : 0;

                if (serverStatus != null) {
                    serverStatus.setText("ONLINE");
                    serverStatus.setTextColor(GREEN);
                }

                String ip = safeIp();

                if (statusAddress != null) {
                    statusAddress.setText("HOST IP: " + ip);
                }

                if (networkAddress != null) {
                    networkAddress.setText(
                            url.isEmpty()
                                    ? "http://" + ip + ":" + ServerService.PORT
                                    : url
                    );
                }

                if (onlineValue != null) {
                    onlineValue.setText(String.valueOf(online));
                }

                if (messageValue != null) {
                    messageValue.setText(String.valueOf(messages));
                }

                if (fileValue != null) {
                    fileValue.setText(String.valueOf(files));
                }

                if (storageValue != null) {
                    storageValue.setText(formatBytes(bytes));
                }

                if (uptimeValue != null) {
                    uptimeValue.setText(formatUptime(uptime));
                }

                loadQrImage();

            } catch (Exception ignored) {
            }
        });
    }

    private void loadQrImage() {
        if (qrImage == null || !ServerService.running) return;

        network.execute(() -> {
            HttpURLConnection connection = null;

            try {
                URL url = new URL(localBaseUrl() + "/api/qr.png");
                connection = (HttpURLConnection) url.openConnection();
                connection.setConnectTimeout(3000);
                connection.setReadTimeout(3000);

                try (InputStream input = connection.getInputStream()) {
                    Bitmap bitmap = BitmapFactory.decodeStream(input);

                    if (bitmap != null) {
                        runOnUiThread(() -> {
                            if (qrImage != null && selectedTab == 0) {
                                qrImage.setImageBitmap(bitmap);
                            }
                        });
                    }
                }

            } catch (Exception ignored) {
            } finally {
                if (connection != null) connection.disconnect();
            }
        });
    }

    private void startServer() {
        Intent intent = new Intent(this, ServerService.class);
        intent.setAction(ServerService.ACTION_START);

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForegroundService(intent);
        } else {
            startService(intent);
        }

        toast("Starting server...");
    }

    private void stopServer() {
        Intent intent = new Intent(this, ServerService.class);
        intent.setAction(ServerService.ACTION_STOP);
        startService(intent);
        toast("Stopping server...");
    }

    private void copyServerLink() {
        if (!ServerService.running) {
            toast("Server belum aktif.");
            return;
        }

        String link = "http://" + safeIp() + ":" + ServerService.PORT;

        ClipboardManager clipboard = (ClipboardManager)
                getSystemService(Context.CLIPBOARD_SERVICE);

        if (clipboard != null) {
            clipboard.setPrimaryClip(
                    ClipData.newPlainText("Server URL", link)
            );
            toast("Server link copied.");
        }
    }

    private void openBrowserChat() {
        if (!ServerService.running) {
            toast("Nyalakan server terlebih dahulu.");
            return;
        }

        String link = "http://" + safeIp() + ":" + ServerService.PORT;

        try {
            Intent intent = new Intent(
                    Intent.ACTION_VIEW,
                    android.net.Uri.parse(link)
            );
            startActivity(intent);
        } catch (Exception error) {
            toast("Browser tidak ditemukan.");
        }
    }

    // TERMINAL TAB

    private void buildTerminalTab() {
        content.addView(label("SERVER TERMINAL"));

        LinearLayout terminalCard = card();

        TextView title = makeText("LIVE SERVER LOG", 12, GREEN, true);
        terminalCard.addView(title);
        space(terminalCard, 8);

        terminalOutput = makeText(
                "Waiting for server logs...",
                11,
                GREEN,
                false
        );

        terminalOutput.setGravity(Gravity.TOP);
        terminalOutput.setPadding(dp(10), dp(10), dp(10), dp(10));
        terminalOutput.setBackground(shape(Color.rgb(5, 10, 13), BORDER, 10));

        terminalCard.addView(
                terminalOutput,
                lp(LinearLayout.LayoutParams.MATCH_PARENT, dp(250))
        );

        space(terminalCard, 10);

        Button clear = makeButton(
                "CLEAR TERMINAL VIEW",
                CYAN,
                () -> {
                    if (terminalOutput != null) {
                        terminalOutput.setText("");
                    }
                }
        );

        terminalCard.addView(clear);
        addCard(content, terminalCard);

        content.addView(label("ADMIN COMMAND CONSOLE"));

        LinearLayout commandCard = card();

        TextView description = makeText(
                "Admin commands are executed by the server.",
                11,
                MUTED,
                false
        );

        commandCard.addView(description);
        space(commandCard, 10);

        commandInput = new EditText(this);
        commandInput.setSingleLine(true);
        commandInput.setTextColor(WHITE);
        commandInput.setHintTextColor(MUTED);
        commandInput.setHint("/limit 100, /ban ID, /stop 30...");
        commandInput.setTextSize(13);
        commandInput.setPadding(dp(12), 0, dp(12), 0);
        commandInput.setBackground(shape(BG, BORDER, 10));
        commandInput.setImeOptions(EditorInfo.IME_ACTION_SEND);

        commandCard.addView(
                commandInput,
                lp(LinearLayout.LayoutParams.MATCH_PARENT, dp(48))
        );

        space(commandCard, 9);

        Button execute = makeButton(
                "EXECUTE COMMAND",
                GREEN,
                this::executeCommand
        );

        commandCard.addView(
                execute,
                lp(LinearLayout.LayoutParams.MATCH_PARENT, dp(48))
        );

        commandInput.setOnEditorActionListener((view, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_SEND) {
                executeCommand();
                return true;
            }
            return false;
        });

        addCard(content, commandCard);

        content.addView(label("AVAILABLE COMMANDS"));

        LinearLayout commands = card();

        addInfo(commands, "/limit [MB]", "Upload limit");
        addInfo(commands, "/ban [ID]", "Ban user");
        addInfo(commands, "/unban [ID]", "Unban user");
        addInfo(commands, "/stop [minutes]", "Auto stop");
        addInfo(commands, "/clear", "Clear terminal view");
        addInfo(commands, "/chatclear CONFIRM", "Clear chat history");

        addCard(content, commands);
    }

    private void refreshTerminal() {
        if (selectedTab != 1) return;

        if (!ServerService.running) {
            if (terminalOutput != null) {
                terminalOutput.setText("SERVER OFFLINE");
            }
            return;
        }

        request("GET", "/api/terminal", null, result -> {
            if (selectedTab != 1 || terminalOutput == null) return;

            JSONArray logs = result.optJSONArray("logs");

            if (logs == null || logs.length() == 0) {
                terminalOutput.setText("No activity yet.");
                return;
            }

            StringBuilder output = new StringBuilder();

            for (int i = 0; i < logs.length(); i++) {
                JSONObject entry = logs.optJSONObject(i);
                if (entry == null) continue;

                output.append("[")
                        .append(entry.optString("time", "--:--:--"))
                        .append("] ")
                        .append(entry.optString("event", "EVENT"))
                        .append("\n")
                        .append(entry.optString("detail", ""))
                        .append("\n\n");
            }

            terminalOutput.setText(output.toString());
        });
    }

    private void executeCommand() {
        if (commandInput == null) return;

        String command = commandInput.getText().toString().trim();

        if (command.isEmpty()) {
            toast("Masukkan command.");
            return;
        }

        if (command.equalsIgnoreCase("/clear")) {
            if (terminalOutput != null) terminalOutput.setText("");
            commandInput.setText("");
            return;
        }

        if (!ServerService.running) {
            toast("Server sedang offline.");
            return;
        }

        try {
            JSONObject body = new JSONObject();
            body.put("command", command);

            request("POST", "/api/admin/command", body.toString(), result -> {
                toast(result.optString("message", "Command diterima."));

                if (commandInput != null) {
                    commandInput.setText("");
                }

                refreshTerminal();
            });

        } catch (Exception error) {
            toast("Command gagal diproses.");
        }
    }

    // PHONE STATUS TAB

    private void buildPhoneTab() {
        content.addView(label("DEVICE MONITOR"));

        LinearLayout deviceCard = card();

        phoneDevice = makeText("--", 15, CYAN, true);
        phoneAndroid = makeText("--", 12, WHITE, false);

        deviceCard.addView(phoneDevice);
        space(deviceCard, 7);
        deviceCard.addView(phoneAndroid);

        addCard(content, deviceCard);

        content.addView(label("MEMORY"));

        LinearLayout memoryCard = card();

        phoneRam = makeText("--", 17, GREEN, true);
        phoneStorage = makeText("--", 17, GREEN, true);

        memoryCard.addView(makeText("RAM", 11, MUTED, true));
        memoryCard.addView(phoneRam);
        space(memoryCard, 12);
        memoryCard.addView(makeText("INTERNAL STORAGE", 11, MUTED, true));
        memoryCard.addView(phoneStorage);

        addCard(content, memoryCard);

        content.addView(label("BATTERY"));

        LinearLayout batteryCard = card();

        phoneBattery = makeText("--", 17, GREEN, true);
        phoneTemperature = makeText("--", 12, WHITE, false);

        batteryCard.addView(phoneBattery);
        space(batteryCard, 7);
        batteryCard.addView(phoneTemperature);

        addCard(content, batteryCard);

        content.addView(label("PROCESSOR & NETWORK"));

        LinearLayout systemCard = card();

        phoneCpu = makeText("--", 12, WHITE, true);
        phoneWifi = makeText("--", 12, WHITE, true);

        addInfo(
                systemCard,
                "CPU cores",
                String.valueOf(Runtime.getRuntime().availableProcessors())
        );

        systemCard.addView(phoneCpu);
        space(systemCard, 9);
        systemCard.addView(phoneWifi);

        addCard(content, systemCard);

        content.addView(label("APPLICATION"));

        LinearLayout appCard = card();

        addInfo(appCard, "Application", "Drezz Local Server-Chat");
        addInfo(appCard, "Server port", String.valueOf(ServerService.PORT));
        addInfo(appCard, "Min Android", "Android 8.0+");
        addInfo(appCard, "Architecture", Build.SUPPORTED_ABIS[0]);

        Button diagnostics = makeButton(
                "SHARE DEVICE DIAGNOSTICS",
                CYAN,
                this::shareDiagnostics
        );
        LinearLayout.LayoutParams diagnosticParams =
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT, dp(48)
                );
        diagnosticParams.setMargins(0, dp(8), 0, 0);
        appCard.addView(diagnostics, diagnosticParams);

        addCard(content, appCard);
    }

    private void shareDiagnostics() {
        ActivityManager manager = (ActivityManager) getSystemService(ACTIVITY_SERVICE);
        ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
        if (manager != null) manager.getMemoryInfo(memory);

        String report = "Drezz Local Server-Chat diagnostics\\n"
                + "Device: " + Build.MANUFACTURER + " " + Build.MODEL + "\\n"
                + "Android: " + Build.VERSION.RELEASE + " (SDK " + Build.VERSION.SDK_INT + ")\\n"
                + "ABI: " + Build.SUPPORTED_ABIS[0] + "\\n"
                + "CPU cores: " + Runtime.getRuntime().availableProcessors() + "\\n"
                + "Available RAM: " + formatBytes(memory.availMem) + "\\n"
                + "Server: " + (ServerService.running ? "running" : "stopped") + "\\n"
                + "Port: " + ServerService.PORT;

        Intent share = new Intent(Intent.ACTION_SEND);
        share.setType("text/plain");
        share.putExtra(Intent.EXTRA_SUBJECT, "Drezz Chat device diagnostics");
        share.putExtra(Intent.EXTRA_TEXT, report);
        startActivity(Intent.createChooser(share, "Share diagnostics"));
    }

    private void refreshPhoneStatus() {
        if (selectedTab != 2) return;

        try {
            if (phoneDevice != null) {
                phoneDevice.setText(Build.MANUFACTURER + " " + Build.MODEL);
            }

            if (phoneAndroid != null) {
                phoneAndroid.setText(
                        "Android " + Build.VERSION.RELEASE +
                                " · SDK " + Build.VERSION.SDK_INT
                );
            }

            ActivityManager manager = (ActivityManager)
                    getSystemService(ACTIVITY_SERVICE);

            ActivityManager.MemoryInfo memory =
                    new ActivityManager.MemoryInfo();

            if (manager != null) {
                manager.getMemoryInfo(memory);

                long totalRam = memory.totalMem;
                long availableRam = memory.availMem;
                long usedRam = totalRam - availableRam;

                if (phoneRam != null) {
                    phoneRam.setText(
                            formatBytes(usedRam) + " / " +
                                    formatBytes(totalRam) +
                                    " · Free " + formatBytes(availableRam)
                    );
                }
            }

            StatFs stat = new StatFs(getFilesDir().getAbsolutePath());

            if (phoneStorage != null) {
                phoneStorage.setText(
                        "Free " + formatBytes(stat.getAvailableBytes()) +
                                " / " + formatBytes(stat.getTotalBytes())
                );
            }

            Intent batteryIntent = registerReceiver(
                    null,
                    new android.content.IntentFilter(Intent.ACTION_BATTERY_CHANGED)
            );

            if (batteryIntent != null) {
                int level = batteryIntent.getIntExtra(
                        BatteryManager.EXTRA_LEVEL,
                        -1
                );

                int scale = batteryIntent.getIntExtra(
                        BatteryManager.EXTRA_SCALE,
                        100
                );

                int temperature = batteryIntent.getIntExtra(
                        BatteryManager.EXTRA_TEMPERATURE,
                        -1
                );

                if (phoneBattery != null) {
                    phoneBattery.setText(
                            level >= 0
                                    ? (level * 100 / Math.max(scale, 1)) + "%"
                                    : "Unavailable"
                    );
                }

                if (phoneTemperature != null) {
                    phoneTemperature.setText(
                            temperature >= 0
                                    ? String.format(
                                            Locale.US,
                                            "Battery temperature: %.1f °C",
                                            temperature / 10.0
                                    )
                                    : "Temperature unavailable"
                    );
                }
            }

            if (phoneCpu != null) {
                phoneCpu.setText(
                        "CPU cores: " +
                                Runtime.getRuntime().availableProcessors() +
                                "\nABI: " + Build.SUPPORTED_ABIS[0]
                );
            }

            if (phoneWifi != null) {
                WifiManager wifi = (WifiManager)
                        getApplicationContext().getSystemService(WIFI_SERVICE);

                boolean enabled = wifi != null && wifi.isWifiEnabled();

                phoneWifi.setText(
                        "Wi-Fi: " + (enabled ? "ENABLED" : "DISABLED") +
                                "\nLocal IP: " + safeIp()
                );
            }

        } catch (Exception error) {
            toast("Gagal membaca sebagian informasi perangkat.");
        }
    }

    // NETWORK HELPERS

    private interface JsonCallback {
        void onResult(JSONObject result);
    }

    private String localBaseUrl() {
        return "http://127.0.0.1:" + ServerService.PORT;
    }

    private String safeIp() {
        String ip = NetworkUtils.getLocalIp();
        return ip != null ? ip : "127.0.0.1";
    }

    private void request(
            String method,
            String path,
            String body,
            JsonCallback callback
    ) {
        network.execute(() -> {
            HttpURLConnection connection = null;

            try {
                URL url = new URL(localBaseUrl() + path);
                connection = (HttpURLConnection) url.openConnection();
                connection.setRequestMethod(method);
                connection.setConnectTimeout(4000);
                connection.setReadTimeout(4000);
                connection.setRequestProperty("Accept", "application/json");

                if (body != null) {
                    connection.setDoOutput(true);
                    connection.setRequestProperty(
                            "Content-Type",
                            "application/json; charset=UTF-8"
                    );

                    try (OutputStream output = connection.getOutputStream()) {
                        output.write(body.getBytes("UTF-8"));
                    }
                }

                int status = connection.getResponseCode();

                InputStream input = status >= 200 && status < 400
                        ? connection.getInputStream()
                        : connection.getErrorStream();

                if (input == null) {
                    throw new IllegalStateException("Empty response");
                }

                StringBuilder response = new StringBuilder();

                try (BufferedReader reader = new BufferedReader(
                        new InputStreamReader(input, "UTF-8")
                )) {
                    String line;

                    while ((line = reader.readLine()) != null) {
                        response.append(line);
                    }
                }

                JSONObject json = new JSONObject(response.toString());

                runOnUiThread(() -> {
                    if (callback != null && !isFinishing()) {
                        callback.onResult(json);
                    }
                });

            } catch (Exception error) {
                runOnUiThread(() -> {
                    if (selectedTab == 0 && serverStatus != null
                            && !ServerService.running) {
                        serverStatus.setText("OFFLINE");
                        serverStatus.setTextColor(RED);
                    }
                });

            } finally {
                if (connection != null) {
                    connection.disconnect();
                }
            }
        });
    }

    private String formatBytes(long bytes) {
        if (bytes < 1024) return bytes + " B";

        if (bytes < 1024L * 1024L) {
            return String.format(Locale.US, "%.1f KB", bytes / 1024.0);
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

    private String formatUptime(long seconds) {
        long days = seconds / 86400;
        long hours = (seconds % 86400) / 3600;
        long minutes = (seconds % 3600) / 60;
        long remainingSeconds = seconds % 60;

        if (days > 0) {
            return days + "d " + hours + "h " + minutes + "m";
        }

        if (hours > 0) {
            return hours + "h " + minutes + "m";
        }

        return minutes + "m " + remainingSeconds + "s";
    }

    private void toast(String message) {
        Toast.makeText(this, message, Toast.LENGTH_SHORT).show();
    }

    @Override
    protected void onResume() {
        super.onResume();
        activityVisible = true;
        handler.removeCallbacks(refreshTask);
        handler.post(refreshTask);
    }

    @Override
    protected void onPause() {
        activityVisible = false;
        handler.removeCallbacks(refreshTask);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        activityVisible = false;
        handler.removeCallbacksAndMessages(null);
        network.shutdownNow();
        super.onDestroy();
    }
    }
