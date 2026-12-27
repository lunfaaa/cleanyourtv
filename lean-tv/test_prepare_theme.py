import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from prepare_theme import prepare, ROOT

class ThemeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.family = self.root / "photos"
        self.family.mkdir()
        Image.new("RGB", (100, 100), "red").save(self.family / "secret.jpg")
    def tearDown(self):
        self.tmp.cleanup()
    def test_art(self):
        out = prepare("art", self.root / "art")
        self.assertEqual(len(list((out / "wallpapers").glob("*.jpg"))), 3)
        cfg = json.loads((out / "config.json").read_text())
        self.assertEqual(len(cfg["dock_apps"]), 6)
        self.assertEqual(cfg["columns"], 7)
        self.assertNotIn("launch_actions", cfg)
    def test_family(self):
        out = prepare("family", self.root / "family", self.family)
        self.assertEqual([p.name for p in (out / "wallpapers").iterdir()], ["family-0001.jpg"])
        with Image.open(out / "wallpapers/family-0001.jpg") as img:
            self.assertEqual(img.size, (1920,1080))
            self.assertFalse(img.getexif())
    def test_mixed_and_input(self):
        out = prepare("mixed", self.root / "mixed", self.family, 15, "vendor.input/.HDMI/HW1")
        cfg = json.loads((out / "config.json").read_text())
        self.assertEqual(len(list((out / "wallpapers").glob("*.jpg"))), 4)
        self.assertEqual(len(cfg["dock_apps"]), 7)
        self.assertEqual(cfg["launch_actions"], ["com.tcl.tv=input:vendor.input/.HDMI/HW1"])
        self.assertEqual(cfg["wallpaper_rotation_minutes"], 15)
    def test_refuses_overwrite_and_private_repo(self):
        with self.assertRaises(ValueError):
            prepare("art", self.family)
        with self.assertRaises(ValueError):
            prepare("art", ROOT / "private-output")
        with self.assertRaises(ValueError):
            prepare("family", self.root / "no-input")
        with self.assertRaises(ValueError):
            prepare("art", self.root / "bad", hdmi_id="; echo nope")
        self.assertTrue((self.family / "secret.jpg").is_file())

if __name__ == "__main__":
    unittest.main()
