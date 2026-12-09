package com.drezz.localserverchat;

import android.content.Context;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

/** Satu-satunya tempat Java memanggil Python. */
public final class PythonBridge {

    private PythonBridge() {}

    private static synchronized void init(Context ctx) {
        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(ctx.getApplicationContext()));
        }
    }

    private static PyObject module() {
        return Python.getInstance().getModule("main");
    }

    public static String start(Context ctx, int port, String dataDir) {
        init(ctx);
        return module().callAttr("start_server", port, dataDir).toString();
    }

    public static void stop() {
        if (Python.isStarted()) {
            module().callAttr("stop_server");
        }
    }

    public static boolean isRunning() {
        if (!Python.isStarted()) return false;
        return module().callAttr("is_running").toBoolean();
    }
      }
