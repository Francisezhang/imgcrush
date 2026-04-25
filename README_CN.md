# ImgCrush

**跨平台批量图片压缩和格式转换工具**

[English](docs/README.md) | [中文](docs/README_CN.md)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-macOS%20|%20Windows%20|%20Linux-lightgrey.svg)]()

## 快速开始

```bash
# 安装
pip install imgcrush

# 压缩图片
imgcrush compress ~/Photos --quality 70

# HEIC转JPG（iPhone照片）
imgcrush convert ~/iPhone --to jpg

# 批量调整尺寸
imgcrush compress ~/Screenshots --max-width 800
```

## 功能特点

- JPG/PNG/WebP压缩，可调节质量
- **HEIC → JPG批量转换**（iPhone照片）
- 按最大宽度/高度调整尺寸
- 保留EXIF元数据
- 平均节省：60-70%
- 跨平台：macOS、Windows、Linux

## 文档

- [完整文档 (English)](docs/README.md)
- [完整文档 (中文)](docs/README_CN.md)

## 许可证

MIT 许可证 — 免费使用、修改和分发。

---

**由 [Francisezhang](https://github.com/Francisezhang) 开发**