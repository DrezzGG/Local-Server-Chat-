package com.drezz.localserverchat;

/**
 * Optional Rust native helpers. The app remains fully functional when the
 * native library is unavailable; callers can use a Java fallback.
 */
public final class RustCore {
    private static final boolean AVAILABLE;
    private static final int MAX_CHECKSUM_BYTES = 1024 * 1024;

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
     * Computes a non-cryptographic FNV-1a checksum for small in-memory buffers.
     * This is not a file-integrity or security primitive.
     */
    public static long checksum(byte[] data) {
        if (data == null) {
            throw new IllegalArgumentException("Data tidak boleh null");
        }
        if (data.length > MAX_CHECKSUM_BYTES) {
            throw new IllegalArgumentException("Buffer checksum maksimal 1 MiB");
        }
        if (AVAILABLE) {
            long result = nativeChecksum(data);
            if (result != -1) {
                return result;
            }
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
