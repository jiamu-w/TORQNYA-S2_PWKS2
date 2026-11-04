"""Standalone documentation links, source packaging and redistribution boundaries."""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
import zipfile

from host_support import load_module

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_module(ROOT / "tools/package.py", "package_test")

    def test_local_markdown_links_and_anchors_stay_in_standalone_project(self):
        documents = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
        for document in documents:
            text = re.sub(r"```.*?```", "", document.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", text):
                address = urlsplit(link)
                if address.scheme or address.netloc:
                    continue
                target = (document.parent / unquote(address.path)).resolve() if address.path else document
                with self.subTest(document=document.name, link=link):
                    self.assertTrue(target.is_relative_to(ROOT), "link escapes independent project")
                    self.assertTrue(target.exists(), "broken local link")
                    if address.fragment:
                        anchors = set()
                        for heading in re.findall(r"^#{1,6} (.+)$", target.read_text(encoding="utf-8"), re.M):
                            heading = re.sub(r"[^\w\- ]", "", heading.lower())
                            anchors.add(heading.replace(" ", "-"))
                        self.assertIn(unquote(address.fragment), anchors)

    def test_zip_is_reproducible_complete_and_has_valid_checksum(self):
        with tempfile.TemporaryDirectory() as temporary:
            first, second = (Path(temporary) / name for name in ("one.zip", "two.zip"))
            count, digest = self.tool.package(first)
            self.tool.package(second)
            self.assertEqual(self.tool.check(first), (count, digest))
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(digest, hashlib.sha256(first.read_bytes()).hexdigest())
            self.assertEqual(first.with_suffix(".zip.sha256").read_text(), digest + "  one.zip\n")
            with zipfile.ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                self.assertEqual(len(names), count)
                for name in names:
                    relative = Path(name).relative_to("playground")
                    self.assertNotIn("..", relative.parts)
                    self.assertEqual(archive.read(name), (ROOT / relative).read_bytes())
                for required in ("sdk.json", "docs/APPUI.md", "api/appui.pyi", "examples/interactive_demo.py",
                                 "lib/wifi_frames.py", "api/wifi_frames.pyi", "docs/WIFI_RAW_TX.md",
                                 "tools/verify.py", "tools/deploy.py", "tools/package.py"):
                    self.assertIn("playground/" + required, names)
                self.assertFalse(any('/appliance_power/' in name or '/appliance_ir/' in name
                                     or name.endswith('/fan_power.py') for name in names))
                for obsolete in ('sdcard/playground/wifi_scan.py', 'tests/test_wifi_scan.py',
                                 'docs/NEW_APP.md', 'docs/APPLIANCE_POWER.md', 'docs/WIFI_SCAN.md'):
                    self.assertNotIn('playground/' + obsolete, names)

    def test_excludes_local_artifacts_and_rejects_symlinks_and_recursive_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            root.mkdir()
            for name in self.tool.ROOT_FILES:
                (root / name).write_text("source")
            for name in self.tool.DIRECTORIES:
                (root / name).mkdir()
            for relative in ("docs/guide.md", "tools/a.pyc", "tools/old.zip",
                             "tests/__pycache__/cached.py", "tools/.venv/local.py"):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("source")
            (root / "dist").mkdir()
            (root / "dist/old.zip").write_bytes(b"old")
            output = root / "dist/new.zip"
            self.tool.package(output, root=root)
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(set(archive.namelist()),
                                 {"playground/README.md", "playground/.gitignore", "playground/sdk.json",
                                  "playground/docs/guide.md"})
            with self.assertRaises(ValueError):
                self.tool.package(root / "docs/nested.zip", root=root)
            link = root / "docs/outside.md"
            link.symlink_to(root / "README.md")
            with self.assertRaises(ValueError):
                self.tool.package(output, root=root)

    def test_release_metadata_matches_readme_and_default_name(self):
        metadata = json.loads((ROOT / "sdk.json").read_text())
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("SDK v" + metadata["sdk_version"], readme)
        self.assertIn("v" + metadata["firmware_baseline"], readme)
        self.assertEqual(self.tool.DEFAULT_NAME, "pwks2-playground-v%s.zip" % metadata["sdk_version"])

    def test_release_check_rejects_changed_source_and_checksum(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            root.mkdir()
            for name in self.tool.ROOT_FILES:
                (root / name).write_text("source")
            for name in self.tool.DIRECTORIES:
                (root / name).mkdir()
            output = Path(temporary) / "release.zip"
            self.tool.package(output, root=root)
            self.tool.check(output, root=root)
            (root / "README.md").write_text("changed")
            with self.assertRaisesRegex(ValueError, "differs from current source"):
                self.tool.check(output, root=root)
            self.tool.package(output, root=root)
            output.with_suffix(".zip.sha256").write_text("0" * 64 + "  release.zip\n")
            with self.assertRaisesRegex(ValueError, "checksum differs"):
                self.tool.check(output, root=root)


if __name__ == "__main__":
    unittest.main()
