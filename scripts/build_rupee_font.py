"""Build a tiny ₹-only subset of Anek Latin (variable weight axis kept), so English pages showing ₹ don't download the
36 KB latin-ext file for one glyph (rebrand-kit/reference/personas/run_D_build.md §1.2).

Usage: python scripts/build_rupee_font.py   (needs fonttools + brotli: pip install fonttools brotli)
Output: frontend/src/brand/fonts/anek-rupee-wght.woff2, declared in frontend/src/brand/fonts.css with
unicode-range U+20B9 after the fontsource faces, so the browser picks it for ₹.
"""
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "frontend/node_modules/@fontsource-variable/anek-latin/files/anek-latin-latin-ext-wght-normal.woff2"
OUT = ROOT / "frontend/src/brand/fonts/anek-rupee-wght.woff2"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subset.main([
        str(SRC), "--unicodes=U+20B9", "--flavor=woff2", "--layout-features=*",
        "--no-hinting", "--desubroutinize", f"--output-file={OUT}",
    ])
    print(f"{OUT.relative_to(ROOT)}  {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
