from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RustCoreSourceTests(unittest.TestCase):
    def test_rust_jni_checksum_is_declared(self):
        source = (ROOT / "native/rust-core/src/lib.rs").read_text()
        self.assertIn("Java_com_drezz_localserverchat_RustCore_nativeChecksum", source)
        self.assertIn("wrapping_mul", source)

    def test_java_fallback_is_available(self):
        source = (ROOT / "android/app/src/main/java/com/drezz/localserverchat/RustCore.java").read_text()
        self.assertIn('System.loadLibrary("drezz_core")', source)
        self.assertIn("if (AVAILABLE)", source)
        self.assertIn("hash *= 0x100000001b3L", source)


if __name__ == "__main__":
    unittest.main()
