use jni::objects::{JByteArray, JClass};
use jni::sys::jlong;
use jni::JNIEnv;

/// Fast, non-cryptographic checksum for in-process transfer diagnostics.
/// Do not use this value for authentication, signatures, or integrity security.
#[no_mangle]
pub extern "system" fn Java_com_drezz_localserverchat_RustCore_nativeChecksum(
    mut env: JNIEnv,
    _class: JClass,
    data: JByteArray,
) -> jlong {
    let bytes = match env.convert_byte_array(&data) {
        Ok(value) => value,
        Err(_) => return -1,
    };

    // FNV-1a 64-bit. One JNI call processes the complete byte array to avoid
    // per-byte JNI overhead.
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in bytes {
        hash ^= byte as u8 as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash as jlong
}
