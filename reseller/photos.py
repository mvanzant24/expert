"""Photo editing: straighten, optional background removal, white square canvas, enhance."""
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}

try:  # Optional: AI background removal (pip install rembg). Downloads a model on first use.
    from rembg import remove as _rembg_remove
except Exception:  # noqa: BLE001
    _rembg_remove = None


def find_photos(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in PHOTO_EXTS and not p.name.startswith("."))


def edit_photo(src: Path, dest: Path, size: int = 1600, remove_background: bool = True) -> Path:
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGBA")
    if remove_background and _rembg_remove is not None:
        img = _rembg_remove(img)
    # Composite onto white and pad to a square (marketplaces show square thumbnails).
    side = max(img.size)
    canvas = Image.new("RGBA", (side, side), (255, 255, 255, 255))
    canvas.paste(img, ((side - img.width) // 2, (side - img.height) // 2), img)
    out = canvas.convert("RGB").resize((size, size), Image.LANCZOS)
    out = ImageOps.autocontrast(out, cutoff=1)
    out = ImageEnhance.Sharpness(out).enhance(1.15)
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(dest, "JPEG", quality=90)
    return dest


def edit_all(photos: list[Path], out_dir: Path, size: int, remove_background: bool) -> list[Path]:
    return [
        edit_photo(p, out_dir / f"{i:02d}.jpg", size, remove_background)
        for i, p in enumerate(photos, start=1)
    ]


def background_removal_available() -> bool:
    return _rembg_remove is not None
