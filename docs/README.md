# ImgCrush

**Batch image compression and format conversion for macOS.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

ImgCrush is a command-line tool for batch image compression and format conversion. Perfect for photographers, designers, and developers who need to optimize large image collections.

**Features:**
- Batch compression with quality control
- Auto-adjust quality for target file size
- Resize images by max width
- Format conversion: JPG, PNG, WebP, HEIC→JPG
- Preserve EXIF data
- Real-time progress display

## Installation

```bash
cd imgcrush
pip install -e .
```

## Quick Start

```bash
# Compress all images in directory
imgcrush compress ~/Photos --quality 85

# Convert to WebP
imgcrush convert ~/Downloads --to webp

# Generate report
imgcrush report ~/Images

# Preview compression (dry run)
imgcrush compress ~/Photos --dry-run
```

## Commands

### `imgcrush compress <target>`

Compress images in file or directory.

Options:
- `-q, --quality`: JPEG/WebP quality (1-100), default 85
- `--max-width`: Resize if width exceeds this value
- `--max-size`: Target max file size in KB (auto-adjust quality)
- `-o, --output`: Output directory (default: overwrite)
- `-p, --pattern`: Glob pattern filter (e.g. `*.jpg`)
- `-r, --recursive`: Include subdirectories
- `--strip-exif`: Remove EXIF data
- `-d, --dry-run`: Preview only

### `imgcrush convert <target> --to <format>`

Convert images to different format.

Supported conversions:
- JPG → PNG, WebP
- PNG → JPG, WebP
- WebP → JPG, PNG
- HEIC → JPG

Options:
- `-q, --quality`: JPEG/WebP quality
- `-o, --output`: Output directory
- `-k, --keep-original`: Keep original file
- `-p, --pattern`: Glob pattern
- `-r, --recursive`: Include subdirectories

### `imgcrush report <directory>`

Generate statistics report:
- File count and total size
- Format distribution
- Estimated savings at quality 85

## Examples

```bash
# Compress all JPGs to 70% quality
imgcrush compress ~/Photos -p "*.jpg" -q 70

# Resize images to max 1000px width
imgcrush compress ~/Photos --max-width 1000

# Target 100KB max size (auto-adjust quality)
imgcrush compress ~/Photos --max-size 100

# Convert HEIC to JPG
imgcrush convert ~/iPhone --to jpg

# Convert PNGs to WebP, keep originals
imgcrush convert ~/Assets -p "*.png" --to webp --keep-original
```

## Requirements

- Python 3.9+
- Pillow (PIL)
- pillow-heif (for HEIC support)

## License

MIT License

---

**Made by [Francisezhang](https://github.com/Francisezhang)**