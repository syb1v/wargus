# Cyrillic bitmap fonts (CP866)

These fonts are used for the Russian translation when the game data was
extracted from a Warcraft II release that only ships CP437 fonts without
Cyrillic glyphs (see `scripts/fonts.lua`).

They are generated from **PT Serif Bold** by ParaType
(https://fonts.google.com/specimen/PT+Serif), licensed under the SIL Open Font
License 1.1 (see `OFL.txt`).

Layout: 15 glyphs per row (the same grid that `wartool` uses for the original
Warcraft II fonts), 15 rows in total so that all CP866 code points
(0x20-0xFF) are available.

| File        | Glyph size | Font size | Notes                          |
|-------------|------------|-----------|--------------------------------|
| `game.png`  | 13x14      | 11 px     | ASCII glyphs from the original Warcraft II font, Cyrillic from PT Serif Bold |
| `large.png` | 17x17      | 13 px     | same                           |
| `small.png` | 7x6        | 5 px      | same                           |
| `small-title.png` | 32x35 | 26 px    | campaign act titles, entirely rendered from PT Serif Bold |
| `large-title.png` | 52x50 | 40 px    | campaign chapter titles, entirely rendered from PT Serif Bold |

`small-title.png` and `large-title.png` are generated offline from
**PT Serif Bold** only (both ASCII and Cyrillic glyphs); they do not contain
glyphs from the original Warcraft II title fonts. The PNGs are checked in and
the generator is not run during the build or at runtime. To regenerate them
manually:

    python generate_titles.py /path/to/PT_Serif-Bold.ttf .

ASCII glyphs (0x20-0x7F) of `game.png`, `large.png` and `small.png` are kept
from the original Warcraft II fonts so that the Latin text stays unchanged.
Cyrillic glyphs are placed at their CP866
positions: 0x80-0xAF (А-п), 0xE0-0xEF (р-я), 0xF0 (Ё), 0xF1 (ё), 0xF8 (°),
0xFC (№).
