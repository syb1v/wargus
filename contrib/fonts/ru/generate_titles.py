#!/usr/bin/env python3
"""Generate CP866 Cyrillic versions of the episode title fonts.

Usage:
    python generate_titles.py <original_fonts_dir> <PT_Serif-Bold.ttf> <output_dir>

<original_fonts_dir> must contain small_episode_titles.png and
large_episode_titles.png extracted from Warcraft II. ASCII glyphs are kept
from those files, Cyrillic glyphs are rendered with PT Serif Bold.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

NEEDED_CODES = (
    list(range(0x80, 0xB0)) + list(range(0xE0, 0xF0)) + [0xF0, 0xF1, 0xF8, 0xFC]
)

CONFIG = {
    "small-title": dict(src="small_episode_titles.png", gw=32, gh=35, size=26, baseline=28),
    "large-title": dict(src="large_episode_titles.png", gw=52, gh=50, size=40, baseline=40),
}


def build(src_dir: Path, ttf: str, out_dir: Path, name: str, cfg: dict) -> None:
    orig = Image.open(src_dir / cfg["src"])
    if orig.mode != "P":
        raise SystemExit(f"{cfg['src']}: expected paletted image")
    palette = orig.getpalette()
    transparency = orig.info.get("transparency")
    gw, gh = cfg["gw"], cfg["gh"]
    rows = 15
    width = gw * rows
    if orig.size[0] != width:
        raise SystemExit(f"{cfg['src']}: unexpected width {orig.size[0]}")

    out = Image.new("P", (width, rows * gh), 255)
    out.putpalette(palette)
    dst = out.load()
    src = orig.load()
    for y in range(min(orig.size[1], rows * gh)):
        for x in range(width):
            dst[x, y] = src[x, y]

    font = ImageFont.truetype(ttf, cfg["size"])

    def clear_code(code: int) -> None:
        frame = code - 32
        if frame < 0:
            return
        row, col = divmod(frame, 15)
        if row >= rows:
            return
        for yy in range(gh):
            for xx in range(gw):
                dst[col * gw + xx, row * gh + yy] = 255

    for code in range(0x80, 0x100):
        clear_code(code)

    for code in NEEDED_CODES:
        char = bytes([code]).decode("cp866")
        clear_code(code)
        pad = 48
        img = Image.new("L", (gw + 2 * pad, gh + 2 * pad), 0)
        ImageDraw.Draw(img).text((pad, pad + cfg["baseline"]), char, font=font, fill=255, anchor="ls")
        bbox = img.getbbox()
        if bbox is None:
            continue
        left, top, right, bottom = bbox
        crop = img.crop(bbox)
        cw, ch = crop.size
        maxw = gw - 2
        if cw > maxw:
            crop = crop.resize((maxw, ch), Image.LANCZOS)
            cw, ch = crop.size
        cell_top = top - pad
        if cell_top + ch > gh:
            cell_top = gh - ch
        mask = [[0] * gw for _ in range(gh)]
        for yy in range(ch):
            ty = cell_top + yy
            if 0 <= ty < gh:
                for xx in range(cw):
                    mask[ty][xx] = crop.getpixel((xx, yy))

        cell = [[0] * gw for _ in range(gh)]
        filled = [[False] * gw for _ in range(gh)]
        for yy in range(gh):
            for xx in range(gw):
                alpha = mask[yy][xx]
                if alpha >= 45:
                    filled[yy][xx] = True
                if alpha >= 220:
                    cell[yy][xx] = 1
                elif alpha >= 160:
                    cell[yy][xx] = 2
                elif alpha >= 100:
                    cell[yy][xx] = 3
                elif alpha >= 45:
                    cell[yy][xx] = 4
        # shadow to the top-left, matching the bundled small/large fonts
        for yy in range(gh):
            for xx in range(gw):
                if not filled[yy][xx]:
                    if (xx > 0 and yy > 0 and filled[yy - 1][xx - 1]) or (xx > 0 and filled[yy][xx - 1]):
                        cell[yy][xx] = 5

        frame = code - 32
        row, col = divmod(frame, 15)
        for yy in range(gh):
            for xx in range(gw):
                value = cell[yy][xx]
                dst[col * gw + xx, row * gh + yy] = 255 if value == 0 else value

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    if transparency is not None:
        out.save(path, transparency=transparency, optimize=True)
    else:
        out.save(path, optimize=True)
    print(f"built {path} ({out.size[0]}x{out.size[1]})")


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    src_dir, ttf, out_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    for name, cfg in CONFIG.items():
        build(src_dir, ttf, out_dir, name, cfg)


if __name__ == "__main__":
    main()
