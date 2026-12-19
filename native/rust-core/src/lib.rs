use jni::objects::{JByteArray, JClass};
use jni::sys::jlong;
use jni::JNIEnv;

const MAX_CHECKSUM_BYTES: i32 = 1024 * 1024;

/// Fast, non-cryptographic checksum for small in-memory buffers.
/// Do not use this value for authentication, signatures, or file integrity.
#[no_mangle]
pub extern "system" fn Java_com_drezz_localserverchat_RustCore_nativeChecksum(
    mut env: JNIEnv,
    _class: JClass,
    data: JByteArray,
) -> jlong {
    let length = match env.get_array_length(&data) {
        Ok(value) => value,
        Err(_) => return -1,
    };
    if length < 0 || length > MAX_CHECKSUM_BYTES {
        return -1;
    }

    let bytes = match env.convert_byte_array(&data) {
        Ok(value) => value,
        Err(_) => return -1,
    };

    // Process the complete small buffer in one JNI call to avoid per-byte
    // JNI overhead. Large file streaming belongs in a separate API.
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in bytes {
        hash ^= byte as u8 as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash as jlong
}
