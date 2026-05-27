"""
Bundle the PNG sheets in output/ into two PDFs.

    output/art_sheets.pdf      <- all art_sheet_*.png pages
    output/outline_sheets.pdf  <- all outline_sheet_*.png pages

Run after layout.py:
    python3 to_pdf.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

DEFAULT_DPI = 300
OUTPUT = Path(__file__).parent / "output"


def collect(prefix: str) -> list[Path]:
    files = sorted(OUTPUT.glob(f"{prefix}_*.png"))
    if not files:
        raise FileNotFoundError(
            f"no {prefix}_*.png files in {OUTPUT}. run layout.py first."
        )
    return files


def to_pdf(prefix: str, pdf_name: str, dpi: int) -> None:
    pages = collect(prefix)
    images = [Image.open(p).convert("RGB") for p in pages]
    first, rest = images[0], images[1:]
    out_path = OUTPUT / pdf_name
    first.save(
        out_path,
        save_all=True,
        append_images=rest,
        resolution=dpi,
    )
    print(f"  {out_path.name}  ({len(images)} page(s))")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build PDFs from generated PNG sheets.")
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    args = parser.parse_args()

    print("building PDFs...")
    to_pdf("art_sheet", "art_sheets.pdf", args.dpi)
    to_pdf("outline_sheet", "outline_sheets.pdf", args.dpi)
    print("done.")


if __name__ == "__main__":
    main()
