# ImgCrush

**Cross-platform batch image compression and format conversion**

[English](docs/README.md) | [中文](docs/README_CN.md)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-macOS%20|%20Windows%20|%20Linux-lightgrey.svg)]()

## Quick Start

```bash
# Install
pip install imgcrush

# Compress images
imgcrush compress ~/Photos --quality 70

# Convert HEIC to JPG (iPhone photos)
imgcrush convert ~/iPhone --to jpg

# Batch resize
imgcrush compress ~/Screenshots --max-width 800
```

## Features

- JPG/PNG/WebP compression with quality control
- **HEIC → JPG batch conversion** (iPhone photos)
- Resize by max width/height
- Preserve EXIF metadata
- Typical savings: 60-70%
- Cross-platform: macOS, Windows, Linux

## Documentation

- [Full Documentation (English)](docs/README.md)
- [完整文档 (中文)](docs/README_CN.md)

## License

MIT License — Free to use, modify, and distribute.

---

**Made by [Francisezhang](https://github.com/Francisezhang)**