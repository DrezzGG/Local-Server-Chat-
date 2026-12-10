package com.drezz.localserverchat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;

public class ServerService extends Service {

    public static final String ACTION_START =
            "com.drezz.localserverchat.START";

    public static final String ACTION_STOP =
            "com.drezz.localserverchat.STOP";

    public static final int PORT = 8080;

    private static final String CHANNEL_ID = "server_channel";
    private static final int NOTIFICATION_ID = 1;

    public static volatile boolean running = false;
    public static volatile boolean starting = false;
    public static volatile String lastMessage = "Server mati";

    private final ExecutorService worker =
            Executors.newSingleThreadExecutor();

    private PowerManager.WakeLock wakeLock;
    private WifiManager.WifiLock wifiLock;

    @Override
    public void onCreate() {
        super.onCreate();
        createNotificationChannel();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String action = intent != null ? intent.getAction() : null;

        if (ACTION_START.equals(action)) {
            handleStart(startId);
        } else if (ACTION_STOP.equals(action)) {
            handleStop(startId);
        }

        return START_NOT_STICKY;
    }

    private void handleStart(int startId) {
        if (running || starting) {
            updateNotification(
                    running ? "Server aktif" : "Server sedang menyala..."
            );
            return;
        }

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForeground(
                    NOTIFICATION_ID,
                    buildNotification("Menyalakan server...")
            );
        } else {
            startForeground(
                    NOTIFICATION_ID,
                    buildNotification("Menyalakan server...")
            );
        }

        starting = true;
        lastMessage = "Menyalakan server...";

        executeSafely(this::startServerTask);
    }

    private void handleStop(int startId) {
        lastMessage = "Mematikan server...";

        executeSafely(() -> {
            try {
                PythonBridge.stop();
            } catch (Throwable error) {
                lastMessage = "Server dihentikan";
            }

            running = false;
            starting = false;
            lastMessage = "Server mati";

            releaseLocks();
            stopForeground(true);
            stopSelfResult(startId);
        });
    }

    private void executeSafely(Runnable task) {
        try {
            worker.execute(task);
        } catch (RejectedExecutionException error) {
            starting = false;
            running = false;
            lastMessage = "Service tidak tersedia";
            releaseLocks();
            stopForeground(true);
            stopSelf();
        }
    }

    private void startServerTask() {
        try {
            acquireLocks();

            File dataDir = getFilesDir();

            if (dataDir == null || !dataDir.exists()) {
                throw new IllegalStateException(
                        "Penyimpanan internal tidak tersedia"
                );
            }

            String result = PythonBridge.start(
                    getApplicationContext(),
                    PORT,
                    dataDir.getAbsolutePath()
            );

            if (!PythonBridge.isRunning()) {
                throw new IllegalStateException(
                        result != null && !result.trim().isEmpty()
                                ? result
                                : "Python server gagal berjalan"
                );
            }

            running = true;

            String ip = NetworkUtils.getLocalIp();

            String address = ip != null
                    ? ip
                    : "IP tidak ditemukan";

            lastMessage = "Server aktif di http://" +
                    address + ":" + PORT;

            updateNotification(lastMessage);

        } catch (Throwable error) {
            running = false;

            String message = error.getMessage();

            lastMessage = "Gagal start: " +
                    (message != null
                            ? message
                            : error.getClass().getSimpleName());

            try {
                PythonBridge.stop();
            } catch (Throwable ignored) {
            }

            releaseLocks();
            stopForeground(true);
            stopSelf();

        } finally {
            starting = false;
        }
    }

    private void acquireLocks() {
        PowerManager powerManager =
                (PowerManager) getSystemService(POWER_SERVICE);

        if (powerManager != null &&
                (wakeLock == null || !wakeLock.isHeld())) {

            wakeLock = powerManager.newWakeLock(
                    PowerManager.PARTIAL_WAKE_LOCK,
                    "DrezzServerChat:WakeLock"
            );

            wakeLock.setReferenceCounted(false);
            wakeLock.acquire();
        }

        WifiManager wifiManager =
                (WifiManager) getApplicationContext()
                        .getSystemService(WIFI_SERVICE);

        if (wifiManager != null &&
                (wifiLock == null || !wifiLock.isHeld())) {

            wifiLock = wifiManager.createWifiLock(
                    WifiManager.WIFI_MODE_FULL_HIGH_PERF,
                    "DrezzServerChat:WifiLock"
            );

            wifiLock.setReferenceCounted(false);
            wifiLock.acquire();
        }
    }

    private void releaseLocks() {
        try {
            if (wakeLock != null && wakeLock.isHeld()) {
                wakeLock.release();
            }
        } catch (Throwable ignored) {
        }

        try {
            if (wifiLock != null && wifiLock.isHeld()) {
                wifiLock.release();
            }
        } catch (Throwable ignored) {
        }

        wakeLock = null;
        wifiLock = null;
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            return;
        }

        NotificationManager manager =
                (NotificationManager) getSystemService(
                        NOTIFICATION_SERVICE
                );

        if (manager == null) {
            return;
        }

        NotificationChannel channel =
                new NotificationChannel(
                        CHANNEL_ID,
                        "Drezz Server",
                        NotificationManager.IMPORTANCE_LOW
                );

        channel.setDescription(
                "Status Drezz Local Server-Chat"
        );

        manager.createNotificationChannel(channel);
    }

    private Notification buildNotification(String message) {
        Notification.Builder builder;

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            builder = new Notification.Builder(this, CHANNEL_ID);
        } else {
            builder = new Notification.Builder(this);
        }

        return builder
                .setContentTitle("Drezz Local Server-Chat")
                .setContentText(message)
                .setSmallIcon(android.R.drawable.stat_notify_sync)
                .setOngoing(true)
                .setOnlyAlertOnce(true)
                .build();
    }

    private void updateNotification(String message) {
        NotificationManager manager =
                (NotificationManager) getSystemService(
                        NOTIFICATION_SERVICE
                );

        if (manager != null) {
            manager.notify(
                    NOTIFICATION_ID,
                    buildNotification(message)
            );
        }
    }

    @Override
    public void onDestroy() {
        try {
            PythonBridge.stop();
        } catch (Throwable ignored) {
        }

        running = false;
        starting = false;
        lastMessage = "Server mati";

        releaseLocks();
        worker.shutdown();

        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
    }
