"""Převede nově nahrané fotky v media/galerie do webp (šířka max 600 px, bez EXIF metadat)
a přepíše na ně odkazy v data/gallery.json.

Spouští ho GitHub Action .github/workflows/optimize-gallery.yml.
Lokálně: pip install pillow pillow-heif && python scripts/optimize_gallery.py
"""

import json
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

ROOT = Path(__file__).resolve().parent.parent
GALLERY_DIR = ROOT / "media" / "galerie"
GALLERY_JSON = ROOT / "data" / "gallery.json"
PUBLIC_PREFIX = "/media/galerie/"
SOURCE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".heif"}
MAX_WIDTH = 600
QUALITY = 90


def unique_target(stem: str) -> Path:
    """Vrátí cestu k .webp souboru, která ještě neexistuje (případně s číselnou příponou)."""
    target = GALLERY_DIR / f"{stem}.webp"
    counter = 1
    while target.exists():
        target = GALLERY_DIR / f"{stem}-{counter}.webp"
        counter += 1
    return target


def convert(source: Path) -> Path:
    """Převede fotku do webp, zmenší ji, odstraní metadata a smaže originál."""
    target = unique_target(source.stem)
    with Image.open(source) as original:
        img: Image.Image = ImageOps.exif_transpose(original)
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        if img.width > MAX_WIDTH:
            height = round(img.height * MAX_WIDTH / img.width)
            img = img.resize((MAX_WIDTH, height), Image.Resampling.LANCZOS)
        # Bez předání exif= se metadata (včetně GPS) neuloží.
        img.save(target, "WEBP", quality=QUALITY, method=6)
    source.unlink()
    return target


def main() -> None:
    """Převede všechny nové fotky v galerii a aktualizuje odkazy v gallery.json."""
    renamed = {}
    for source in sorted(GALLERY_DIR.iterdir()):
        if source.is_file() and source.suffix.lower() in SOURCE_EXTENSIONS:
            target = convert(source)
            renamed[PUBLIC_PREFIX + source.name] = PUBLIC_PREFIX + target.name
            print(f"{source.name} -> {target.name}")

    if not renamed:
        print("Nic k převodu.")
        return

    data = json.loads(GALLERY_JSON.read_text(encoding="utf-8"))
    for entry in data:
        if isinstance(entry, dict) and entry.get("foto") in renamed:
            entry["foto"] = renamed[entry["foto"]]
    GALLERY_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
