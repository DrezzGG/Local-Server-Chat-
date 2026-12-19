# Drezz Rust Core

The Rust core is an optional Android native library loaded by `RustCore`.
The first native utility batches a complete byte array into one JNI call and
computes an FNV-1a 64-bit checksum for non-security diagnostics.

This checksum is **not cryptographic** and must never be used for
authentication, signatures, or security-sensitive file verification.

The Java fallback preserves behavior if the native library is unavailable.
Supported Android ABIs: `armeabi-v7a` and `arm64-v8a`.
