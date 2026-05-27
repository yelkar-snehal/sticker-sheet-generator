"""
Map the iPhone-style IMG_*.PNG names to the names layout.py expects.

Edit MAPPING below if your file numbers differ. Then run:

    python3 import_pngs.py /path/to/folder/with/IMG_files

Defaults to ~/Downloads/Sticker Sheets if no path is given.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

# IMG number -> target filename inside input/
MAPPING = {
    "0429": "solkadhi_outline.png",
    "0430": "protein_outline.png",
    "0431": "maida_outline.png",
    "0432": "kaand_outline.png",
    "0433": "logo_outline.png",
    "0434": "logo.png",
    "0435": "kaand.png",
    "0436": "maida.png",
    "0437": "protein.png",
    "0438": "solkadhi.png",
}

DEFAULT_SOURCE = Path.home() / "Downloads" / "Sticker Sheets"
INPUT_DIR = Path(__file__).parent / "input"


def main() -> None:
    source = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not source.is_dir():
        print(f"source folder not found: {source}")
        print("usage: python3 import_pngs.py /path/to/folder")
        sys.exit(1)

    INPUT_DIR.mkdir(parents=True, exist_ok=True)

    available = {p.name.upper(): p for p in source.iterdir() if p.is_file()}
    missing: list[str] = []

    for number, target in MAPPING.items():
        candidate = f"IMG_{number}.PNG"
        if candidate not in available:
            missing.append(candidate)
            continue
        dest = INPUT_DIR / target
        shutil.copy2(available[candidate], dest)
        print(f"  {candidate:18s} -> input/{target}")

    if missing:
        print()
        print("missing files:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(2)

    print()
    print(f"all 10 files copied into {INPUT_DIR}")
    print("next: python3 layout.py")


if __name__ == "__main__":
    main()
