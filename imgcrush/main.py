"""ImgCrush CLI entry point."""

import typer
from pathlib import Path
from typing import Optional
from rich.console import Console

from .core.compressor import batch_compress, SUPPORTED_FORMATS
from .core.converter import batch_convert, CONVERSION_MATRIX
from .utils.report import generate_directory_report, show_report, show_compression_result, show_conversion_result

app = typer.Typer(
    name="imgcrush",
    help="Batch image compression and format conversion for macOS / 图片批量压缩和格式转换工具",
    add_completion=False,
)
console = Console()


@app.command("compress")
def compress_cmd(
    target: Path = typer.Argument(..., help="File or directory to compress / 文件或目录"),
    quality: int = typer.Option(85, "--quality", "-q", help="JPEG/WebP quality (1-100) / 压缩质量"),
    max_width: Optional[int] = typer.Option(None, "--max-width", help="Maximum width, resize if larger / 最大宽度"),
    max_size: Optional[int] = typer.Option(None, "--max-size", help="Target max size in KB / 目标大小KB"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory / 输出目录"),
    pattern: str = typer.Option("*", "--pattern", "-p", help="Glob pattern filter / 文件模式"),
    recursive: bool = typer.Option(False, "--recursive", "-r", help="Include subdirectories / 包含子目录"),
    strip_exif: bool = typer.Option(False, "--strip-exif", help="Remove EXIF data / 移除EXIF"),
    dry_run: bool = typer.Option(False, "--dry-run", "-d", help="Preview only / 仅预览"),
):
    """
    Compress images in batch / 批量压缩图片.

    Supports: JPG, JPEG, PNG, WebP, HEIC
    """
    if target.is_file():
        # Single file compression
        from .core.compressor import compress_image
        result = compress_image(
            target,
            quality=quality,
            max_width=max_width,
            max_size_kb=max_size,
            output_dir=output,
            strip_exif=strip_exif,
            dry_run=dry_run,
        )
        if result["success"]:
            if dry_run:
                console.print(f"[yellow]Dry run: {target.name}[/yellow]")
                console.print(f"  Original: {result['original_size'] / 1024:.1f} KB")
                console.print(f"  Estimated: {result['estimated_size'] / 1024:.1f} KB")
                console.print(f"  Savings: {result['compression_rate']:.1f}%")
            else:
                console.print(f"[green]Compressed: {target.name}[/green]")
                console.print(f"  Original: {result['original_size'] / 1024:.1f} KB")
                console.print(f"  New: {result['new_size'] / 1024:.1f} KB")
                console.print(f"  Saved: {result['compression_rate']:.1f}%")
        else:
            console.print(f"[red]Error: {result.get('error')}[/red]")
    else:
        # Directory batch compression
        result = batch_compress(
            target,
            pattern=pattern,
            recursive=recursive,
            quality=quality,
            max_width=max_width,
            max_size_kb=max_size,
            output_dir=output,
            strip_exif=strip_exif,
            dry_run=dry_run,
        )
        show_compression_result(result)


@app.command("convert")
def convert_cmd(
    target: Path = typer.Argument(..., help="File or directory to convert / 文件或目录"),
    to_format: str = typer.Option(..., "--to", "-t", help="Target format: jpg, png, webp / 目标格式"),
    quality: int = typer.Option(85, "--quality", "-q", help="JPEG/WebP quality / 质量"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory / 输出目录"),
    keep_original: bool = typer.Option(False, "--keep-original", "-k", help="Keep original file / 保留原文件"),
    pattern: str = typer.Option("*", "--pattern", "-p", help="Glob pattern filter / 文件模式"),
    recursive: bool = typer.Option(False, "--recursive", "-r", help="Include subdirectories / 包含子目录"),
):
    """
    Convert images to different format / 转换图片格式.

    Supported conversions:
    - JPG → PNG, WebP
    - PNG → JPG, WebP
    - WebP → JPG, PNG
    - HEIC → JPG
    """
    to_format = to_format.lower().lstrip(".")

    if target.is_file():
        # Single file conversion
        from .core.converter import convert_image
        result = convert_image(
            target,
            target_format=to_format,
            quality=quality,
            output_dir=output,
            keep_original=keep_original,
        )
        if result["success"]:
            console.print(f"[green]Converted: {target.name} → {Path(result['output_path']).name}[/green]")
        else:
            console.print(f"[red]Error: {result.get('error')}[/red]")
    else:
        # Directory batch conversion
        result = batch_convert(
            target,
            target_format=to_format,
            pattern=pattern,
            recursive=recursive,
            quality=quality,
            output_dir=output,
            keep_original=keep_original,
        )
        show_conversion_result(result)


@app.command("report")
def report_cmd(
    directory: Path = typer.Argument(..., help="Directory to scan / 要扫描的目录"),
):
    """
    Generate image statistics report / 生成图片统计报告.

    Shows file count, total size, format distribution, and estimated savings.
    """
    report = generate_directory_report(directory)
    show_report(report)


if __name__ == "__main__":
    app()