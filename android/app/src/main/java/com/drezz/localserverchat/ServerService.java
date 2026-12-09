package com.drezz.localserverchat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.net.wifi.WifiManager;
import android.os.IBinder;
import android.os.PowerManager;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

package com.drezz.localserverchat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.net.wifi.WifiManager;
import android.os.IBinder;
import android.os.PowerManager;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class ServerService extends Service {

    public static final String ACTION_START = "com.drezz.localserverchat.START";
    public static final String ACTION_STOP = "com.drezz.localserverchat.STOP";
    public static final int PORT = 8080;

    private static final String CHANNEL_ID = "server_channel";
    private static final int NOTIF_ID = 1;

    public static volatile boolean running = false;
    public static volatile boolean starting = false;
    public static volatile String lastMessage = "Server mati";

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private PowerManager.WakeLock wakeLock;
    private WifiManager.WifiLock wifiLock;

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String action = intent != null ? intent.getAction() : null;

        if (ACTION_START.equals(action)) {
            startForeground(NOTIF_ID, buildNotification("Menyalakan server..."));

            if (!running && !starting) {
                starting = true;
                lastMessage = "Menyalakan server...";
                worker.execute(this::startServerTask);
            }
        } else if (ACTION_STOP.equals(action)) {
            lastMessage = "Mematikan server...";
            worker.execute(() -> {
                try {
                    PythonBridge.stop();
                } catch (Throwable ignored) {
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

    private void startServerTask() {
        try {
            acquireLocks();

            File dir = getExternalFilesDir(null);
            if (dir == null) dir = getFilesDir();

            PythonBridge.start(this, PORT, dir.getAbsolutePath());

            running = true;

            String ip = NetworkUtils.getLocalIp();
            String url = "http://" +
                    (ip != null ? ip : "IP-tidak-ketemu") +
                    ":" + PORT;

            lastMessage = "Server jalan di " + url;
            notify(lastMessage);

        } catch (Throwable t) {
            running = false;
            lastMessage = "Gagal start: " + t.getMessage();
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
            wifiLock.acquire();
        }
    }

    private void releaseLocks() {
        if (wakeLock != null && wakeLock.isHeld()) {
            wakeLock.release();
        }

        if (wifiLock != null && wifiLock.isHeld()) {
            wifiLock.release();
        }

        wakeLock = null;
        wifiLock = null;
    }

    private Notification buildNotification(String text) {
        NotificationManager nm =
                (NotificationManager) getSystemService(NOTIFICATION_SERVICE);

        if (nm != null) {
            nm.createNotificationChannel(new NotificationChannel(
                    CHANNEL_ID,
                    "Server",
                    NotificationManager.IMPORTANCE_LOW
            ));
        }

        return new Notification.Builder(this, CHANNEL_ID)
                .setContentTitle("Drezz Local Server-Chat")
                .setContentText(text)
                .setSmallIcon(android.R.drawable.stat_notify_sync)
                .setOngoing(true)
                .build();
    }

    private void notify(String text) {
        NotificationManager nm =
                (NotificationManager) getSystemService(NOTIFICATION_SERVICE);

        if (nm != null) {
            nm.notify(NOTIF_ID, buildNotification(text));
        }
    }

    @Override
    public void onDestroy() {
        worker.shutdown();
        releaseLocks();

        running = false;
        starting = false;

        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}


public class ServerService extends Service {

    public static final String ACTION_START = "com.drezz.localserverchat.START";
    public static final String ACTION_STOP = "com.drezz.localserverchat.STOP";
    public static final int PORT = 8080;

    private static final String CHANNEL_ID = "server_channel";
    private static final int NOTIF_ID = 1;

    public static volatile boolean running = false;
    public static volatile boolean starting = false;
    public static volatile String lastMessage = "Server mati";

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private PowerManager.WakeLock wakeLock;

package com.drezz.localserverchat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.net.wifi.WifiManager;
import android.os.IBinder;
import android.os.PowerManager;

import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class ServerService extends Service {

    public static final String ACTION_START = "com.drezz.localserverchat.START";
    public static final String ACTION_STOP = "com.drezz.localserverchat.STOP";
    public static final int PORT = 8080;

    private static final String CHANNEL_ID = "server_channel";
    private static final int NOTIF_ID = 1;

    public static volatile boolean running = false;
    public static volatile boolean starting = false;
    public static volatile String lastMessage = "Server mati";

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private PowerManager.WakeLock wakeLock;
    private WifiManager.WifiLock wifiLock;

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String action = intent != null ? intent.getAction() : null;

        if (ACTION_START.equals(action)) {
            startForeground(NOTIF_ID, buildNotification("Menyalakan server..."));

            if (!running && !starting) {
                starting = true;
                lastMessage = "Menyalakan server...";
                worker.execute(this::startServerTask);
            }

        } else if (ACTION_STOP.equals(action)) {
            lastMessage = "Mematikan server...";

            worker.execute(() -> {
                try {
                    PythonBridge.stop();
                } catch (Throwable ignored) {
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

    private void startServerTask() {
        try {
            acquireLocks();

            File dir = getExternalFilesDir(null);
            if (dir == null) {
                dir = getFilesDir();
            }

            PythonBridge.start(this, PORT, dir.getAbsolutePath());

            running = true;

            String ip = NetworkUtils.getLocalIp();
            String url = "http://" +
                    (ip != null ? ip : "IP-tidak-ketemu") +
                    ":" + PORT;

            lastMessage = "Server jalan di " + url;
            notify(lastMessage);

        } catch (Throwable t) {
            running = false;
            lastMessage = "Gagal start: " + t.getMessage();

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
            wifiLock.acquire();
        }
    }

    private void releaseLocks() {
        if (wakeLock != null && wakeLock.isHeld()) {
            wakeLock.release();
        }

        if (wifiLock != null && wifiLock.isHeld()) {
            wifiLock.release();
        }

        wakeLock = null;
        wifiLock = null;
    }

    private Notification buildNotification(String text) {
        NotificationManager nm =
                (NotificationManager) getSystemService(NOTIFICATION_SERVICE);

        if (nm != null) {
            nm.createNotificationChannel(new NotificationChannel(
                    CHANNEL_ID,
                    "Server",
                    NotificationManager.IMPORTANCE_LOW
            ));
        }

        return new Notification.Builder(this, CHANNEL_ID)
                .setContentTitle("Drezz Local Server-Chat")
                .setContentText(text)
                .setSmallIcon(android.R.drawable.stat_notify_sync)
                .setOngoing(true)
                .build();
    }

    private void notify(String text) {
        NotificationManager nm =
                (NotificationManager) getSystemService(NOTIFICATION_SERVICE);

        if (nm != null) {
            nm.notify(NOTIF_ID, buildNotification(text));
        }
    }

    @Override
    public void onDestroy() {
        worker.shutdown();
        releaseLocks();

        running = false;
        starting = false;

        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}

 + (ip != null ? ip : "IP-tidak-ketemu") + ":" + PORT;
            lastMessage = "Server jalan di " + url;
            notify(lastMessage);
        } catch (Throwable t) {
ificationChannel(new NotificationChannel(
                    CHANNEL_ID, "Server", NotificationManager.IMPORTANCE_LOW));
        }
        return new Notification.Builder(this, CHANNEL_ID)
                .setContentTitle("Drezz Local Server-Chat")
                .setContentText(text)
                .setSmallIcon(android.R.drawable.stat_notify_sync)
                .setOngoing(true)
                .build();
    }

    private void notify(String text) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm != null) nm.notify(NOTIF_ID, buildNotification(text));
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
