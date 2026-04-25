"""Tests for compressor module."""

import pytest
from pathlib import Path
import tempfile
from PIL import Image

from imgcrush.core.compressor import (
    compress_image,
    estimate_compressed_size,
    find_quality_for_size,
    batch_compress,
    SUPPORTED_FORMATS,
)


@pytest.fixture
def sample_image():
    """Create a sample image for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (100, 100), color="red")
        img_path = Path(tmpdir) / "test.jpg"
        img.save(img_path, "JPEG", quality=90)
        yield img_path


def test_supported_formats():
    """Test supported formats list."""
    assert ".jpg" in SUPPORTED_FORMATS
    assert ".jpeg" in SUPPORTED_FORMATS
    assert ".png" in SUPPORTED_FORMATS
    assert ".webp" in SUPPORTED_FORMATS
    assert ".heic" in SUPPORTED_FORMATS


def test_compress_image_basic(sample_image):
    """Test basic image compression."""
    result = compress_image(sample_image, quality=50)

    assert result["success"]
    assert result["original_size"] > 0
    assert result["new_size"] > 0
    assert result["compression_rate"] > 0


def test_compress_image_dry_run(sample_image):
    """Test dry run doesn't modify file."""
    original_size = sample_image.stat().st_size
    result = compress_image(sample_image, quality=50, dry_run=True)

    assert result["dry_run"]
    assert result["estimated_size"] > 0
    # File should not change
    assert sample_image.stat().st_size == original_size


def test_compress_image_max_width():
    """Test resize with max_width."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create large image
        img = Image.new("RGB", (500, 500), color="blue")
        img_path = Path(tmpdir) / "large.jpg"
        img.save(img_path, "JPEG")

        result = compress_image(img_path, quality=85, max_width=100)

        if result["success"]:
            # Check output dimensions
            output_img = Image.open(img_path)
            assert output_img.width == 100
            assert output_img.height == 100


def test_compress_image_output_dir():
    """Test output to different directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="green")
        src_path = Path(tmpdir) / "src.jpg"
        img.save(src_path, "JPEG")

        output_dir = Path(tmpdir) / "output"
        output_dir.mkdir()

        result = compress_image(src_path, quality=85, output_dir=output_dir)

        assert result["success"]
        assert Path(result["output_path"]).parent == output_dir
        # Original should still exist
        assert src_path.exists()


def test_estimate_compressed_size():
    """Test compressed size estimation."""
    img = Image.new("RGB", (100, 100), color="red")

    size_85 = estimate_compressed_size(img, "JPEG", 85)
    size_50 = estimate_compressed_size(img, "JPEG", 50)

    # Lower quality should result in smaller size
    assert size_50 < size_85


def test_find_quality_for_size():
    """Test finding quality for target size."""
    img = Image.new("RGB", (200, 200), color="blue")

    target_kb = 10  # 10 KB target
    quality = find_quality_for_size(img, "JPEG", target_kb)

    # Quality should be between 1 and 100
    assert 1 <= quality <= 100

    # Verify the result
    estimated = estimate_compressed_size(img, "JPEG", quality)
    assert estimated <= target_kb * 1024


def test_batch_compress_empty():
    """Test batch_compress on empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = batch_compress(Path(tmpdir))

        assert result["empty"]
        assert result["total_files"] == 0


def test_batch_compress_multiple():
    """Test batch_compress on multiple images."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create multiple images
        for i in range(3):
            img = Image.new("RGB", (50, 50), color="red")
            img.save(Path(tmpdir) / f"img{i}.jpg", "JPEG")

        result = batch_compress(Path(tmpdir), quality=50)

        assert result["success"]
        assert result["total_files"] == 3
        assert result["success_count"] == 3
        assert result["total_saved_bytes"] > 0


def test_batch_compress_pattern():
    """Test batch_compress with glob pattern."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create JPG and PNG
        img = Image.new("RGB", (50, 50), color="red")
        img.save(Path(tmpdir) / "test.jpg", "JPEG")
        img.save(Path(tmpdir) / "test.png", "PNG")

        result = batch_compress(Path(tmpdir), pattern="*.jpg")

        assert result["total_files"] == 1


def test_batch_compress_dry_run():
    """Test batch_compress dry run."""
    with tempfile.TemporaryDirectory() as tmpdir:
        img = Image.new("RGB", (50, 50), color="red")
        img_path = Path(tmpdir) / "test.jpg"
        img.save(img_path, "JPEG")
        original_size = img_path.stat().st_size

        result = batch_compress(Path(tmpdir), dry_run=True)

        assert result["dry_run"]
        # File should not change
        assert img_path.stat().st_size == original_size