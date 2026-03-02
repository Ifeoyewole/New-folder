# PDF Size Reducer Bot

Lossless PDF size reduction using pikepdf, with optional high‑quality lossy compression via Ghostscript.

## Setup

1) Create/activate a Python environment.
2) Install dependencies:

```
pip install -r requirements.txt
```

## Usage

Lossless (best fidelity):

```
python pdf_reduce.py input.pdf output.pdf
```

GUI file picker (select input/output):

```
python pdf_reduce.py --gui
```

High‑quality lossy (smaller size with minimal visible loss):

```
python pdf_reduce.py input.pdf output.pdf --lossy-quality high
```

Stronger reduction (still prioritizing quality):

```
python pdf_reduce.py input.pdf output.pdf --lossy-quality high --dpi 200 --jpeg-quality 85
```

Other lossy presets:

- `balanced` (smaller than high)
- `small` (smallest)

Advanced lossy options:

- `--dpi` to downsample images (e.g., 300, 200, 150)
- `--jpeg-quality` from 1–100 (higher = better quality)

Optional flags:

- `--no-compress-streams` to disable stream compression
- `--linearize` to generate a linearized PDF for fast web view

## Ghostscript (for lossy mode)

Install Ghostscript and ensure `gswin64c` (Windows) or `gs` (macOS/Linux) is on PATH.
