"""Portable deployment and the documented entry contract; no physical device."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from host_support import install_busy_stub, load_module

ROOT = Path(__file__).resolve().parents[1]


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_module(ROOT / "tools/deploy.py", "deploy_test")
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.card = self.root / "card"
        (self.source / "playground").mkdir(parents=True)
        (self.source / "playground_data/demo").mkdir(parents=True)
        (self.source / "playground/demo.py").write_text("print('demo')\n")
        (self.source / "playground_data/demo/config.json").write_text("{}\n")
        self.card.mkdir()
        self.tool.SOURCE = self.source

    def deploy(self, **options):
        with contextlib.redirect_stdout(io.StringIO()):
            return self.tool.deploy(self.card, **options)

    def test_dry_run_leaves_card_empty(self):
        self.assertEqual(self.deploy(dry_run=True), 2)
        self.assertEqual(list(self.card.iterdir()), [])

    def test_directory_placeholders_are_not_deployed(self):
        (self.source / 'playground/.gitkeep').touch()
        (self.source / 'playground_data/.gitkeep').touch()
        self.assertEqual(self.deploy(), 2)
        self.assertFalse(list(self.card.rglob('.gitkeep')))

    def test_copy_is_repeatable_and_preserves_credentials_and_unrelated_files(self):
        (self.card / ".secure").mkdir()
        credential = self.card / ".secure/key.img"
        credential.write_bytes(b"existing encrypted volume")
        (self.card / "keep.txt").write_text("keep")
        self.assertEqual(self.deploy(), 2)
        self.assertEqual(self.deploy(), 0)
        self.assertEqual(credential.read_bytes(), b"existing encrypted volume")
        self.assertEqual((self.card / "keep.txt").read_text(), "keep")
        self.assertFalse((self.card / "key").exists())

    def test_conflicting_file_preflight_makes_no_partial_update(self):
        self.deploy()
        (self.source / "playground/new.py").write_text("new")
        (self.card / "playground_data/demo/config.json").write_text("user changes")
        with self.assertRaises(FileExistsError):
            self.deploy()
        self.assertFalse((self.card / "playground/new.py").exists())
        self.assertEqual(self.deploy(overwrite=True), 2)
        self.assertEqual((self.card / "playground_data/demo/config.json").read_text(), "{}\n")

    def test_symlink_destination_rejected_without_writing_to_target(self):
        protected = self.root / "protected"
        protected.mkdir()
        (self.card / "playground").symlink_to(protected, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.deploy(overwrite=True)
        self.assertEqual(list(protected.iterdir()), [])

    def test_source_cannot_install_protected_or_unrelated_directories(self):
        (self.source / ".secure").mkdir()
        (self.source / ".secure/key.img").write_bytes(b"must not deploy")
        with self.assertRaises(ValueError):
            self.deploy(overwrite=True)
        self.assertEqual(list(self.card.iterdir()), [])


class ExampleTests(unittest.TestCase):
    def setUp(self):
        self.results = []
        self.depth = 0
        self.states = {"unlocked": True, "download": False, "sd": 0, "voltage": 3.8}
        self.hw = types.ModuleType("apphw")
        self.hw.hw_security_unlocked = lambda: self.states["unlocked"]
        self.hw.hw_usb_download_active = lambda: self.states["download"]
        self.hw.hw_usb_sd_state = lambda: self.states["sd"]
        self.hw.hw_battery_voltage = lambda: self.states["voltage"]
        self.hw.hw_charging = lambda: False
        self.hw.hw_busy_begin = self.begin
        self.hw.hw_busy_end = self.end
        self.hw.hw_result_set = self.publish
        busy = types.ModuleType("busy")
        install_busy_stub(busy, self.hw)
        modules = patch.dict(sys.modules, {"apphw": self.hw, "busy": busy})
        modules.start()
        self.addCleanup(modules.stop)
        self.app = load_module(ROOT / "examples/hello_results.py", "example_test")

    def begin(self):
        self.depth += 1
        return True

    def end(self):
        self.depth -= 1

    def publish(self, title, items, details):
        self.assertGreater(self.depth, 0)
        self.results.append((title, items, details))

    def test_import_is_idle_and_exact_exec_publishes_results(self):
        self.assertEqual(self.results, [])
        path = ROOT / "examples/hello_results.py"
        namespace = {"__name__": "__main__", "__file__": str(path)}
        exec(compile(path.read_bytes(), str(path), "exec"), namespace, namespace)
        self.assertEqual(self.results[0][1], ["Battery 3.80 V", "Charging No"])
        self.assertEqual(self.depth, 0)

    def test_lock_download_and_export_fail_before_work(self):
        for key, value in (("unlocked", False), ("download", True), ("sd", 1), ("sd", 2)):
            original = self.states[key]
            self.states[key] = value
            with self.assertRaises(RuntimeError):
                self.app.main()
            self.states[key] = original
        self.assertEqual(self.results, [])
        self.assertEqual(self.depth, 0)

    def test_unavailable_voltage_and_result_failure_release_busy(self):
        self.states["voltage"] = None
        self.app.main()
        self.assertEqual(self.results[0][1][0], "Battery Unavailable")
        with patch.object(self.hw, "hw_result_set", side_effect=OSError("display unavailable")):
            with self.assertRaises(OSError):
                self.app.main()
        self.assertEqual(self.depth, 0)


class FooterTests(unittest.TestCase):
    def setUp(self):
        with patch.dict(sys.modules, {"appui": types.ModuleType("appui")}):
            self.app = load_module(ROOT / "examples/interactive_demo.py", "interactive_example_test")
        self.calls = []
        self.canvas = types.SimpleNamespace(
            rect=lambda *args, **kwargs: self.calls.append(("rect", args, kwargs)),
            text=lambda *args, **kwargs: self.calls.append(("text", args, kwargs)))

    def test_action_only_footer_has_fixed_physical_columns(self):
        self.app.draw_footer(self.canvas, "Fill", "Reset", "Exit")
        self.assertEqual(self.calls, [
            ("rect", (0, 53, 128, 11), {"color": 0, "fill": True}),
            ("text", (2, 53, "Fill"), {"size": 10}),
            ("text", (51, 53, "Reset"), {"size": 10}),
            ("text", (106, 53, "Exit"), {"size": 10})])

    def test_empty_actions_do_not_shift_other_columns(self):
        self.app.draw_footer(self.canvas, right="Cancel")
        self.assertEqual(self.calls[-1], ("text", (96, 53, "Cancel"), {"size": 10}))
        self.assertTrue(all(not args[2] for kind, args, _ in self.calls[1:3]))

    def test_invalid_labels_are_rejected_before_drawing(self):
        for label in ("Too lengthy", "退出", "Line\n"):
            with self.assertRaises(ValueError):
                self.app.draw_footer(self.canvas, label)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
