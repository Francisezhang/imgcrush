# ImgCrush 图片批量压缩工具

**macOS 图片批量压缩和格式转换工具**

## 简介

ImgCrush 是一个命令行图片压缩和格式转换工具，适合摄影师、设计师和开发者批量处理图片。

**核心功能：**
- 批量压缩，支持质量控制
- 自动调整质量以达到目标文件大小
- 按最大宽度缩放图片
- 格式转换：JPG、PNG、WebP、HEIC→JPG
- 保留 EXIF 数据
- 实时进度显示

## 安装

```bash
cd imgcrush
pip install -e .
```

## 快速上手

```bash
# 压缩目录中所有图片
imgcrush compress ~/Photos --quality 85

# 转换为 WebP
imgcrush convert ~/Downloads --to webp

# 生成报告
imgcrush report ~/Images

# 预览压缩效果（不执行）
imgcrush compress ~/Photos --dry-run
```

## 命令详解

### `imgcrush compress <目标>`

压缩图片文件或目录。

选项：
- `-q, --quality`: JPEG/WebP 质量 (1-100)，默认 85
- `--max-width`: 超过此宽度时缩放
- `--max-size`: 目标最大文件大小 KB（自动调整质量）
- `-o, --output`: 输出目录（默认覆盖原文件）
- `-p, --pattern`: 文件模式筛选（如 `*.jpg`）
- `-r, --recursive`: 包含子目录
- `--strip-exif`: 移除 EXIF 数据
- `-d, --dry-run`: 仅预览

### `imgcrush convert <目标> --to <格式>`

转换图片格式。

支持的转换：
- JPG → PNG, WebP
- PNG → JPG, WebP
- WebP → JPG, PNG
- HEIC → JPG

选项：
- `-q, --quality`: JPEG/WebP 质量
- `-o, --output`: 输出目录
- `-k, --keep-original`: 保留原文件
- `-p, --pattern`: 文件模式
- `-r, --recursive`: 包含子目录

### `imgcrush report <目录>`

生成统计报告：
- 文件数量和总大小
- 格式分布
- 85%质量下的预估节省空间

## 使用示例

```bash
# 压缩所有 JPG 到 70% 质量
imgcrush compress ~/Photos -p "*.jpg" -q 70

# 缩放图片到最大 1000px 宽度
imgcrush compress ~/Photos --max-width 1000

# 目标 100KB 最大大小（自动调整质量）
imgcrush compress ~/Photos --max-size 100

# 转换 HEIC 到 JPG
imgcrush convert ~/iPhone --to jpg

# 转换 PNG 到 WebP，保留原文件
imgcrush convert ~/Assets -p "*.png" --to webp --keep-original
```

## 系统要求

- Python 3.9+
- Pillow (PIL)
- pillow-heif (HEIC 支持)

## 许可证

MIT License

---

**由 [Francisezhang](https://github.com/Francisezhang) 开发**