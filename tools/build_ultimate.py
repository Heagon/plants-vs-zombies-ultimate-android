"""Build and sign all three Android APK editions of PvZ Ultimate v2.4.3 (EN, VI, CN-Raw).

- Unified Heagon release signing keystore (pvz-release.keystore) so EN <-> VI <-> CN-Raw
  share the exact same package ID (com.ultimate.pvz) and signing certificate for seamless
  in-place updates preserving player save data.
- VI edition:
  * 100% Vietnamese LawnStrings (all 3,116 keys) across all 4 locale slots (EN/ZH_CN/ZH_TW/ES)
    so it always launches in Vietnamese regardless of Android system locale.
  * Full Vietnamese TrueType font replacement (PvZ2_VH_Bold.ttf + NotoSans-Medium.ttf) across
    all 18 UI/HUD/Credits fonts in both ENUS and ZHCN font groups.
  * 8 localized Vietnamese NoAtlas textures (PVZ_LOGO "Bản Tinh Hoa", ZombieNote1..4,
    ZombieFinalNote, ZombieNoteHelp, Credits_ZombieNote) with RSG row-filter table zeroed.
- EN edition:
  * Polished English LawnStrings (3,116 keys, 0 CJK leaks).
- CN-Raw edition:
  * Unmodified official main.rsb with unified Heagon release signature and Chinese launcher label.

Usage:
  python -X utf8 build_ultimate.py --build-id B.0.1 --editions cn en vi
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(SCRIPT_DIR)
SRC_APK = os.path.join(WORKSPACE, "source", "2.4.3_Android.apk")
SRC_RSB = os.path.join(WORKSPACE, "work", "assets", "main.rsb")
EXTRACTED_STRINGS = os.path.join(WORKSPACE, "work", "extracted_strings")
VI_TEXTURES_DIR = os.path.join(WORKSPACE, "work", "vi_textures")
TRANSLATIONS_DIR = os.path.join(WORKSPACE, "translations")
WORK_DIR = os.path.join(WORKSPACE, "work")
OUTPUT_DIR = os.path.join(WORKSPACE, "output")

FONT_BOLD = r"D:\Torotic\PC\PVZ\pvz-hybrid-classic-workspace\tools\PvZ2_VH_Bold.ttf"
FONT_BODY = r"D:\Torotic\PC\PVZ\pvz-gacha-android\tools\fonts\NotoSans-Medium.ttf"
VI_FONTS_DIR = os.path.join(WORKSPACE, "work", "vi_fonts")
NOTO_LICENSE = r"D:\Torotic\PC\PVZ\pvz-gacha-android\tools\fonts\OFL.txt"

VI_STRING_OVERRIDES = {
    "NEW_OPTIONS_LANGUAGE_ENGLISH": "Tiếng Việt",
    "NEW_OPTIONS_LANGUAGE_CHINESE": "Tiếng Việt",
    "NEW_OPTIONS_LANGUAGE_TRADITIONAL_CHINESE": "Tiếng Việt",
    "NEW_OPTIONS_LANGUAGE_SPANISH": "Tiếng Việt",
    "NEW_OPTIONS_USER_DATA_FORMAT": "Định dạng hồ sơ",
    "NEW_OPTIONS_LEVEL_DATA_FORMAT": "Định dạng màn",
    "ALMANAC_INDEX": "MỤC LỤC",
    "BACK_TO_GAME": "Tiếp Tục Chơi",
    "NEW_OPTIONS_SEED_BANK_TOP": "Ở trên",
    "NEW_OPTIONS_MAIN_MENU_ZOMBIE_HAND": "Tay Zombie",
}

JAVA_EXE = r"D:\LDHeagon\tools\jdk-21.0.12.1+1\bin\java.exe"
UBER_SIGNER = r"D:\Torotic\PC\PVZ\pvz-fusion-en-workspace\tools\uber-apk-signer.jar"
KEYSTORE = r"D:\Torotic\PC\PVZ\pvz-fusion-en-workspace\keystore\pvz-release.keystore"
KS_ALIAS = "pvz-en"
KS_PASS = "pvz-fusion-english-heagon-2026"

GAME_VERSION = "2.4.3"

sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, r"d:\Torotic\PC\PVZ\pvz-gacha-workspace\scripts")
from rsb_patcher import patch_rsb  # noqa: E402
from repack import repack_apk  # noqa: E402


def parse_lawnstrings_ordered(path: str) -> list[tuple[str, str]]:
    txt = open(path, "r", encoding="utf-8-sig").read()
    items: list[tuple[str, str]] = []
    cur_k = None
    cur_lines: list[str] = []
    for line in txt.splitlines():
        m = re.match(r"^\[([A-Za-z0-9_\-\.]+)\]\s*$", line.strip())
        if m:
            if cur_k is not None:
                items.append((cur_k, "\n".join(cur_lines).strip()))
            cur_k = m.group(1)
            cur_lines = []
        else:
            if cur_k is not None:
                cur_lines.append(line)
    if cur_k is not None:
        items.append((cur_k, "\n".join(cur_lines).strip()))
    return items


def serialize_lawnstrings(items: list[tuple[str, str]]) -> bytes:
    parts = []
    for k, v in items:
        parts.append(f"[{k}]\n{v}\n")
    return ("\n".join(parts) + "\n").encode("utf-8-sig")


def patch_manifest_label(orig_manifest: bytes, new_label: str) -> bytes:
    """In-place UTF-16LE patch of the 12-char 'PvZ Ultimate' app label in AndroidManifest.xml."""
    old_label = "PvZ Ultimate"
    if len(new_label) != len(old_label):
        raise ValueError(f"Label {new_label!r} must be exactly {len(old_label)} chars (got {len(new_label)})")
    old_b = old_label.encode("utf-16le")
    new_b = new_label.encode("utf-16le")
    count = orig_manifest.count(old_b)
    if count != 1:
        raise RuntimeError(f"Expected 1 occurrence of {old_label!r} in AndroidManifest.xml, found {count}")
    return orig_manifest.replace(old_b, new_b, 1)


def load_vi_translations() -> dict[str, str]:
    merged: dict[str, str] = {}
    p3 = os.path.join(TRANSLATIONS_DIR, "vi_chunk_3.json")
    if os.path.exists(p3):
        merged.update(json.load(open(p3, "r", encoding="utf-8")))
    sub_dir = os.path.join(TRANSLATIONS_DIR, "subchunks")
    for ci in range(1, 9):
        p = os.path.join(sub_dir, f"vi_{ci}.json")
        if os.path.exists(p):
            merged.update(json.load(open(p, "r", encoding="utf-8")))
    merged.update(VI_STRING_OVERRIDES)
    return merged


def validate_vi_translations(en_items: list[tuple[str, str]], vi_map: dict[str, str]) -> list[tuple[str, str]]:
    tag_re = re.compile(r"\{[A-Za-z0-9_]+\}")
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    missing = []
    tag_warnings = []
    cjk_hits = []
    out: list[tuple[str, str]] = []

    for k, en_val in en_items:
        if k not in vi_map:
            missing.append(k)
            out.append((k, en_val))
            continue
        vi_val = str(vi_map[k]).strip()
        if en_val.strip() and not vi_val:
            missing.append(k)
            vi_val = en_val
        en_tags = sorted(tag_re.findall(en_val))
        vi_tags = sorted(tag_re.findall(vi_val))
        if en_tags != vi_tags:
            tag_warnings.append((k, en_tags, vi_tags))
        if cjk_re.search(vi_val):
            cjk_hits.append((k, vi_val[:60]))
        out.append((k, vi_val))

    print(f"  [VI Audit] total={len(out)}, missing={len(missing)}, tag_mismatches={len(tag_warnings)}, cjk_hits={len(cjk_hits)}")
    if missing:
        print("    Missing sample:", missing[:10])
        raise RuntimeError(f"VI translation missing {len(missing)} keys!")
    if tag_warnings:
        print("    Tag mismatch sample:")
        for k, et, vt in tag_warnings[:15]:
            print(f"      [{k}] en={et} vs vi={vt}")
    if cjk_hits:
        print("    CJK hits sample:", cjk_hits[:10])
    return out


def build_polished_en_bytes(en_items: list[tuple[str, str]]) -> bytes:
    cleaned = []
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    fixed = 0
    for k, v in en_items:
        if "蒲公英の心吹到天涯" in v:
            v = v.replace("蒲公英の心吹到天涯", "DandelionHeart")
            fixed += 1
        if cjk_re.search(v):
            print(f"  [EN WARN] Residual CJK in [{k}]: {v[:80]!r}")
        cleaned.append((k, v))
    print(f"  [EN Audit] total={len(cleaned)}, cjk_fixed={fixed}")
    return serialize_lawnstrings(cleaned)


def make_font_patches(locale_folder: str, rsg_suffix: str) -> dict[str, dict[str, bytes]]:
    briannetod_body = open(os.path.join(VI_FONTS_DIR, "vi_briannetod_body.ttf"), "rb").read()
    dwarven = open(os.path.join(VI_FONTS_DIR, "vi_dwarventodcraft.ttf"), "rb").read()
    terror = open(os.path.join(VI_FONTS_DIR, "vi_houseofterror.ttf"), "rb").read()
    briannetod_title = open(os.path.join(VI_FONTS_DIR, "vi_briannetod_title.ttf"), "rb").read()
    continuum_pico = open(os.path.join(VI_FONTS_DIR, "vi_continuum_pico.ttf"), "rb").read()
    lf = locale_folder.upper()

    loading_fonts = {
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_BRIANNETOD8.TTF": briannetod_body,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_BRIANNETOD12.TTF": briannetod_body,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_DWARVENTODCRAFT12.TTF": dwarven,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_DWARVENTODCRAFT15.TTF": dwarven,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_DWARVENTODCRAFT18.TTF": dwarven,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_DWARVENTODCRAFT24.TTF": dwarven,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_HOUSEOFTERROR16.TTF": terror,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_HOUSEOFTERROR20.TTF": terror,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_HOUSEOFTERROR24.TTF": terror,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_HOUSEOFTERROR28.TTF": terror,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_CONTINUUMBOLD14.TTF": continuum_pico,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_CONTINUUMBOLD14OUTLINE.TTF": continuum_pico,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_PICO129.TTF": continuum_pico,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_PICO129_BIG.TTF": continuum_pico,
        f"LOCALES\\{lf}\\FONTS\\600\\LOADINGFONTS\\FONT_PICO129_SMALL.TTF": continuum_pico,
    }
    loaderbar_fonts = {
        f"LOCALES\\{lf}\\FONTS\\600\\LOADERBARFONT\\FONT_BRIANNETOD16.TTF": briannetod_title,
    }
    credits_fonts = {
        f"LOCALES\\{lf}\\FONTS\\600\\DELAYLOAD_CREDITS\\FONT_BRIANNETOD32.TTF": briannetod_title,
        f"LOCALES\\{lf}\\FONTS\\600\\DELAYLOAD_CREDITS\\FONT_BRIANNETOD32BLACK.TTF": briannetod_title,
    }
    return {
        f"LoadingFonts_Fonts_600_{rsg_suffix}": loading_fonts,
        f"LoaderBarFont_Fonts_600_{rsg_suffix}": loaderbar_fonts,
        f"DelayLoad_Credits_Fonts_600_{rsg_suffix}": credits_fonts,
    }


def load_rgba(png_name: str, expected_size: tuple[int, int]) -> bytes:
    img = Image.open(os.path.join(VI_TEXTURES_DIR, png_name)).convert("RGBA")
    if img.size != expected_size:
        raise ValueError(f"{png_name} size {img.size} != expected {expected_size}")
    return img.tobytes("raw", "RGBA")


def make_vi_p1_patches() -> dict[str, dict[str, bytes]]:
    return {
        "LoaderBarFont_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\LOADERBARFONT\\NOATLAS\\PVZ_LOGO.PTX": load_rgba("PVZ_LOGO.png", (952, 225)),
        },
        "DelayLoad_ZombieNote1_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIENOTE1\\NOATLAS\\ZOMBIENOTE1.PTX": load_rgba("ZOMBIENOTE1.png", (537, 344)),
        },
        "DelayLoad_ZombieNote2_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIENOTE2\\NOATLAS\\ZOMBIENOTE2.PTX": load_rgba("ZOMBIENOTE2.png", (550, 343)),
        },
        "DelayLoad_ZombieNote3_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIENOTE3\\NOATLAS\\ZOMBIENOTE3.PTX": load_rgba("ZOMBIENOTE3.png", (574, 361)),
        },
        "DelayLoad_ZombieNote4_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIENOTE4\\NOATLAS\\ZOMBIENOTE4.PTX": load_rgba("ZOMBIENOTE4.png", (575, 356)),
        },
        "DelayLoad_ZombieFinalNote_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIEFINALNOTE\\NOATLAS\\ZOMBIEFINALNOTE.PTX": load_rgba("ZOMBIEFINALNOTE.png", (546, 321)),
        },
        "DelayLoad_ZombieNoteHelp_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_ZOMBIENOTEHELP\\NOATLAS\\ZOMBIENOTEHELP.PTX": load_rgba("ZOMBIENOTEHELP.png", (529, 323)),
        },
        "DelayLoad_Credits_600_ENUS": {
            "LOCALES\\EN-US\\IMAGES\\600\\DELAYLOAD_CREDITS\\NOATLAS\\CREDITS_ZOMBIENOTE.PTX": load_rgba("CREDITS_ZOMBIENOTE.png", (537, 359)),
        },
    }


def sign_apk(unsigned_apk: str, final_apk: str) -> tuple[int, str]:
    sign_dir = os.path.join(WORK_DIR, "sign_tmp")
    shutil.rmtree(sign_dir, ignore_errors=True)
    os.makedirs(sign_dir, exist_ok=True)
    cmd = [
        JAVA_EXE, "-jar", UBER_SIGNER,
        "-a", unsigned_apk,
        "--ks", KEYSTORE,
        "--ksAlias", KS_ALIAS,
        "--ksPass", KS_PASS,
        "--ksKeyPass", KS_PASS,
        "--skipZipAlign",
        "-o", sign_dir,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Signing failed:\n{res.stdout}\n{res.stderr}")
    signed = [f for f in os.listdir(sign_dir) if f.endswith(".apk")]
    if not signed:
        raise RuntimeError(f"No signed APK found in {sign_dir}")
    os.makedirs(os.path.dirname(final_apk), exist_ok=True)
    shutil.move(os.path.join(sign_dir, signed[0]), final_apk)
    h = hashlib.sha256()
    with open(final_apk, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    sz = os.path.getsize(final_apk)
    digest = h.hexdigest()
    print(f"  [Signed] {os.path.basename(final_apk)} | {sz:,} bytes ({sz/1048576:.2f} MiB) | SHA-256: {digest}")
    return sz, digest


def build_edition(lang: str, build_id: str) -> tuple[str, int, str]:
    import zipfile
    with zipfile.ZipFile(SRC_APK, "r") as zf:
        orig_manifest = zf.read("AndroidManifest.xml")

    en_items = parse_lawnstrings_ordered(os.path.join(EXTRACTED_STRINGS, "LAWNSTRINGS_EN.TXT"))
    unsigned_apk = os.path.join(WORK_DIR, f"unsigned_{lang}.apk")

    if lang == "cn":
        print("\n=== Building CN-Raw Edition ===")
        manifest = patch_manifest_label(orig_manifest, "植物大战僵尸 · 精华版")
        repack_apk(SRC_APK, unsigned_apk, {"AndroidManifest.xml": manifest})
        final_apk = os.path.join(OUTPUT_DIR, f"PvZ-Ultimate-{GAME_VERSION}-CN-Raw-{build_id}.apk")
        sz, digest = sign_apk(unsigned_apk, final_apk)
        return final_apk, sz, digest

    if lang == "en":
        print("\n=== Building EN Edition ===")
        en_bytes = build_polished_en_bytes(en_items)
        dst_rsb = os.path.join(WORK_DIR, "main_en.rsb")
        stats = patch_rsb(SRC_RSB, dst_rsb, p0_patches={"ResidentFileGroup": {"LAWNSTRINGS_EN.TXT": en_bytes}})
        print("  RSB patched:", stats)
        repack_apk(SRC_APK, unsigned_apk, {"assets/main.rsb": open(dst_rsb, "rb").read()})
        final_apk = os.path.join(OUTPUT_DIR, f"PvZ-Ultimate-{GAME_VERSION}-EN-{build_id}.apk")
        sz, digest = sign_apk(unsigned_apk, final_apk)
        return final_apk, sz, digest

    if lang == "vi":
        print("\n=== Building VI Edition ===")
        vi_map = load_vi_translations()
        vi_items = validate_vi_translations(en_items, vi_map)
        vi_bytes = serialize_lawnstrings(vi_items)
        # Save compiled LAWNSTRINGS_VI.TXT for repo archival
        with open(os.path.join(TRANSLATIONS_DIR, "LAWNSTRINGS_VI.TXT"), "wb") as f:
            f.write(vi_bytes)

        p0_patches: dict[str, dict[str, bytes]] = {
            "ResidentFileGroup": {
                "LAWNSTRINGS_EN.TXT": vi_bytes,
                "LAWNSTRINGS_ZH_CN.TXT": vi_bytes,
                "LAWNSTRINGS_ZH_TW.TXT": vi_bytes,
                "LAWNSTRINGS_ES.TXT": vi_bytes,
            }
        }
        p0_patches.update(make_font_patches("en-us", "ENUS"))
        p0_patches.update(make_font_patches("zh-cn", "ZHCN"))
        p1_patches = make_vi_p1_patches()

        dst_rsb = os.path.join(WORK_DIR, "main_vi.rsb")
        stats = patch_rsb(SRC_RSB, dst_rsb, p0_patches=p0_patches, p1_patches=p1_patches)
        print("  RSB patched:", len(stats), "RSG groups")

        manifest = patch_manifest_label(orig_manifest, "PvZ Tinh Hoa")
        additions = {}
        if os.path.exists(NOTO_LICENSE):
            additions["assets/licenses/NotoSans-OFL.txt"] = open(NOTO_LICENSE, "rb").read()
        repack_apk(
            SRC_APK,
            unsigned_apk,
            {"assets/main.rsb": open(dst_rsb, "rb").read(), "AndroidManifest.xml": manifest},
            additions=additions,
        )
        final_apk = os.path.join(OUTPUT_DIR, f"PvZ-Ultimate-{GAME_VERSION}-VI-{build_id}.apk")
        sz, digest = sign_apk(unsigned_apk, final_apk)
        return final_apk, sz, digest

    raise ValueError(f"Unknown edition: {lang}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-id", default="B.0.1")
    ap.add_argument("--editions", nargs="+", default=["cn", "en", "vi"], choices=["cn", "en", "vi"])
    args = ap.parse_args()

    results = {}
    for lang in args.editions:
        path, sz, digest = build_edition(lang, args.build_id)
        results[lang] = {"file": os.path.basename(path), "size": sz, "sha256": digest}

    summary_path = os.path.join(OUTPUT_DIR, f"checksums-{GAME_VERSION}-{args.build_id}.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n=== BUILD COMPLETE ===")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
