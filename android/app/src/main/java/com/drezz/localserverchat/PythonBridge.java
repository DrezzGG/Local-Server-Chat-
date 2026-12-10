package com.drezz.localserverchat;

import android.content.Context;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

public final class PythonBridge {

    private PythonBridge() {
    }

    private static synchronized void ensureStarted(Context context) {
        if (context == null) {
            throw new IllegalArgumentException("Context tidak boleh null");
        }

        if (!Python.isStarted()) {
            Python.start(
                new AndroidPlatform(context.getApplicationContext())
            );
        }
    }

    private static PyObject getMainModule() {
        if (!Python.isStarted()) {
            throw new IllegalStateException(
                "Python runtime belum dijalankan"
            );
        }

        return Python.getInstance().getModule("main");
    }

    public static synchronized String start(
        Context context,
        int port,
        String dataDir
    ) {
        if (port < 1 || port > 65535) {
            throw new IllegalArgumentException("Port tidak valid");
        }

        if (dataDir == null || dataDir.trim().isEmpty()) {
            throw new IllegalArgumentException("Data directory kosong");
        }

        ensureStarted(context);

        PyObject result = getMainModule().callAttr(
            "start_server",
            port,
            dataDir
        );

        return result == null ? "" : result.toString();
    }

    public static synchronized void stop() {
        if (!Python.isStarted()) {
            return;
        }

        getMainModule().callAttr("stop_server");
    }

    public static synchronized boolean isRunning() {
        if (!Python.isStarted()) {
            return false;
        }

        return getMainModule()
            .callAttr("is_running")
            .toBoolean();
    }
            }
