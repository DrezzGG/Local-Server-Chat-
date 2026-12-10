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
    private static final int NOTIF_ID = 1;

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
            startForeground(
                    NOTIF_ID,
                    buildNotification("Menyalakan server...")
            );

            if (!running && !starting) {
                starting = true;
                lastMessage = "Menyalakan server...";

                executeSafely(this::startServerTask);
            }

        } else if (ACTION_STOP.equals(action)) {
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

        return START_NOT_STICKY;
    }

    private void executeSafely(Runnable task) {
        try {
            worker.execute(task);
        } catch (RejectedExecutionException ignored) {
            lastMessage = "Service tidak tersedia";
            starting = false;
        }
    }

    private void startServerTask() {
        try {
            acquireLocks();

            // Gunakan penyimpanan internal aplikasi.
            File dataDir = getFilesDir();

            if (dataDir == null || !dataDir.exists()) {
                throw new IllegalStateException(
                        "Penyimpanan internal tidak tersedia"
                );
            }

            PythonBridge.start(
                    getApplicationContext(),
                    PORT,
                    dataDir.getAbsolutePath()
            );

            running = true;

            String ip = NetworkUtils.getLocalIp();

            String url = "http://" +
                    (ip != null ? ip : "IP-tidak-ketemu") +
                    ":" + PORT;

            lastMessage = "Server jalan di " + url;
            updateNotification(lastMessage);

        } catch (Throwable error) {
            running = false;

            String message = error.getMessage();
            lastMessage = "Gagal start: " +
                    (message != null ? message : error.getClass().getSimpleName());

            releaseLocks();
            stopForeground(true);
            stopSelf();

        } finally {
            starting = false;
        }
    }

    private void acquireLocks() {
        PowerManager pm =
                (PowerManager) getSystemService(POWER_SERVICE);

        if (pm != null && wakeLock == null) {
            wakeLock = pm.newWakeLock(
                    PowerManager.PARTIAL_WAKE_LOCK,
                    "DrezzServerChat:wake"
            );

            wakeLock.setReferenceCounted(false);
            wakeLock.acquire();
        }

        WifiManager wm =
                (WifiManager) getApplicationContext()
                        .getSystemService(WIFI_SERVICE);

        if (wm != null && wifiLock == null) {
            wifiLock = wm.createWifiLock(
                    WifiManager.WIFI_MODE_FULL_HIGH_PERF,
                    "DrezzServerChat:wifi"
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
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationManager nm =
                    (NotificationManager) getSystemService(
                            NOTIFICATION_SERVICE
                    );

            if (nm != null) {
                NotificationChannel channel =
                        new NotificationChannel(
                                CHANNEL_ID,
                                "Drezz Server",
                                NotificationManager.IMPORTANCE_LOW
                        );

                channel.setDescription(
                        "Status Drezz Local Server-Chat"
                );

                nm.createNotificationChannel(channel);
            }
        }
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
        NotificationManager nm =
                (NotificationManager) getSystemService(
                        NOTIFICATION_SERVICE
                );

        if (nm != null) {
            nm.notify(NOTIF_ID, buildNotification(message));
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

        releaseLocks();
        worker.shutdown();

        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
            }
