use jni::objects::{JByteArray, JClass};
use jni::sys::jlong;
use jni::JNIEnv;

const MAX_CHECKSUM_BYTES: i32 = 1024 * 1024;

/// Fast, non-cryptographic FNV-1a checksum for small in-memory buffers.
/// Never use this value for authentication, signatures, or security decisions.
fn checksum(bytes: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in bytes {
        hash ^= *byte as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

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

    checksum(&bytes) as jlong
}

#[cfg(test)]
mod tests {
    use super::checksum;

    #[test]
    fn checksum_is_stable_for_known_input() {
        assert_eq!(checksum(b"hello"), 0xa430d84680aabd0b);
    }

    #[test]
    fn checksum_handles_empty_input() {
        assert_eq!(checksum(b""), 0xcbf29ce484222325);
    }

    #[test]
    fn checksum_distinguishes_different_inputs() {
        assert_ne!(checksum(b"chat"), checksum(b"file"));
    }
}
