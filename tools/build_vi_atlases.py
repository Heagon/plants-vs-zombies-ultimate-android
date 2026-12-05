"""Lay out the Vietnamese replacement sprites using the 2.4.3 Android RSB manifest."""
from pathlib import Path
import struct

from PIL import Image

from rsb_patcher import _read_rsb_metadata, parse_rsg_trie

ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = ROOT / "translations" / "vi-vn" / "images" / "600"


def read_es_image_layout(rsb):
    with rsb.open("rb") as source:
        header, packets = _read_rsb_metadata(source)
        groups_at, records_at, strings_at = struct.unpack_from("<3I", header, 0x60)
        _, table_at, stride = struct.unpack_from("<3I", header, 0x54)

        def string(offset):
            start = strings_at + offset
            return header[start:header.index(0, start)].decode("utf-8")

        for info_at, group, packet_at, _, _ in packets:
            if not group.endswith("_ESES"):
                continue
            count, first = struct.unpack_from("<II", header, info_at + 196)
            if not count:
                continue
            source.seek(packet_at + 0x48)
            trie_size, trie_offset = struct.unpack("<II", source.read(8))
            source.seek(packet_at + trie_offset)
            textures = {}
            for path, kind, _, length, _, index in parse_rsg_trie(source.read(trie_size)):
                if kind == 1:
                    size = struct.unpack_from("<II", header, table_at + (first + index) * stride)
                    if index >= count or size[0] * size[1] * 4 != length:
                        raise ValueError(f"Unexpected texture layout for {path}")
                    textures[path] = size

            encoded = header.index(b"\0" + group.encode() + b"\0", strings_at) + 1 - strings_at
            subgroup = header.index(struct.pack("<4sI", b"SESE", encoded), groups_at, records_at)
            resource_count = struct.unpack_from("<I", header, subgroup + 8)[0]
            indices = struct.unpack_from(f"<{resource_count}I", header, subgroup + 12)
            sprites = {}
            for offset in indices:
                base = records_at + offset
                key, path = map(string, struct.unpack_from("<II", header, base + 16))
                _, kind = struct.unpack_from("<HH", header, base + 28)
                if kind == 3:
                    rect = struct.unpack_from("<4H", header, base + 36)
                    parent = string(struct.unpack_from("<I", header, base + 48)[0])
                    sprites.setdefault(parent, []).append((path, rect))
                elif path.startswith("atlases\\"):
                    sprites.setdefault(key.split("|", 1)[0], [])
            yield group, textures, sprites


def make_es_image_patches(rsb):
    replacements = {}
    for group, textures, sprites in read_es_image_layout(rsb):
        if not sprites:
            continue  # The existing NoAtlas note and logo generator supplies these.
        if len(sprites) != 1:
            raise ValueError(f"Expected one texture atlas in {group}")
        packed = {}
        for path, size in textures.items():
            if path.startswith("ATLASES\\"):
                rects = next(iter(sprites.values()))
                atlas = Image.new("RGBA", size)
                for sprite_path, (x, y, w, h) in rects:
                    relative = sprite_path.split("\\", 4)[-1].replace("\\", "/")
                    with Image.open(IMAGE_DIR / (relative + ".png")) as sprite:
                        if sprite.size != (w, h) or not (0 <= x < x + w <= size[0] and 0 <= y < y + h <= size[1]):
                            raise ValueError(f"Invalid atlas rectangle for {sprite_path}")
                        atlas.paste(sprite.convert("RGBA"), (x, y))
                packed[path] = atlas.tobytes()
            else:
                relative = path.split("\\", 4)[-1].replace("\\", "/").lower()
                png = IMAGE_DIR / (relative.removesuffix(".ptx") + ".png")
                with Image.open(png) as sprite:
                    if sprite.size != size:
                        raise ValueError(f"Invalid standalone texture size for {path}")
                    packed[path] = sprite.convert("RGBA").tobytes()
        replacements[group] = packed
    return replacements

