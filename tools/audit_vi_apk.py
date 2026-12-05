"""Audit the signed multilingual APK, extracting the actual resident table and textures."""
import argparse
from hashlib import file_digest, sha256
from pathlib import Path
import re
import shutil
import struct
import tempfile
import zipfile

from build_ultimate import (
    EXTRACTED_STRINGS, OUTPUT_DIR, WORK_DIR,
    load_vi_translations, make_font_patches, make_vi_p1_patches,
    parse_lawnstrings_ordered, serialize_lawnstrings, validate_vi_translations,
)
from build_vi_atlases import read_es_image_layout
from rsb_patcher import _read_rsb_metadata, parse_rsg_trie, verify_rsb, zstd

EN_AND_ES_IDS = re.compile(
    r"LEVEL_NAME_(?:TIEBA|ADVENTURE(?:_TV|_OTHER)?|JAVA)_\d+(?:_\d+)?"
)
SHARED_LABELS = {
    "BUTTON_OK", "DIALOG_BUTTON_OK", "ZOMBATAR_SAVE_BUTTON", "ZOMBIE", "ZOMBIE_YETI",
    "CREDITS_GAMENAME", "CREDITS_ROLES1", "CREDITS_NAMES1", "MAIN_MENU_BUTTON_ZOMBATAR",
    "HEROPLANT_NAME_12", "JAPANESE_SAKURA_TREE", "NEW_OPTIONS_DANCER_MJ",
    "NEW_OPTIONS_DANCER_DISCO", "NEW_OPTIONS_FORMAT_MESSAGEPACK", "NEW_OPTIONS_FORMAT_JSON",
    "ONLINE_LEVEL_DESC_ID", "LEVEL_OVERRIDE_PROJECTILE_LINKAGETACO",
    "BUG_SPRAY_MULTIPLIED_X", "CHOCOLATE_MULTIPLIED_X", "TREE_FOOD_MULTIPLIED_X",
}
PLACEHOLDERS = re.compile(r"\{[^{}\n]+\}|%(?:\d+\$)?[-+#0-9.]*[a-zA-Z%]|</?[A-Za-z][^<>\n]*>")
FOREIGN_WORDS = re.compile(
    r"[¿¡ñÑ]|\b(?:español|ajustes|opciones|minijuegos|bienvenido|siguiente|"
    r"logros|asalto final|home run|beta testers|mini.game)\b", re.I
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_packet(files, meta, wanted_parts):
    _, name, offset, _, _ = meta
    files.seek(offset)
    head = files.read(0x50)
    flags = struct.unpack_from("<I", head, 0x10)[0]
    trie_length, trie_offset = struct.unpack_from("<II", head, 0x48)
    files.seek(offset + trie_offset)
    entries = parse_rsg_trie(files.read(trie_length))
    result = {}
    for part in wanted_parts:
        start, compressed, length = struct.unpack_from("<III", head, (0x18, 0x28)[part])
        files.seek(offset + start)
        packed = files.read(compressed)
        data = zstd.decompress(packed) if flags & (2 >> part) else packed
        require(len(data) == length, f"{name}: p{part} size mismatch")
        for path, kind, begin, size, *_ in entries:
            if kind == part:
                require(begin + size <= length, f"{name}: {path} extends outside p{part}")
                result[path] = data[begin:begin + size]
    return result


def unpack_rsb(apk, output):
    with zipfile.ZipFile(apk) as bundle, bundle.open("assets/main.rsb") as source:
        with output.open("wb") as extracted:
            shutil.copyfileobj(source, extracted)


def normalize(text):
    return " ".join(PLACEHOLDERS.sub("", text).lstrip("^").casefold().split())


def check_text(raw_es, baseline, work):
    en = parse_lawnstrings_ordered(str(Path(EXTRACTED_STRINGS) / "LAWNSTRINGS_EN.TXT"))
    es = dict(parse_lawnstrings_ordered(str(Path(EXTRACTED_STRINGS) / "LAWNSTRINGS_ES.TXT")))
    expected = load_vi_translations()
    expected.update({
        "NEW_OPTIONS_LANGUAGE_ENGLISH": "Tiếng Anh",
        "NEW_OPTIONS_LANGUAGE_CHINESE": "Tiếng Trung (Giản thể)",
        "NEW_OPTIONS_LANGUAGE_TRADITIONAL_CHINESE": "Tiếng Trung (Phồn thể)",
    })
    validated = validate_vi_translations(en, expected)
    require(raw_es == serialize_lawnstrings(validated), "Packed VI table differs from the audited translation")
    packed_path = work / "LAWNSTRINGS_ES.TXT"
    packed_path.write_bytes(raw_es)
    packed = parse_lawnstrings_ordered(str(packed_path))
    require(len(packed) == len(dict(packed)) == len(en) == 3116, "Missing or duplicate table keys")
    baseline_path = work / "baseline.txt"
    baseline_path.write_bytes(baseline)
    before = dict(parse_lawnstrings_ordered(str(baseline_path)))
    english = dict(en)
    english_bodies = {normalize(value) for value in english.values()}
    spanish_phrases = {normalize(value) for value in es.values()} - english_bodies
    spanish_phrases = {phrase for phrase in spanish_phrases if len(phrase.split()) >= 3}
    matches = []
    for key, value in packed:
        body = normalize(value)
        if not any(letter.isalpha() for letter in body) or key in SHARED_LABELS or EN_AND_ES_IDS.fullmatch(key):
            continue
        if (body in {normalize(english[key]), normalize(es.get(key, ""))}
                or body in spanish_phrases or FOREIGN_WORDS.search(body)):
            matches.append(key)
    require(not matches, f"Unreviewed Spanish or English matches: {matches}")
    print(f"PASS packed VI table: {len(packed)} ordered keys, "
          f"{sum(before[key] != text for key, text in packed)} changed values, 0 unreviewed ES/EN matches")


def audit(apk, prior):
    with prior.open("rb") as archived:
        digest = file_digest(archived, "sha256").hexdigest()
    require(digest == "a218f80731f8566d1293ea6ce53ea4083401e1282dd443eef2825a4a1c7bff20", "B.0.3 archive digest differs")

    with zipfile.ZipFile(apk) as rebuilt, zipfile.ZipFile(prior) as old:
        failed_crc = rebuilt.testzip()
        require(failed_crc is None, f"APK CRC failure: {failed_crc}")
        def content(z):
            return {entry.filename: (entry.CRC, entry.file_size, entry.compress_type)
                    for entry in z.infolist() if entry.filename != "assets/main.rsb"
                    and not entry.filename.startswith("META-INF/")}
        require(content(rebuilt) == content(old), "Non-RSB ZIP payloads differ")
        require(len(rebuilt.infolist()) == len(set(rebuilt.namelist())), "APK contains duplicate entries")
        print("PASS APK ZIP CRCs and unchanged non-RSB payloads, including native executable and manifest")

    with tempfile.TemporaryDirectory(prefix="audit_", dir=WORK_DIR) as tmp:
        work = Path(tmp)
        new_rsb, old_rsb = work / "new.rsb", work / "old.rsb"
        unpack_rsb(apk, new_rsb)
        unpack_rsb(prior, old_rsb)
        textures = make_vi_p1_patches(use_eses=True)
        fonts = make_font_patches("es-es", "ESES")
        changed_groups = textures.keys() | {"ResidentFileGroup"}
        verify_rsb(str(old_rsb), str(new_rsb), changed_groups)
        print("PASS RSB structure and byte-exact non-VI RSGs")

        with new_rsb.open("rb") as new, old_rsb.open("rb") as old:
            _, groups = _read_rsb_metadata(new)
            _, old_groups = _read_rsb_metadata(old)
            meta = {group[1]: group for group in groups}
            old_meta = {group[1]: group for group in old_groups}
            table_group = "ResidentFileGroup"
            es_path = "LAWNSTRINGS_ES.TXT"
            new_resident = read_packet(new, meta[table_group], (0,))
            old_resident = read_packet(old, old_meta[table_group], (0,))
            check_text(new_resident.pop(es_path), old_resident.pop(es_path), work)
            require(new_resident == old_resident, "Other resident resources differ")

            inventory = list(read_es_image_layout(new_rsb))
            require({name for name, _, _ in inventory} == textures.keys(), "Unexpected or omitted VI texture group")
            require({name for name in meta if name.endswith("_ESES")} == textures.keys() | fonts.keys(),
                    "Unreviewed Spanish locale packet")
            sprite_count = 0
            for name, paths, sprites in inventory:
                packed = read_packet(new, meta[name], (1,))
                require(paths.keys() == packed.keys() == textures[name].keys(), f"Unreviewed image path in {name}")
                for path, expected in textures[name].items():
                    require(sha256(packed[path]).digest() == sha256(expected).digest(), f"VI image differs: {path}")
                sprite_count += sum(map(len, sprites.values()))
            for name, expected in fonts.items():
                require(read_packet(new, meta[name], (0,)) == expected, f"VI font differs: {name}")
            print(f"PASS {len(textures)} VI image groups, {sum(map(len, textures.values()))} PTX paths, "
                  f"{sprite_count} atlas sprites, and {sum(map(len, fonts.values()))} font paths")
            print("PASS unchanged EN/ZH-CN/ZH-TW text and assets")


def main():
    output = Path(OUTPUT_DIR)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--baseline", type=Path, default=output / "PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.3.apk")
    args = parser.parse_args()
    audit(args.apk, args.baseline)


if __name__ == "__main__":
    main()
