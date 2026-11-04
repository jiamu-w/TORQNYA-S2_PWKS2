"""Wire layout and input bounds; builders never import a radio driver."""
import importlib.util
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wifi_frames", ROOT / "lib/wifi_frames.py")
frames = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frames)
A = bytes.fromhex("020000000001")
B = bytes.fromhex("020000000002")
C = bytes.fromhex("020000000003")
D = bytes.fromhex("020000000004")


class FrameTests(unittest.TestCase):
    def test_beacon_golden(self):
        actual = frames.beacon(A, bssid=C, ssid="Lab", channel=6, interval=0x1234,
                               capability=0x5678, timestamp=0x1122334455667788, seq=0xabc)
        expected = bytes.fromhex(
            "80000000 ffffffffffff 020000000001 020000000003 c0ab "
            "8877665544332211 3412 7856 00034c6162 010482848b96 030106")
        self.assertEqual(actual, expected)
        self.assertIsInstance(actual, bytearray)

    def test_probe_request_golden(self):
        self.assertEqual(frames.probe_request(A, seq=0x123), bytes.fromhex(
            "40000000 ffffffffffff 020000000001 ffffffffffff 3012 0000 010482848b96"))
        directed = frames.probe_request(A, destination=B, bssid=C, ssid=b"X")
        self.assertEqual(directed[4:22], B + A + C)
        self.assertEqual(directed[24:27], b"\0\x01X")

    def test_probe_response(self):
        actual = frames.probe_response(A, B, bssid=C, ssid=b"Lab", channel=6)
        beacon = frames.beacon(A, bssid=C, ssid=b"Lab", channel=6)
        self.assertEqual(actual[0], 0x50)
        self.assertEqual(actual[4:10], B)
        self.assertEqual(actual[10:], beacon[10:])

    def test_action_body_is_caller_defined(self):
        frame = frames.action(A, B, C, 127, b"\x02\x00\x00\x01Lab")
        self.assertEqual(frame[:4], b"\xd0\0\0\0")
        self.assertEqual(frame[4:22], B + A + C)
        self.assertEqual(frame[24:], b"\x7f\x02\x00\x00\x01Lab")

    def test_data_ds_addressing_fragment_and_duration(self):
        for to_ds, from_ds in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(to_ds=to_ds, from_ds=from_ds):
                four = to_ds and from_ds
                frame = frames.data(A, B, C, b"body", to_ds=to_ds, from_ds=from_ds,
                                    addr4=D if four else None, seq=0x123, fragment=4, duration=0xabcd)
                self.assertEqual(struct.unpack_from("<HH", frame),
                                 (8 | (int(to_ds) << 8) | (int(from_ds) << 9), 0xabcd))
                self.assertEqual(frame[4:22], A + B + C)
                self.assertEqual(frame[22:24], b"\x34\x12")
                self.assertEqual(frame[24:], (D if four else b"") + b"body")

    def test_boundaries(self):
        self.assertEqual(len(frames.data(A, B, C, bytes(1476))), 1500)
        self.assertEqual(len(frames.action(A, B, C, 0, bytes(1475))), 1500)
        self.assertEqual(frames.ie(255, bytes(255))[:2], b"\xff\xff")
        self.assertEqual(frames.beacon(A, ssid="中" * 10)[37], 30)
        self.assertEqual(frames.beacon(A, seq=4095)[22:24], b"\xf0\xff")

    def test_validation(self):
        invalid = [
            lambda: frames.beacon(b"short"), lambda: frames.beacon(A, ssid=bytes(33)),
            lambda: frames.beacon(A, ssid="中" * 11), lambda: frames.beacon(A, channel=0),
            lambda: frames.beacon(A, channel=15), lambda: frames.beacon(A, rates=b""),
            lambda: frames.beacon(A, rates=bytes(9)), lambda: frames.beacon(A, seq=4096),
            lambda: frames.beacon(A, timestamp=1 << 64), lambda: frames.beacon(A, duration=-1),
            lambda: frames.beacon(A, interval=65536), lambda: frames.ie(256, b""),
            lambda: frames.ie(0, bytes(256)), lambda: frames.data(A, B, C, bytes(1477)),
            lambda: frames.action(A, B, C, 256), lambda: frames.action(A, B, C, 0, bytes(1476)),
            lambda: frames.data(A, B, C, to_ds=True, from_ds=True),
            lambda: frames.data(A, B, C, addr4=D), lambda: frames.data(A, B, C, fragment=16),
            lambda: frames.probe_request(A, ies=bytes(1500)),
        ]
        for call in invalid:
            with self.subTest(call=call), self.assertRaises(ValueError):
                call()
        bad_types = [lambda: frames.ie(True, b""), lambda: frames.ie(1, 3),
                     lambda: frames.beacon("02:00:00:00:00:01"), lambda: frames.beacon(A, seq=True),
                     lambda: frames.data(A, B, C, to_ds=1), lambda: frames.data(A, B, C, "text")]
        for call in bad_types:
            with self.subTest(call=call), self.assertRaises(TypeError):
                call()

    def test_detached_results_and_arbitrary_extra_ies(self):
        body = bytearray(b"Lab")
        frame = frames.action(memoryview(A), B, C, 0, body)
        body[:] = b"XYZ"
        self.assertEqual(frame[25:], b"Lab")
        other = frames.action(A, B, C, 0, b"Lab")
        frame[0] = 0
        self.assertEqual(other[0], 0xd0)
        # Preserve even malformed IE tails for parser experiments; no reinterpretation.
        self.assertTrue(frames.beacon(A, ies=b"\xdd\xffx").endswith(b"\xdd\xffx"))


if __name__ == "__main__":
    unittest.main()
