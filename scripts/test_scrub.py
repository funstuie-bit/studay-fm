"""Synthetic fixtures only. Never add actual blocked values to these tests."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import scrub


class ScrubTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.tree = self.base / "tree"
        self.tree.mkdir()
        self.config = self.base / "terms"
        self.config.write_text("Example+Node\nxyz\n", encoding="utf-8")
        for change in (patch.object(scrub, "ROOT", self.tree),
                       patch.dict(os.environ, {"STUDAYFM_SCRUB_FILE": str(self.config)}),
                       patch.object(scrub.sys, "argv", ["scrub", "--require-private"])):
            change.start()
            self.addCleanup(change.stop)

    def test_generic(self):
        for sample in ("192." + "168.2.1", "10." + "1.2.3", "172." + "31.2.1",
                       "/Us" + "ers/Test", "/ho" + "me/qa/", "private " + "Gitea",
                       "BEGIN RSA " + "PRIVATE KEY", "BEGIN OPENSSH " + "PRIVATE KEY",
                       "sk-" + "a" * 24, chr(8211), chr(8212)):
            self.assertTrue(scrub.check(sample.encode(), []))

    def test_literals(self):
        terms = scrub.private_terms()
        self.assertTrue(scrub.check(b"example+node", terms))
        self.assertTrue(scrub.check(b"Xyz's", terms))
        self.assertIsNone(scrub.check(b"exampleNode xyzfm studayfm.com", terms))

    def test_redaction_and_self_scan(self):
        (self.tree / "scrub.sh").write_text("Example+Node")
        (self.tree / "XYZ.txt").touch()
        with patch("builtins.print") as output:
            self.assertEqual(scrub.main(), 1)
            self.assertNotIn("Example+Node", str(output.call_args_list))
            self.assertNotIn("XYZ", str(output.call_args_list))
            self.assertIn("scrub.sh", str(output.call_args_list))

    def test_binary_tag_and_symlink(self):
        self.assertTrue(scrub.check(b"\0author=Example+Node", scrub.private_terms()))
        (self.tree / "link").symlink_to("Example+Node")
        with patch("builtins.print"):
            self.assertEqual(scrub.main(), 1)

    def test_reject_unsafe_config(self):
        local = self.tree / "config"
        local.write_text("Example+Node")
        self.config.unlink()
        with self.assertRaises(OSError):
            scrub.main()
        self.config.touch()
        with self.assertRaises(ValueError):
            scrub.main()
        self.config.unlink()
        self.config.symlink_to(local)
        with self.assertRaises(ValueError):
            scrub.main()
        del os.environ["STUDAYFM_SCRUB_FILE"]
        with self.assertRaises(ValueError):
            scrub.main()


if __name__ == "__main__":
    unittest.main()
