"""Image compression with quality control."""

from pathlib import Path
from typing import Optional, Dict, Tuple
from PIL import Image
from rich.console import Console

console = Console()

# Supported formats
SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}

# HEIC support via pillow-heif
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIC_SUPPORTED = True
except ImportError:
    HEIC_SUPPORTED = False
    console.print("[yellow]Warning: HEIC support not available. Install pillow-heif.[/yellow]")


def get_image_info(filepath: Path) -> Dict:
    """Get image information."""
    try:
        img = Image.open(filepath)
        return {
            "path": str(filepath),
            "name": filepath.name,
            "format": img.format,
            "width": img.width,
            "height": img.height,
            "size": filepath.stat().st_size,
            "mode": img.mode,
        }
    except Exception as e:
        return {"path": str(filepath), "error": str(e)}


def compress_image(
    filepath: Path,
    quality: int = 85,
    max_width: Optional[int] = None,
    max_size_kb: Optional[int] = None,
    output_dir: Optional[Path] = None,
    strip_exif: bool = False,
    dry_run: bool = False,
) -> Dict:
    """
    Compress an image file.

    Args:
        filepath: Path to image file
        quality: JPEG/WebP quality (1-100)
        max_width: Maximum width (resize if larger)
        max_size_kb: Target maximum file size in KB
        output_dir: Output directory (default: overwrite original)
        strip_exif: Remove EXIF data
        dry_run: Only preview, don't save

    Returns:
        Dict with success, original_size, new_size, compression_rate
    """
    original_size = filepath.stat().st_size

    try:
        img = Image.open(filepath)

        # Handle HEIC format
        if filepath.suffix.lower() == ".heic":
            # Convert to RGB for JPEG output
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")

        # Resize if needed
        if max_width and img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

        # Determine output format and path
        output_format = img.format or "JPEG"
        if filepath.suffix.lower() == ".png":
            # PNG doesn't use quality parameter
            output_format = "PNG"
        elif filepath.suffix.lower() in {".jpg", ".jpeg", ".webp", ".heic"}:
            output_format = "JPEG" if filepath.suffix.lower() in {".jpg", ".jpeg", ".heic"} else "WEBP"

        # Output path
        if output_dir:
            output_path = output_dir / filepath.name
            if filepath.suffix.lower() == ".heic":
                output_path = output_dir / (filepath.stem + ".jpg")
        else:
            output_path = filepath
            if filepath.suffix.lower() == ".heic":
                output_path = filepath.parent / (filepath.stem + ".jpg")

        if dry_run:
            # Estimate compressed size
            if max_size_kb:
                quality = find_quality_for_size(img, output_format, max_size_kb)
            estimated_size = estimate_compressed_size(img, output_format, quality)
            return {
                "success": True,
                "dry_run": True,
                "original_size": original_size,
                "estimated_size": estimated_size,
                "compression_rate": (1 - estimated_size / original_size) * 100,
                "output_path": str(output_path),
            }

        # Auto-adjust quality for target size
        if max_size_kb:
            quality = find_quality_for_size(img, output_format, max_size_kb)

        # Save options
        save_kwargs = {}
        if output_format in {"JPEG", "WEBP"}:
            save_kwargs["quality"] = quality
        if strip_exif:
            # Remove EXIF by not including it
            save_kwargs["exif"] = b""
        else:
            # Preserve EXIF if available
            if hasattr(img, "info") and "exif" in img.info:
                save_kwargs["exif"] = img.info["exif"]

        # Handle mode for JPEG (no alpha)
        if output_format == "JPEG" and img.mode in {"RGBA", "LA", "P"}:
            # Convert to RGB with white background
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background

        img.save(output_path, format=output_format, **save_kwargs)

        new_size = output_path.stat().st_size

        return {
            "success": True,
            "original_size": original_size,
            "new_size": new_size,
            "compression_rate": (1 - new_size / original_size) * 100,
            "output_path": str(output_path),
            "quality_used": quality,
        }

    except Exception as e:
        return {"success": False, "error": str(e), "path": str(filepath)}


def estimate_compressed_size(img: Image.Image, format: str, quality: int) -> int:
    """Estimate compressed file size."""
    import io
    buffer = io.BytesIO()
    save_kwargs = {"quality": quality} if format in {"JPEG", "WEBP"} else {}
    img.save(buffer, format=format, **save_kwargs)
    return buffer.tell()


def find_quality_for_size(img: Image.Image, format: str, target_size_kb: int) -> int:
    """
    Find quality setting that achieves target file size.

    Uses binary search to find optimal quality.
    """
    target_bytes = target_size_kb * 1024

    # Quick estimate at quality 85
    estimated_85 = estimate_compressed_size(img, format, 85)

    if estimated_85 <= target_bytes:
        return 85

    # Binary search for quality
    low, high = 1, 85
    best_quality = 1

    while low <= high:
        mid = (low + high) // 2
        estimated = estimate_compressed_size(img, format, mid)

        if estimated <= target_bytes:
            best_quality = mid
            low = mid + 1
        else:
            high = mid - 1

    return best_quality


def batch_compress(
    directory: Path,
    pattern: str = "*",
    recursive: bool = False,
    quality: int = 85,
    max_width: Optional[int] = None,
    max_size_kb: Optional[int] = None,
    output_dir: Optional[Path] = None,
    strip_exif: bool = False,
    dry_run: bool = False,
) -> Dict:
    """
    Batch compress images in directory.

    Returns:
        Dict with total_files, success_count, total_saved, errors
    """
    from rich.progress import Progress, BarColumn, TextColumn

    # Collect files
    files = []
    glob_pattern = "**/*" if recursive else "*"
    for f in directory.glob(glob_pattern):
        if not f.is_file():
            continue
        if f.suffix.lower() not in SUPPORTED_FORMATS:
            continue
        if pattern and not f.match(pattern):
            continue
        files.append(f)

    if not files:
        return {"success": True, "total_files": 0, "success_count": 0, "empty": True}

    results = []
    errors = []
    total_saved = 0

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3}%"),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Compressing... 压缩中...", total=len(files))

        for f in files:
            result = compress_image(
                f,
                quality=quality,
                max_width=max_width,
                max_size_kb=max_size_kb,
                output_dir=output_dir,
                strip_exif=strip_exif,
                dry_run=dry_run,
            )

            if result["success"]:
                results.append(result)
                if not dry_run:
                    total_saved += result["original_size"] - result["new_size"]
            else:
                errors.append(result)

            progress.advance(task)

    return {
        "success": True,
        "total_files": len(files),
        "success_count": len(results),
        "total_saved_bytes": total_saved,
        "total_saved_mb": total_saved / (1024 * 1024),
        "errors": errors,
        "dry_run": dry_run,
    }