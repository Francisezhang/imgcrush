"""Generate compression reports."""

from pathlib import Path
from typing import Dict, List
from collections import defaultdict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def generate_directory_report(directory: Path) -> Dict:
    """
    Scan directory and generate image statistics report.

    Returns:
        Dict with file_count, total_size, format_distribution, estimated_savings
    """
    from .compressor import SUPPORTED_FORMATS, estimate_compressed_size
    from PIL import Image

    files_by_format = defaultdict(list)
    total_size = 0
    total_estimated = 0
    errors = []

    for f in directory.glob("*"):
        if not f.is_file():
            continue
        if f.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        try:
            img = Image.open(f)
            size = f.stat().st_size
            total_size += size

            format_name = img.format or f.suffix.upper()
            files_by_format[format_name].append({
                "path": str(f),
                "name": f.name,
                "size": size,
                "width": img.width,
                "height": img.height,
            })

            # Estimate savings at quality 85
            output_format = "JPEG" if f.suffix.lower() in {".jpg", ".jpeg", ".heic"} else "PNG"
            if f.suffix.lower() == ".png":
                output_format = "PNG"
            elif f.suffix.lower() == ".webp":
                output_format = "WEBP"
            else:
                output_format = "JPEG"

            estimated = estimate_compressed_size(img, output_format, 85)
            total_estimated += estimated

        except Exception as e:
            errors.append({"path": str(f), "error": str(e)})

    estimated_savings = total_size - total_estimated

    return {
        "directory": str(directory),
        "file_count": sum(len(v) for v in files_by_format.values()),
        "total_size": total_size,
        "total_size_mb": total_size / (1024 * 1024),
        "formats": dict(files_by_format),
        "estimated_savings": estimated_savings,
        "estimated_savings_mb": estimated_savings / (1024 * 1024),
        "compression_rate": (estimated_savings / total_size) * 100 if total_size > 0 else 0,
        "errors": errors,
    }


def show_report(report: Dict) -> None:
    """Display report in rich format."""
    # Summary panel
    console.print(Panel(
        f"[green]Files: {report['file_count']}[/green]\n"
        f"[blue]Total Size: {format_size(report['total_size'])}[/blue]\n"
        f"[yellow]Estimated Savings (85% quality): {format_size(report['estimated_savings'])}[/yellow]\n"
        f"[cyan]Compression Rate: {report['compression_rate']:.1f}%[/cyan]",
        title=f"Image Report for {report['directory']}",
    ))

    # Format distribution table
    if report['formats']:
        table = Table(title="Format Distribution 格式分布", show_header=True)
        table.add_column("Format 格式", style="cyan")
        table.add_column("Files 文件数", style="green", justify="right")
        table.add_column("Size 大小", style="blue", justify="right")

        for format_name, files in report['formats'].items():
            format_size = sum(f['size'] for f in files)
            table.add_row(
                format_name,
                str(len(files)),
                format_size(format_size),
            )

        console.print(table)


def show_compression_result(result: Dict) -> None:
    """Display compression result."""
    if result.get("empty"):
        console.print("[yellow]No images found. 没有找到图片[/yellow]")
        return

    console.print(Panel(
        f"[green]Processed: {result['success_count']}/{result['total_files']} files[/green]\n"
        f"[blue]Total Saved: {result['total_saved_mb']:.2f} MB[/blue]\n"
        f"[cyan]Compression Rate: {(result['total_saved_bytes'] / (result['total_files'] * 100000) * 100) if result['total_files'] > 0 else 0:.1f}%[/cyan]"
        if not result['dry_run'] else
        f"[yellow]Dry Run - Preview Only[/yellow]\n"
        f"[green]Files that would be processed: {result['total_files']}[/green]",
        title="Compression Result 压缩结果",
    ))

    if result['errors']:
        console.print(f"[red]Errors: {len(result['errors'])} files failed[/red]")


def show_conversion_result(result: Dict) -> None:
    """Display conversion result."""
    if result.get("empty"):
        console.print("[yellow]No images to convert. 没有需要转换的图片[/yellow]")
        return

    console.print(Panel(
        f"[green]Converted: {result['success_count']}/{result['total_files']} files[/green]",
        title="Conversion Result 转换结果",
    ))

    if result['errors']:
        console.print(f"[red]Errors: {len(result['errors'])} files failed[/red]")