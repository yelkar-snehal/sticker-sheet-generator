"""Generate print-ready sticker sheets from PNG artwork and cut outlines."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

# ---------- Print constants ----------
DEFAULT_DPI = 300
CM_TO_INCH = 1 / 2.54

PAPER_SIZES_CM = {
    "a3": (29.7, 42.0),
    "a4": (21.0, 29.7),
    "letter": (21.59, 27.94),
}

# ---------- Layout constants ----------
DEFAULT_PAPER = "a3"
DEFAULT_MARGIN_CM = 0.8     # safe margin from sheet edges
DEFAULT_GUTTER_CM = 0.25    # spacing between stickers (cut tolerance)

INPUT_DIR = Path(__file__).parent / "input"
OUTPUT_DIR = Path(__file__).parent / "output"


@dataclass
class StickerSpec:
    name: str           # base file name (e.g. "logo")
    size_cm: float      # printed edge length in cm
    quantity: int       # how many to place

    def size_px(self, dpi: int) -> int:
        return cm_to_px(self.size_cm, dpi)


@dataclass
class LayoutSettings:
    dpi: int
    sheet_w_cm: float
    sheet_h_cm: float
    margin_cm: float
    gutter_cm: float

    @property
    def sheet_w_px(self) -> int:
        return cm_to_px(self.sheet_w_cm, self.dpi)

    @property
    def sheet_h_px(self) -> int:
        return cm_to_px(self.sheet_h_cm, self.dpi)

    @property
    def margin_px(self) -> int:
        return cm_to_px(self.margin_cm, self.dpi)

    @property
    def gutter_px(self) -> int:
        return cm_to_px(self.gutter_cm, self.dpi)


# ---------- Edit this list to change the run ----------
STICKERS: list[StickerSpec] = [
    StickerSpec("logo",       3.0,  5),
    StickerSpec("solkadhi",   5.0,  5),
    StickerSpec("maida",      5.0, 5),
    StickerSpec("protein",    5.0, 12),
    StickerSpec("kaand",      5.0, 13),
]


def cm_to_px(value_cm: float, dpi: int) -> int:
    return round(value_cm * CM_TO_INCH * dpi)


def load_pair(name: str, size_px: int) -> tuple[Image.Image, Image.Image]:
    """Load art and outline, resize both to the printed size."""
    art_path = INPUT_DIR / f"{name}.png"
    outline_path = INPUT_DIR / f"{name}_outline.png"
    if not art_path.exists():
        raise FileNotFoundError(f"Missing artwork: {art_path}")
    if not outline_path.exists():
        raise FileNotFoundError(f"Missing outline: {outline_path}")

    art = Image.open(art_path).convert("RGBA")
    outline = Image.open(outline_path).convert("RGBA")

    art = art.resize((size_px, size_px), Image.LANCZOS)
    outline = outline.resize((size_px, size_px), Image.LANCZOS)
    return art, outline


def expand_queue(dpi: int) -> list[tuple[str, int, Image.Image, Image.Image]]:
    """Build a flat list of every sticker instance to place.

    Bigger stickers placed first so the row-packer settles them in a stable order.
    """
    queue: list[tuple[str, int, Image.Image, Image.Image]] = []
    for spec in sorted(STICKERS, key=lambda s: -s.size_px(dpi)):
        size_px = spec.size_px(dpi)
        art, outline = load_pair(spec.name, size_px)
        for _ in range(spec.quantity):
            queue.append((spec.name, size_px, art, outline))
    return queue


def pack_into_sheets(
    queue: list[tuple[str, int, Image.Image, Image.Image]],
    settings: LayoutSettings,
) -> list[list[tuple[int, int, Image.Image, Image.Image]]]:
    """Row-based bin packing.

    Returns a list of sheets, each sheet a list of (x, y, art, outline) placements.
    Algorithm: greedy shelf packing. Open a row at the tallest sticker that fits
    leftmost, fill to the right, then drop down once the row is full.
    """
    usable_w = settings.sheet_w_px - 2 * settings.margin_px
    usable_h = settings.sheet_h_px - 2 * settings.margin_px

    sheets: list[list[tuple[int, int, Image.Image, Image.Image]]] = []
    current: list[tuple[int, int, Image.Image, Image.Image]] = []
    cursor_x = settings.margin_px
    cursor_y = settings.margin_px
    row_height = 0

    for name, size_px, art, outline in queue:
        # Wrap to next row if this sticker won't fit horizontally.
        if cursor_x + size_px > settings.margin_px + usable_w:
            cursor_x = settings.margin_px
            cursor_y += row_height + settings.gutter_px
            row_height = 0

        # Start a new sheet if no vertical room left.
        if cursor_y + size_px > settings.margin_px + usable_h:
            sheets.append(current)
            current = []
            cursor_x = settings.margin_px
            cursor_y = settings.margin_px
            row_height = 0

        current.append((cursor_x, cursor_y, art, outline))
        cursor_x += size_px + settings.gutter_px
        row_height = max(row_height, size_px)

    if current:
        sheets.append(current)
    return sheets


def render_sheets(
    sheets: list[list[tuple[int, int, Image.Image, Image.Image]]],
    settings: LayoutSettings,
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for old_sheet in (
        *OUTPUT_DIR.glob("art_sheet_*.png"),
        *OUTPUT_DIR.glob("outline_sheet_*.png"),
    ):
        old_sheet.unlink(missing_ok=True)

    for idx, placements in enumerate(sheets, start=1):
        sheet_size = (settings.sheet_w_px, settings.sheet_h_px)
        art_sheet = Image.new("RGBA", sheet_size, (255, 255, 255, 255))
        outline_sheet = Image.new("RGBA", sheet_size, (255, 255, 255, 255))

        for x, y, art, outline in placements:
            art_sheet.alpha_composite(art, (x, y))
            outline_sheet.alpha_composite(outline, (x, y))

        art_path = OUTPUT_DIR / f"art_sheet_{idx}.png"
        outline_path = OUTPUT_DIR / f"outline_sheet_{idx}.png"
        art_sheet.convert("RGB").save(art_path, dpi=(settings.dpi, settings.dpi))
        outline_sheet.convert("RGB").save(outline_path, dpi=(settings.dpi, settings.dpi))
        print(f"  sheet {idx}: {len(placements)} stickers")
        print(f"    -> {art_path.name}")
        print(f"    -> {outline_path.name}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate matching art and outline sticker sheets."
    )
    parser.add_argument(
        "--paper",
        choices=sorted(PAPER_SIZES_CM),
        default=DEFAULT_PAPER,
        help="paper size to use; default is a3",
    )
    parser.add_argument(
        "--width-cm",
        type=float,
        help="custom page width in cm; use with --height-cm",
    )
    parser.add_argument(
        "--height-cm",
        type=float,
        help="custom page height in cm; use with --width-cm",
    )
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument("--margin-cm", type=float, default=DEFAULT_MARGIN_CM)
    parser.add_argument("--gutter-cm", type=float, default=DEFAULT_GUTTER_CM)
    return parser.parse_args()


def build_settings(args: argparse.Namespace) -> LayoutSettings:
    if (args.width_cm is None) != (args.height_cm is None):
        raise ValueError("use both --width-cm and --height-cm for a custom size")

    if args.width_cm is not None and args.height_cm is not None:
        sheet_w_cm, sheet_h_cm = args.width_cm, args.height_cm
    else:
        sheet_w_cm, sheet_h_cm = PAPER_SIZES_CM[args.paper]

    return LayoutSettings(
        dpi=args.dpi,
        sheet_w_cm=sheet_w_cm,
        sheet_h_cm=sheet_h_cm,
        margin_cm=args.margin_cm,
        gutter_cm=args.gutter_cm,
    )


def main() -> None:
    settings = build_settings(parse_args())

    print(
        f"{settings.sheet_w_cm:g} x {settings.sheet_h_cm:g} cm @ "
        f"{settings.dpi} DPI = {settings.sheet_w_px} x {settings.sheet_h_px} px"
    )
    print(f"margin {settings.margin_cm:g} cm, gutter {settings.gutter_cm:g} cm")
    print()

    queue = expand_queue(settings.dpi)
    print(f"placing {len(queue)} stickers across sheets...")
    sheets = pack_into_sheets(queue, settings)
    print(f"used {len(sheets)} sheet(s)")
    print()

    render_sheets(sheets, settings)
    print()
    print("done. check the output/ folder.")


if __name__ == "__main__":
    main()
