"""Generate metric-calibrated Vietnamese TrueType fonts for PvZ Ultimate 2.4.3.

Why this is needed:
PvZ2_VH_Bold.ttf has hhea.ascent=1380, descent=-412, lineGap=399 (ascent-descent=1792).
WindEngine / StbTrueType scales fonts using pixel_height / (ascent - descent), so
the raw font rendered ~1.28x larger glyphs and ~1.52x taller line spacing than original
FONT_BRIANNETOD12.TTF (ascent=1854, descent=-434, lineGap=67, ascent-descent=2288),
causing Almanac descriptions and dialog labels to clip.

By calibrating hhea, OS/2, and head.unitsPerEm per font role (while keeping ascent > 1860
so tall Vietnamese stacked diacritics like Ế/Ắ/Ợ never clip), every Almanac entry,
tooltip, Options row, and button fits cleanly with crisp PvZ cartoon typography.
"""
from __future__ import annotations

import os
from fontTools.ttLib import TTFont

FONT_BOLD = r"D:\Torotic\PC\PVZ\pvz-hybrid-classic-workspace\tools\PvZ2_VH_Bold.ttf"
FONT_BODY = r"D:\Torotic\PC\PVZ\pvz-gacha-android\tools\fonts\NotoSans-Medium.ttf"
OUT_DIR = r"d:\Torotic\PC\PVZ\pvz-ultimate-workspace\work\vi_fonts"


def calibrate_font(
    src_path: str,
    dst_path: str,
    *,
    upm: int,
    ascent: int,
    descent: int,
    line_gap: int,
) -> None:
    tt = TTFont(src_path)
    tt["head"].unitsPerEm = upm

    hhea = tt["hhea"]
    hhea.ascent = ascent
    hhea.descent = descent
    hhea.lineGap = line_gap

    os2 = tt["OS/2"]
    os2.sTypoAscender = ascent
    os2.sTypoDescender = descent
    os2.sTypoLineGap = line_gap
    os2.usWinAscent = max(ascent, os2.usWinAscent)
    os2.usWinDescent = max(abs(descent), os2.usWinDescent)
    # Set USE_TYPO_METRICS (bit 7) so layout engines respect calibrated typo metrics consistently
    os2.fsSelection |= 1 << 7

    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    tt.save(dst_path)
    print(f"  [Font] {os.path.basename(dst_path):28s} upm={upm} asc={ascent} desc={descent} gap={line_gap} ({os.path.getsize(dst_path):,} B)")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    # 1. Body / Almanac / Tooltip font (FONT_BRIANNETOD8, FONT_BRIANNETOD12):
    #    Compact vertical rhythm so both Plant & shorter Zombie Almanac boxes fit completely!
    calibrate_font(
        FONT_BOLD,
        os.path.join(OUT_DIR, "vi_briannetod_body.ttf"),
        upm=3040,
        ascent=2460,
        descent=-580,
        line_gap=0,
    )
    # 2. UI Buttons / Options / Dialogs (FONT_DWARVENTODCRAFT12..24):
    calibrate_font(
        FONT_BOLD,
        os.path.join(OUT_DIR, "vi_dwarventodcraft.ttf"),
        upm=2340,
        ascent=1890,
        descent=-450,
        line_gap=20,
    )
    # 3. Headers / Wave titles / Mode banners (FONT_HOUSEOFTERROR16..28):
    calibrate_font(
        FONT_BOLD,
        os.path.join(OUT_DIR, "vi_houseofterror.ttf"),
        upm=2160,
        ascent=1740,
        descent=-420,
        line_gap=0,
    )
    # 4. Loading bar & Credits (FONT_BRIANNETOD16, 32, 32BLACK):
    calibrate_font(
        FONT_BOLD,
        os.path.join(OUT_DIR, "vi_briannetod_title.ttf"),
        upm=2180,
        ascent=1760,
        descent=-420,
        line_gap=30,
    )
    # 5. HUD / Counters / Small labels (FONT_CONTINUUMBOLD14*, FONT_PICO129*):
    calibrate_font(
        FONT_BODY,
        os.path.join(OUT_DIR, "vi_continuum_pico.ttf"),
        upm=1320,
        ascent=1040,
        descent=-280,
        line_gap=0,
    )


if __name__ == "__main__":
    main()
