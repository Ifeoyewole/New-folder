import argparse
import shutil
import subprocess
from pathlib import Path

import pikepdf
import tkinter as tk
from tkinter import filedialog


def reduce_pdf(input_path: Path, output_path: Path, compress_streams: bool, linearize: bool) -> None:
    with pikepdf.open(str(input_path)) as pdf:
        pdf.save(
            str(output_path),
            compress_streams=compress_streams,
            linearize=linearize,
            # Recompress images when possible and remove unused objects.
            object_stream_mode=pikepdf.ObjectStreamMode.generate,
            recompress_flate=True,
        )


def resolve_ghostscript() -> str | None:
    return shutil.which("gswin64c") or shutil.which("gswin32c") or shutil.which("gs")


def reduce_pdf_lossy(
    input_path: Path,
    output_path: Path,
    quality: str,
    dpi: int | None,
    jpeg_quality: int | None,
) -> None:
    gs = resolve_ghostscript()
    if not gs:
        raise RuntimeError(
            "Ghostscript not found. Install Ghostscript and ensure gswin64c/gs is on PATH."
        )

    quality_map = {
        "high": "/printer",
        "balanced": "/ebook",
        "small": "/screen",
    }
    settings = quality_map[quality]

    cmd = [
        gs,
        "-sDEVICE=pdfwrite",
        f"-dPDFSETTINGS={settings}",
        "-dCompatibilityLevel=1.4",
        "-dDetectDuplicateImages=true",
        "-dCompressFonts=true",
        "-dSubsetFonts=true",
        "-dAutoRotatePages=/None",
        "-dNOPAUSE",
        "-dBATCH",
        "-dSAFER",
        "-sOutputFile=" + str(output_path),
        str(input_path),
    ]
    if dpi:
        cmd.extend(
            [
                "-dDownsampleColorImages=true",
                "-dDownsampleGrayImages=true",
                "-dDownsampleMonoImages=true",
                "-dColorImageDownsampleType=/Bicubic",
                "-dGrayImageDownsampleType=/Bicubic",
                "-dMonoImageDownsampleType=/Bicubic",
                f"-dColorImageResolution={dpi}",
                f"-dGrayImageResolution={dpi}",
                f"-dMonoImageResolution={dpi}",
            ]
        )
    if jpeg_quality:
        cmd.append(f"-dJPEGQ={jpeg_quality}")
    subprocess.run(cmd, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reduce PDF size. Use lossless mode by default or Ghostscript for lossy compression."
    )
    parser.add_argument("input", type=Path, nargs="?", help="Input PDF path")
    parser.add_argument("output", type=Path, nargs="?", help="Output PDF path")
    parser.add_argument(
        "--no-compress-streams",
        action="store_true",
        help="Disable stream compression",
    )
    parser.add_argument(
        "--linearize",
        action="store_true",
        help="Enable linearized (fast web view) output",
    )
    parser.add_argument(
        "--lossy-quality",
        choices=["high", "balanced", "small"],
        help="Use Ghostscript lossy compression. Prefer 'high' for best quality.",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        help="Downsample images to this DPI (e.g., 300, 200, 150).",
    )
    parser.add_argument(
        "--jpeg-quality",
        type=int,
        help="JPEG quality 1-100 (higher = better quality, larger files).",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Select input/output using a file dialog",
    )
    return parser.parse_args()


def select_paths() -> tuple[Path, Path]:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    input_file = filedialog.askopenfilename(
        title="Select input PDF",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
    )
    if not input_file:
        raise RuntimeError("No input file selected.")

    output_file = filedialog.asksaveasfilename(
        title="Select output PDF",
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf")],
        initialfile=Path(input_file).stem + "_reduced.pdf",
    )
    if not output_file:
        raise RuntimeError("No output file selected.")

    return Path(input_file), Path(output_file)


def main() -> None:
    args = parse_args()
    if args.input is None or args.output is None:
        args.gui = True

    if args.gui:
        args.input, args.output = select_paths()

    if not args.input.exists():
        raise FileNotFoundError(f"Input not found: {args.input}")
    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.lossy_quality:
        reduce_pdf_lossy(
            input_path=args.input,
            output_path=args.output,
            quality=args.lossy_quality,
            dpi=args.dpi,
            jpeg_quality=args.jpeg_quality,
        )
    else:
        reduce_pdf(
            input_path=args.input,
            output_path=args.output,
            compress_streams=not args.no_compress_streams,
            linearize=args.linearize,
        )


if __name__ == "__main__":
    main()
