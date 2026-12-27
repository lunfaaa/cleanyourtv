"""Create a CleanYourTV theme locally; never contact a TV or a cloud service."""
import argparse
import json
from pathlib import Path
import re
import shutil

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "themes/glass-gallery/wallpapers"
SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
MODES = ("art", "family", "mixed")


def outside_repo(path):
    path = Path(path).expanduser().resolve()
    if path == ROOT or ROOT in path.parents:
        raise ValueError("Private images and generated themes must stay outside the checkout.")
    return path


def prepare(mode, output, family=None, interval=30, hdmi_id=None):
    output = outside_repo(output)
    if mode not in MODES or not 1 <= interval <= 1440:
        raise ValueError("Invalid mode or rotation interval.")
    if output.exists():
        raise ValueError("Output already exists; choose a new directory.")
    photos = []
    if mode in ("family", "mixed"):
        if family is None:
            raise ValueError("Provide --family with a local private image folder.")
        folder = outside_repo(family)
        if not folder.is_dir():
            raise ValueError("Family image folder does not exist.")
        if folder == output or folder in output.parents:
            raise ValueError("Output must not be within the family folder.")
        photos = sorted(p for p in folder.iterdir()
                        if p.is_file() and not p.is_symlink() and p.suffix.lower() in SUFFIXES)
        if not photos:
            raise ValueError("No supported family images found (JPG, PNG or WEBP).")
    cfg = json.loads((ROOT / "lean-tv/theme.json").read_text())
    cfg["wallpaper_rotation_minutes"] = interval
    if hdmi_id:
        if not re.fullmatch(r"[A-Za-z0-9_./:-]+", hdmi_id):
            raise ValueError("Use the exact TV input ID returned by dumpsys tv_input.")
        cfg["dock_apps"].append("com.tcl.tv")
        cfg["launch_actions"] = ["com.tcl.tv=input:" + hdmi_id]
        cfg["app_labels"].append("com.tcl.tv=PS5 · HDMI 1")
        cfg["app_banners"] = ["com.tcl.tv=banner_tv"]
    # Build outside git; never overwrite user files. Staged photos are copies with no original EXIF metadata.
    output.mkdir(parents=True, mode=0o700)
    try:
        wallpapers = output / "wallpapers"
        wallpapers.mkdir(mode=0o700)
        if mode in ("art", "mixed"):
            for src in sorted(ART.glob("*.jpg")):
                shutil.copyfile(src, wallpapers / ("art-" + src.name))
        for i, src in enumerate(photos, 1):
            with Image.open(src) as img:
                im = ImageOps.exif_transpose(img).convert("RGB")
                im = ImageOps.fit(im, (1920, 1080), method=Image.Resampling.LANCZOS)
                im.save(wallpapers / f"family-{i:04d}.jpg", quality=90, optimize=True)
        (output / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    except Exception:
        shutil.rmtree(output)
        raise
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=MODES, required=True)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--family", type=Path)
    p.add_argument("--interval", type=int, default=30)
    p.add_argument("--hdmi-id", help="Only after confirming physical HDMI 1 input on the TCL.")
    a = p.parse_args()
    try:
        print(prepare(a.mode, a.output, a.family, a.interval, a.hdmi_id))
    except (ValueError, OSError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
