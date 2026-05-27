# Sticker Sheet Generator

![Sticker Sheet Generator workflow](docs/sticker-sheet-flow.svg)

This project takes sticker artwork and matching cut outlines, lines them up neatly, and turns them into print-ready sticker sheets.

It makes two matching sheets:

- an art sheet, which is the page you print
- an outline sheet, which is the page you use for cutting

The tiny but important magic: both sheets use exactly the same sticker positions, so print-then-cut has a much better chance of behaving itself.

## What Is Happening

This is a small Python project. It uses the Pillow image library to open, resize, place, and save PNG images.

By default, it makes an A3 sheet at 300 DPI:

- A3 size: 29.7 cm x 42.0 cm
- Pixel size: 3508 x 4961 px
- Sticker resizing: each sticker is resized to the printed size written in `layout.py`
- Resize method: Pillow's `Image.LANCZOS`, which is a high-quality resize method

## The Little World

```text
sticker-sheets/
  input/              put source PNGs here
  output/             generated sheets appear here
  import_pngs.py      optional helper for iPhone-style IMG files
  layout.py           main sticker sheet generator
  to_pdf.py           optional helper to turn generated PNGs into PDFs
  requirements.txt    Python library list
```

The `input/` and `output/` folders are ignored by Git, so your artwork and generated sheets stay local. The code travels light.

## First-Time Setup

From inside this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

The virtual environment is ignored by Git too. It is just your local toolbox, not something that needs to be packed into the repository suitcase.

## Feed It Stickers

Each sticker needs two PNG files in `input/`:

```text
logo.png            logo_outline.png
solkadhi.png        solkadhi_outline.png
maida.png           maida_outline.png
protein.png         protein_outline.png
kaand.png           kaand_outline.png
```

The normal file is the sticker art. The `_outline` file is the matching cut outline.

If you have iPhone-style files like `IMG_0429.PNG`, you can use:

```bash
python3 import_pngs.py "/path/to/folder/with/images"
```

If your source folder is `~/Downloads/Sticker Sheets`, you can simply run:

```bash
python3 import_pngs.py
```

Edit `MAPPING` in `import_pngs.py` if the image numbers change.

## Make The Sheets

For the current default A3 layout:

```bash
python3 layout.py
```

Generated files appear in `output/`:

```text
art_sheet_1.png
outline_sheet_1.png
art_sheet_2.png
outline_sheet_2.png
```

To also make PDFs:

```bash
python3 to_pdf.py
```

## Changing The Sticker Recipe

Open `layout.py` and edit the `STICKERS` list:

```python
STICKERS = [
    StickerSpec("logo", 3.0, 5),
    StickerSpec("solkadhi", 5.0, 5),
    StickerSpec("maida", 5.0, 5),
    StickerSpec("protein", 5.0, 12),
    StickerSpec("kaand", 5.0, 13),
]
```

Each line is a tiny instruction:

```text
StickerSpec("file name without .png", printed size in cm, quantity)
```

For example, `StickerSpec("logo", 3.0, 5)` means:

- use `input/logo.png`
- use `input/logo_outline.png`
- print each logo sticker as 3 cm x 3 cm
- place 5 logo stickers

## Paper Size Mischief

The default is still A3:

```bash
python3 layout.py
```

For A4:

```bash
python3 layout.py --paper a4
```

For US Letter:

```bash
python3 layout.py --paper letter
```

For any other page size, pass the width and height in centimeters:

```bash
python3 layout.py --width-cm 20 --height-cm 30
```

You can also change print settings:

```bash
python3 layout.py --margin-cm 0.8 --gutter-cm 0.25 --dpi 300
```

Use the same DPI when making PDFs:

```bash
python3 to_pdf.py --dpi 300
```

That is mostly it: add art, pick sizes, run the script, admire the tidy little sheet.
