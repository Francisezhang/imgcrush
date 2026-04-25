"""HEIC format support helper."""

from pathlib import Path
from typing import Dict
from PIL import Image

try:
    from pillow_heif import register_heif_opener, HeifImagePlugin
    register_heif_opener()
    HEIC_AVAILABLE = True
except ImportError:
    HEIC_AVAILABLE = False


def check_heic_support() -> bool:
    """Check if HEIC support is available."""
    return HEIC_AVAILABLE


def get_heic_info(filepath: Path) -> Dict:
    """Get HEIC image information."""
    if not HEIC_AVAILABLE:
        return {"error": "HEIC support not available. Install pillow-heif."}

    try:
        img = Image.open(filepath)
        return {
            "format": "HEIC",
            "width": img.width,
            "height": img.height,
            "mode": img.mode,
            "size": filepath.stat().st_size,
        }
    except Exception as e:
        return {"error": str(e)}


def heic_to_jpg(
    filepath: Path,
    quality: int = 85,
    output_dir: Path = None,
) -> Dict:
    """Convert HEIC to JPEG."""
    if not HEIC_AVAILABLE:
        return {"success": False, "error": "HEIC support not available"}

    try:
        img = Image.open(filepath)

        # Convert to RGB
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")

        # Output path
        if output_dir:
            output_path = output_dir / (filepath.stem + ".jpg")
        else:
            output_path = filepath.parent / (filepath.stem + ".jpg")

        img.save(output_path, "JPEG", quality=quality)

        return {
            "success": True,
            "output_path": str(output_path),
            "original_size": filepath.stat().st_size,
            "new_size": output_path.stat().st_size,
        }

    except Exception as e:
        return {"success": False, "error": str(e)}