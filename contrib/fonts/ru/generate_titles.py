from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys

TTF = r'C:\Users\Sokol\AppData\Local\Temp\opencode\ptserif\PT_Serif-Web-Bold.ttf'
SRC = Path(r'C:\Games\Wargus\graphics\ui\fonts')
OUT = Path(r'C:\Users\Sokol\OneDrive\Документы\Проект по умолчанию\wargus-fix\wargus\contrib\fonts\ru')
needed_codes = list(range(0x80, 0xB0)) + list(range(0xE0, 0xF0)) + [0xF0, 0xF1, 0xF8, 0xFC]

CONFIG = {
    'small-title': dict(src='small_episode_titles.png', gw=32, gh=35, size=26, baseline=28, shadow=True, levels=(220,160,100,45)),
    'large-title': dict(src='large_episode_titles.png', gw=52, gh=50, size=40, baseline=40, shadow=True, levels=(220,160,100,45)),
}

for name, cfg in CONFIG.items():
    orig = Image.open(SRC / cfg['src'])
    assert orig.mode == 'P'
    pal = orig.getpalette()
    trns = orig.info.get('transparency')
    sw, sh = orig.size
    gw, gh = cfg['gw'], cfg['gh']
    assert sw == gw * 15 and sh % gh == 0, (name, orig.size)
    rows = 15
    out = Image.new('P', (sw, rows * gh), 255)
    out.putpalette(pal)
    px = out.load()
    src = orig.load()
    # keep original ASCII/non-CP866 cells (rows as available)
    for y in range(min(sh, rows * gh)):
        for x in range(sw):
            px[x, y] = src[x, y]

    font = ImageFont.truetype(TTF, cfg['size'])

    def clear_code(code):
        frame = code - 32
        if frame < 0:
            return
        r, c = divmod(frame, 15)
        if r >= rows:
            return
        for yy in range(gh):
            for xx in range(gw):
                px[c * gw + xx, r * gh + yy] = 255

    for code in range(0x80, 0x100):
        clear_code(code)

    a1, a2, a3, a4 = cfg['levels']
    for code in needed_codes:
        ch = bytes([code]).decode('cp866')
        clear_code(code)
        pad = 48
        W, H = gw + 2 * pad, gh + 2 * pad
        img = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(img)
        d.text((pad, pad + cfg['baseline']), ch, font=font, fill=255, anchor='ls')
        bbox = img.getbbox()
        if bbox is None:
            continue
        l, t, r, b = bbox
        crop = img.crop((l, t, r, b))
        cw, chh = crop.size
        maxw = gw - (2 if cfg.get('shadow') else 0)
        if cw > maxw:
            crop = crop.resize((maxw, chh), Image.LANCZOS)
            cw, chh = crop.size
        cell_top = t - pad
        # keep glyph inside the cell vertically
        if cell_top + chh > gh:
            cell_top = gh - chh
        mask = [[0] * gw for _ in range(gh)]
        for yy in range(chh):
            ty = cell_top + yy
            if not (0 <= ty < gh):
                continue
            for xx in range(cw):
                if 0 <= xx < gw:
                    mask[ty][xx] = crop.getpixel((xx, yy))

        def a2i(a):
            if a >= a1: return 1
            if a >= a2: return 2
            if a >= a3: return 3
            if a >= a4: return 4
            return 0

        cell = [[0] * gw for _ in range(gh)]
        fill = [[False] * gw for _ in range(gh)]
        for yy in range(gh):
            for xx in range(gw):
                a = mask[yy][xx]
                if a >= a4:
                    fill[yy][xx] = True
                idx = a2i(a)
                if idx:
                    cell[yy][xx] = idx
        if cfg.get('shadow'):
            for yy in range(gh):
                for xx in range(gw):
                    if not fill[yy][xx]:
                        s = False
                        if xx - 1 >= 0 and yy - 1 >= 0 and fill[yy - 1][xx - 1]:
                            s = True
                        if xx - 1 >= 0 and fill[yy][xx - 1]:
                            s = True
                        if s:
                            cell[yy][xx] = 5
        frame = code - 32
        r, c = divmod(frame, 15)
        for yy in range(gh):
            for xx in range(gw):
                v = cell[yy][xx]
                px[c * gw + xx, r * gh + yy] = 255 if v == 0 else v

    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / (name + '.png')
    if trns is not None:
        out.save(dst, transparency=trns, optimize=True)
    else:
        out.save(dst, optimize=True)
    print('built', name, out.size, '->', dst, dst.stat().st_size)
