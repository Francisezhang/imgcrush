"""Image format conversion."""

from pathlib import Path
from typing import Optional, Dict, List
from PIL import Image
from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn

console = Console()

# Conversion matrix: source -> target formats
CONVERSION_MATRIX = {
    ".jpg": {".png", ".webp"},
    ".jpeg": {".png", ".webp"},
    ".png": {".jpg", ".jpeg", ".webp"},
    ".webp": {".jpg", ".jpeg", ".png"},
    ".heic": {".jpg", ".jpeg"},  # HEIC mainly converts to JPEG
}


def convert_image(
    filepath: Path,
    target_format: str,
    quality: int = 85,
    output_dir: Optional[Path] = None,
    keep_original: bool = False,
) -> Dict:
    """
    Convert image to target format.

    Args:
        filepath: Source image path
        target_format: Target format (jpg, png, webp)
        quality: Quality for JPEG/WebP (1-100)
        output_dir: Output directory (default: same as source)
        keep_original: Keep original file

    Returns:
        Dict with success, output_path, original_size, new_size
    """
    target_format = target_format.lower().lstrip(".")
    target_ext = f".{target_format}"

    # Validate conversion
    source_ext = filepath.suffix.lower()
    if source_ext not in CONVERSION_MATRIX:
        return {"success": False, "error": f"Unsupported source format: {source_ext}"}

    if target_ext not in CONVERSION_MATRIX.get(source_ext, set()):
        return {"success": False, "error": f"Cannot convert {source_ext} to {target_ext}"}

    try:
        img = Image.open(filepath)
        original_size = filepath.stat().st_size

        # Handle HEIC
        if source_ext == ".heic" and img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")

        # Determine output path
        if output_dir:
            output_path = output_dir / (filepath.stem + target_ext)
        else:
            output_path = filepath.parent / (filepath.stem + target_ext)

        # Handle alpha for JPEG
        if target_format in {"jpg", "jpeg"} and img.mode in {"RGBA", "LA", "P"}:
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background

        # Save
        save_kwargs = {}
        if target_format in {"jpg", "jpeg", "webp"}:
            save_kwargs["quality"] = quality

        # Preserve EXIF if converting to JPEG/WebP
        if hasattr(img, "info") and "exif" in img.info:
            save_kwargs["exif"] = img.info["exif"]

        # PIL uses 'JPEG' not 'JPG'
        pil_format = "JPEG" if target_format in {"jpg", "jpeg"} else target_format.upper()
        img.save(output_path, format=pil_format, **save_kwargs)

        new_size = output_path.stat().st_size

        # Remove original if not keeping
        if not keep_original and output_path != filepath:
            filepath.unlink()

        return {
            "success": True,
            "output_path": str(output_path),
            "original_size": original_size,
            "new_size": new_size,
            "original_deleted": not keep_original,
        }

    except Exception as e:
        return {"success": False, "error": str(e), "path": str(filepath)}


def batch_convert(
    directory: Path,
    target_format: str,
    pattern: str = "*",
    recursive: bool = False,
    quality: int = 85,
    output_dir: Optional[Path] = None,
    keep_original: bool = False,
) -> Dict:
    """
    Batch convert images in directory.

    Returns:
        Dict with total_files, success_count, errors
    """
    # Collect files
    files = []
    glob_pattern = "**/*" if recursive else "*"
    for f in directory.glob(glob_pattern):
        if not f.is_file():
            continue
        if f.suffix.lower() not in CONVERSION_MATRIX:
            continue
        if pattern and not f.match(pattern):
            continue
        # Skip if already target format
        target_ext = f".{target_format.lower().lstrip('.')}"
        if f.suffix.lower() == target_ext:
            continue
        files.append(f)

    if not files:
        return {"success": True, "total_files": 0, "success_count": 0, "empty": True}

    results = []
    errors = []

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3}%"),
        console=console,
    ) as progress:
        task = progress.add_task(f"[cyan]Converting to {target_format}... 转换中...", total=len(files))

        for f in files:
            result = convert_image(
                f,
                target_format=target_format,
                quality=quality,
                output_dir=output_dir,
                keep_original=keep_original,
            )

            if result["success"]:
                results.append(result)
            else:
                errors.append(result)

            progress.advance(task)

    return {
        "success": True,
        "total_files": len(files),
        "success_count": len(results),
        "errors": errors,
    }