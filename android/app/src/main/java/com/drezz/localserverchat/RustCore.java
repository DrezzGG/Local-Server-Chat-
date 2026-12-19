package com.drezz.localserverchat;

/**
 * Optional Rust native helpers. The app remains fully functional when the
 * native library is unavailable; callers can use a Java fallback.
 */
public final class RustCore {
    private static final boolean AVAILABLE;

    static {
        boolean loaded;
        try {
            System.loadLibrary("drezz_core");
            loaded = true;
        } catch (UnsatisfiedLinkError error) {
            loaded = false;
        }
        AVAILABLE = loaded;
    }

    private RustCore() {
    }

    public static boolean isAvailable() {
        return AVAILABLE;
    }

    /**
     * Returns a non-cryptographic FNV-1a checksum, or -1 if native code is
     * unavailable or the input could not be processed.
     */
    public static long checksum(byte[] data) {
        if (data == null) {
            throw new IllegalArgumentException("Data tidak boleh null");
        }
        if (AVAILABLE) {
            return nativeChecksum(data);
        }

        long hash = 0xcbf29ce484222325L;
        for (byte value : data) {
            hash ^= value & 0xffL;
            hash *= 0x100000001b3L;
        }
        return hash;
    }

    private static native long nativeChecksum(byte[] data);
}
