"""Tests for converter module."""

import pytest
from pathlib import Path
import tempfile
from PIL import Image

from imgcrush.core.converter import (
    convert_image,
    batch_convert,
    CONVERSION_MATRIX,
)


@pytest.fixture
def sample_jpg():
    """Create sample JPG image."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (100, 100), color="red")
        img_path = Path(tmpdir) / "test.jpg"
        img.save(img_path, "JPEG")
        yield img_path


@pytest.fixture
def sample_png():
    """Create sample PNG image."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (100, 100), color="green")
        img_path = Path(tmpdir) / "test.png"
        img.save(img_path, "PNG")
        yield img_path


def test_conversion_matrix():
    """Test conversion matrix has expected conversions."""
    assert ".jpg" in CONVERSION_MATRIX
    assert ".png" in CONVERSION_MATRIX
    assert ".webp" in CONVERSION_MATRIX
    assert ".heic" in CONVERSION_MATRIX

    # JPG can convert to PNG and WebP
    assert ".png" in CONVERSION_MATRIX[".jpg"]
    assert ".webp" in CONVERSION_MATRIX[".jpg"]


def test_convert_jpg_to_png(sample_jpg):
    """Test converting JPG to PNG."""
    result = convert_image(sample_jpg, target_format="png")

    assert result["success"]
    assert Path(result["output_path"]).suffix == ".png"


def test_convert_jpg_to_webp(sample_jpg):
    """Test converting JPG to WebP."""
    result = convert_image(sample_jpg, target_format="webp", quality=85)

    assert result["success"]
    assert Path(result["output_path"]).suffix == ".webp"


def test_convert_png_to_jpg(sample_png):
    """Test converting PNG to JPG."""
    result = convert_image(sample_png, target_format="jpg", quality=85)

    assert result["success"]
    assert Path(result["output_path"]).suffix == ".jpg"


def test_convert_with_output_dir():
    """Test conversion with output directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="blue")
        src = Path(tmpdir) / "src.jpg"
        img.save(src, "JPEG")

        output_dir = Path(tmpdir) / "out"
        output_dir.mkdir()

        result = convert_image(src, target_format="png", output_dir=output_dir)

        assert result["success"]
        assert Path(result["output_path"]).parent == output_dir


def test_convert_keep_original():
    """Test keeping original file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="yellow")
        src = Path(tmpdir) / "original.jpg"
        img.save(src, "JPEG")

        result = convert_image(src, target_format="png", keep_original=True)

        assert result["success"]
        assert src.exists()  # Original still exists
        assert not result["original_deleted"]


def test_convert_delete_original():
    """Test deleting original file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="cyan")
        src = Path(tmpdir) / "original.jpg"
        img.save(src, "JPEG")

        result = convert_image(src, target_format="png", keep_original=False)

        assert result["success"]
        assert not src.exists()  # Original deleted
        assert result["original_deleted"]


def test_convert_invalid_format():
    """Test conversion to invalid format."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="red")
        src = Path(tmpdir) / "test.jpg"
        img.save(src, "JPEG")

        result = convert_image(src, target_format="tiff")

        assert not result["success"]
        assert "error" in result


def test_batch_convert_empty():
    """Test batch_convert on empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = batch_convert(Path(tmpdir), target_format="png")

        assert result["empty"]
        assert result["total_files"] == 0


def test_batch_convert_multiple():
    """Test batch_convert on multiple images."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create JPG images
        for i in range(3):
            img = Image.new("RGB", (50, 50), color="red")
            img.save(Path(tmpdir) / f"img{i}.jpg", "JPEG")

        result = batch_convert(Path(tmpdir), target_format="png")

        assert result["success"]
        assert result["total_files"] == 3
        assert result["success_count"] == 3


def test_batch_convert_pattern():
    """Test batch_convert with pattern filter."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="red")
        img.save(Path(tmpdir) / "test.jpg", "JPEG")
        img.save(Path(tmpdir) / "other.png", "PNG")

        result = batch_convert(Path(tmpdir), target_format="png", pattern="*.jpg")

        assert result["total_files"] == 1


def test_batch_convert_skips_target_format():
    """Test batch_convert skips files already in target format."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="red")
        img.save(Path(tmpdir) / "test.png", "PNG")

        result = batch_convert(Path(tmpdir), target_format="png")

        # No files to convert (already PNG)
        assert result["empty"] or result["total_files"] == 0


def test_rgba_to_jpg():
    """Test RGBA image converts to JPG correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create RGBA image with transparency
        img = Image.new("RGBA", (50, 50), color=(255, 0, 0, 128))
        src = Path(tmpdir) / "rgba.png"
        img.save(src, "PNG")

        result = convert_image(src, target_format="jpg", quality=85)

        assert result["success"]
        # JPG should be RGB
        output_img = Image.open(Path(result["output_path"]))
        assert output_img.mode == "RGB"