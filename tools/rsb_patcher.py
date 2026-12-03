"""PopCap RSB v3 (PvZ Ultimate / WindEngine) non-destructive RSG patcher.

Supports:
- Replacing any part0 (p0) files inside any RSG group (e.g., LawnStrings_*.txt, *.TTF fonts),
  recompressing p0 with Zstandard (zstd), and updating the RSG file-list trie offsets/lengths.
- Replacing any part1 (p1) PTX textures inside any RSG group using uncompressed RGBA8888 (flags=2)
  when requested.
- Updating RSB header RSG info entries (offsets, lengths, p0/p1 sizes) and AutoPool sizes cleanly
  while preserving all untouched RSG groups byte-for-byte.
"""
from __future__ import annotations

import os
import struct
from typing import BinaryIO, Collection

from compression import zstd


def align4k(n: int) -> int:
    return (n + 4095) & ~4095


def parse_rsg_trie(buf: bytes) -> list[tuple[str, int, int, int, int, int]]:
    """Return list of (path, ftype, foff, flen, trie_meta_offset, ptx_idx)."""
    out = []
    stack = [(0, "")]
    while stack:
        idx, cur = stack.pop()
        while True:
            val = struct.unpack_from("<I", buf, idx * 4)[0]
            ch = val & 0xFF
            jmp = val >> 8
            if jmp != 0:
                stack.append((jmp, cur))
            if ch == 0:
                meta_off = (idx + 1) * 4
                ftype, foff, flen = struct.unpack_from("<III", buf, meta_off)
                ptx_idx = struct.unpack_from("<I", buf, meta_off + 12)[0] if ftype == 1 else -1
                out.append((cur, ftype, foff, flen, meta_off, ptx_idx))
                break
            cur += chr(ch)
            idx += 1
    return out


def rebuild_rsg_p0(
    rsg_bytes: bytes,
    p0_replacements: dict[str, bytes],
    zstd_level: int = 3,
) -> bytes:
    """Rebuild an RSG packet with replaced p0 files (matched case-insensitively by RSG path)."""
    rep_upper = {k.upper().replace("/", "\\"): v for k, v in p0_replacements.items()}
    flags, hdr_len, p0_off, p0_zlen, p0_ulen, _, p1_off, p1_zlen, p1_ulen = struct.unpack_from(
        "<9I", rsg_bytes, 0x10
    )
    fl_len, fl_off = struct.unpack_from("<II", rsg_bytes, 0x48)

    header_buf = bytearray(rsg_bytes[:hdr_len])
    fl_buf = bytearray(rsg_bytes[fl_off : fl_off + fl_len])
    entries = parse_rsg_trie(fl_buf)
    entry_paths = {path.upper().replace("/", "\\") for path, ftype, *_ in entries if ftype == 0}
    unmatched = rep_upper.keys() - entry_paths
    if unmatched:
        raise RuntimeError(f"Unmatched p0 replacement paths: {', '.join(sorted(unmatched))}")

    # Decompress existing p0
    if p0_zlen > 0:
        if flags & 2:
            old_p0 = zstd.decompress(rsg_bytes[p0_off : p0_off + p0_zlen])
        else:
            old_p0 = rsg_bytes[p0_off : p0_off + p0_zlen]
    else:
        old_p0 = b""

    p1_raw = rsg_bytes[p1_off : p1_off + p1_zlen] if p1_zlen > 0 else b""

    # Rebuild p0 preserving shared-offset deduplication where untouched, and assigning new offsets
    new_p0 = bytearray()
    # Map (old_off, old_len) -> new_off for untouched shared blobs (e.g. duplicate TTF fonts)
    shared_map: dict[tuple[int, int], int] = {}
    # Also deduplicate identical replacement payloads by sha/bytes
    rep_dedup: dict[bytes, int] = {}

    for path, ftype, foff, flen, meta_off, _ in entries:
        if ftype != 0:
            continue
        key = path.upper().replace("/", "\\")
        if key in rep_upper:
            payload = rep_upper[key]
            if payload in rep_dedup:
                new_off = rep_dedup[payload]
            else:
                new_off = len(new_p0)
                new_p0.extend(payload)
                pad = align4k(len(new_p0)) - len(new_p0)
                if pad:
                    new_p0.extend(b"\x00" * pad)
                rep_dedup[payload] = new_off
            struct.pack_into("<II", fl_buf, meta_off + 4, new_off, len(payload))
        else:
            sig = (foff, flen)
            if sig in shared_map:
                new_off = shared_map[sig]
            else:
                payload = old_p0[foff : foff + flen]
                new_off = len(new_p0)
                new_p0.extend(payload)
                pad = align4k(len(new_p0)) - len(new_p0)
                if pad:
                    new_p0.extend(b"\x00" * pad)
                shared_map[sig] = new_off
            struct.pack_into("<II", fl_buf, meta_off + 4, new_off, flen)

    # Write updated file list back into header
    header_buf[fl_off : fl_off + fl_len] = fl_buf

    new_p0_ulen = len(new_p0)
    if flags & 2:
        new_p0_comp = zstd.compress(bytes(new_p0), level=zstd_level)
    else:
        new_p0_comp = bytes(new_p0)
    new_p0_zlen = len(new_p0_comp)

    new_p0_off = hdr_len
    new_p1_off = align4k(new_p0_off + new_p0_zlen)

    # Update RSG header fields at 0x10..0x34
    struct.pack_into(
        "<9I",
        header_buf,
        0x10,
        flags,
        hdr_len,
        new_p0_off,
        new_p0_zlen,
        new_p0_ulen,
        new_p0_ulen,  # p0_ulen2
        new_p1_off,
        p1_zlen,
        p1_ulen,
    )

    out = bytearray(header_buf)
    out.extend(new_p0_comp)
    pad = new_p1_off - len(out)
    if pad > 0:
        out.extend(b"\x00" * pad)
    if p1_raw:
        out.extend(p1_raw)
        end_pad = align4k(len(out)) - len(out)
        if end_pad > 0:
            out.extend(b"\x00" * end_pad)
    return bytes(out)


def rebuild_rsg_p1_uncompressed(
    rsg_bytes: bytes,
    p1_replacements: dict[str, bytes],
) -> bytes:
    """Rebuild an RSG packet replacing ALL p1 textures as uncompressed raw RGBA8888 (flags &= ~1).

    p1_replacements maps RSG path (case-insensitive) -> raw RGBA8888 bytes of exact same size.
    NOTE: All p1 entries in this RSG must be provided in p1_replacements since original p1 may be encrypted.
    """
    rep_upper = {k.upper().replace("/", "\\"): v for k, v in p1_replacements.items()}
    flags, hdr_len, p0_off, p0_zlen, p0_ulen, p0_ulen2, p1_off, p1_zlen, p1_ulen = struct.unpack_from(
        "<9I", rsg_bytes, 0x10
    )
    fl_len, fl_off = struct.unpack_from("<II", rsg_bytes, 0x48)

    header_buf = bytearray(rsg_bytes[:hdr_len])
    fl_buf = bytearray(rsg_bytes[fl_off : fl_off + fl_len])
    entries = parse_rsg_trie(fl_buf)
    entry_paths = {path.upper().replace("/", "\\") for path, ftype, *_ in entries if ftype == 1}
    unmatched = rep_upper.keys() - entry_paths
    if unmatched:
        raise RuntimeError(f"Unmatched p1 replacement paths: {', '.join(sorted(unmatched))}")

    p0_raw = rsg_bytes[p0_off : p0_off + p0_zlen] if p0_zlen > 0 else b""
    new_p1 = bytearray()

    for path, ftype, foff, flen, meta_off, _ in entries:
        if ftype != 1:
            continue
        key = path.upper().replace("/", "\\")
        if key not in rep_upper:
            raise KeyError(f"Missing p1 replacement for {path}")
        payload = rep_upper[key]
        new_off = len(new_p1)
        new_p1.extend(payload)
        pad = align4k(len(new_p1)) - len(new_p1)
        if pad:
            new_p1.extend(b"\x00" * pad)
        struct.pack_into("<II", fl_buf, meta_off + 4, new_off, len(payload))

    header_buf[fl_off : fl_off + fl_len] = fl_buf
    # Zero out per-row filter table in RSG header tail so unfiltered RGBA8888 renders pixel-perfect
    tail_start = fl_off + fl_len
    if tail_start < hdr_len:
        header_buf[tail_start:hdr_len] = b"\x00" * (hdr_len - tail_start)
    new_flags = flags & ~1  # Clear bit 0 => part1 is uncompressed!
    new_p1_off = align4k(hdr_len + p0_zlen)
    new_p1_len = len(new_p1)

    struct.pack_into(
        "<9I",
        header_buf,
        0x10,
        new_flags,
        hdr_len,
        hdr_len,
        p0_zlen,
        p0_ulen,
        p0_ulen2,
        new_p1_off,
        new_p1_len,
        new_p1_len,
    )

    out = bytearray(header_buf)
    if p0_raw:
        out.extend(p0_raw)
    pad = new_p1_off - len(out)
    if pad > 0:
        out.extend(b"\x00" * pad)
    out.extend(new_p1)
    end_pad = align4k(len(out)) - len(out)
    if end_pad > 0:
        out.extend(b"\x00" * end_pad)
    return bytes(out)


def _read_rsb_metadata(fin: BinaryIO) -> tuple[bytearray, list[tuple[int, str, int, int, int]]]:
    header_size = struct.unpack_from("<I", fin.read(16), 0x0C)[0]
    fin.seek(0)
    hdr = bytearray(fin.read(header_size))
    rsg_num, rsg_info_off, rsg_info_len = struct.unpack_from("<III", hdr, 0x28)
    rsg_meta = []
    for i in range(rsg_num):
        off = rsg_info_off + i * rsg_info_len
        name = hdr[off : off + 128].split(b"\x00", 1)[0].decode("utf-8", "replace")
        rsg_off, rsg_len, pool_idx = struct.unpack_from("<III", hdr, off + 128)
        rsg_meta.append((off, name, rsg_off, rsg_len, pool_idx))
    return hdr, rsg_meta


def copy_rsg_p1_from(dst_rsg: bytes, src_rsg: bytes) -> bytes:
    """Copy raw p1 payload + header tail + p1 metadata from src_rsg into dst_rsg (preserving dst_rsg trie)."""
    d_flags, d_hl, d_p0o, d_p0z, d_p0u, d_p0u2, d_p1o, d_p1z, d_p1u = struct.unpack_from("<9I", dst_rsg, 0x10)
    s_flags, s_hl, s_p0o, s_p0z, s_p0u, s_p0u2, s_p1o, s_p1z, s_p1u = struct.unpack_from("<9I", src_rsg, 0x10)
    d_fl_len, d_fl_off = struct.unpack_from("<II", dst_rsg, 0x48)
    s_fl_len, s_fl_off = struct.unpack_from("<II", src_rsg, 0x48)
    if (d_hl, d_fl_off, d_fl_len, d_p0z, s_p0z, d_p1u) != (s_hl, s_fl_off, s_fl_len, 0, 0, s_p1u):
        raise RuntimeError(
            f"Incompatible RSG layout for p1 copy: dst={(d_hl, d_fl_off, d_fl_len, d_p0z, d_p1u)} "
            f"vs src={(s_hl, s_fl_off, s_fl_len, s_p0z, s_p1u)}"
        )
    header_buf = bytearray(dst_rsg[:d_hl])
    tail_start = d_fl_off + d_fl_len
    if tail_start < d_hl:
        header_buf[tail_start:d_hl] = src_rsg[tail_start:s_hl]
    struct.pack_into(
        "<9I",
        header_buf,
        0x10,
        s_flags,
        d_hl,
        d_hl,
        0,
        0,
        0,
        s_p1o,
        s_p1z,
        s_p1u,
    )
    out = bytearray(header_buf)
    pad = s_p1o - len(out)
    if pad > 0:
        out.extend(b"\x00" * pad)
    out.extend(src_rsg[s_p1o : s_p1o + s_p1z])
    end_pad = align4k(len(out)) - len(out)
    if end_pad > 0:
        out.extend(b"\x00" * end_pad)
    return bytes(out)


def patch_rsb(
    src_rsb: str,
    dst_rsb: str,
    p0_patches: dict[str, dict[str, bytes]] | None = None,
    p1_patches: dict[str, dict[str, bytes]] | None = None,
    p1_copies: dict[str, str] | None = None,
    zstd_level: int = 3,
) -> dict[str, tuple[int, int]]:
    """Patch specified RSG groups inside src_rsb and write clean dst_rsb.

    Returns dict of patched_rsg_name -> (old_len, new_len).
    """
    p0_patches = p0_patches or {}
    p1_patches = p1_patches or {}
    p1_copies = p1_copies or {}
    stats: dict[str, tuple[int, int]] = {}

    with open(src_rsb, "rb") as fin:
        hdr, rsg_meta = _read_rsb_metadata(fin)
        _, ap_info_off, ap_info_len = struct.unpack_from("<III", hdr, 0x48)
        rsg_lookup = {name: (old_off, old_len) for _, name, old_off, old_len, _ in rsg_meta}
        requested = p0_patches.keys() | p1_patches.keys() | p1_copies.keys() | set(p1_copies.values())
        unmatched = requested - rsg_lookup.keys()
        if unmatched:
            raise RuntimeError(f"Unmatched RSG groups: {', '.join(sorted(unmatched))}")

        # Stream-write header placeholder then each RSG in original order
        os.makedirs(os.path.dirname(os.path.abspath(dst_rsb)), exist_ok=True)
        with open(dst_rsb, "wb") as fout:
            fout.write(hdr)
            cur_off = len(hdr)

            for info_off, name, old_off, old_len, pool_idx in rsg_meta:
                assert cur_off % 4096 == 0, f"Unaligned RSG offset {cur_off}"
                fin.seek(old_off)
                rsg_data = fin.read(old_len)

                modified = False
                if name in p0_patches:
                    rsg_data = rebuild_rsg_p0(rsg_data, p0_patches[name], zstd_level=zstd_level)
                    modified = True
                if name in p1_copies:
                    s_off, s_len = rsg_lookup[p1_copies[name]]
                    fin.seek(s_off)
                    src_rsg_data = fin.read(s_len)
                    rsg_data = copy_rsg_p1_from(rsg_data, src_rsg_data)
                    modified = True
                if name in p1_patches:
                    rsg_data = rebuild_rsg_p1_uncompressed(rsg_data, p1_patches[name])
                    modified = True

                new_len = len(rsg_data)
                if modified:
                    stats[name] = (old_len, new_len)

                fout.write(rsg_data)

                # Update RSG info entry in RSB header
                # Bytes 128..140: rsg_off, rsg_len, pool_idx
                # Bytes 140..196: copy of 14 uint32s from rsg_data[0x10..0x48]
                struct.pack_into("<III", hdr, info_off + 128, cur_off, new_len, pool_idx)
                hdr[info_off + 140 : info_off + 196] = rsg_data[0x10:0x48]

                # Update AutoPool entry (part0_size = hdr_len + p0_ulen, part1_size = p1_ulen)
                r_hdr_len = struct.unpack_from("<I", rsg_data, 0x14)[0]
                r_p0_ulen = struct.unpack_from("<I", rsg_data, 0x20)[0]
                r_p1_ulen = struct.unpack_from("<I", rsg_data, 0x30)[0]
                ap_off = ap_info_off + pool_idx * ap_info_len
                struct.pack_into("<II", hdr, ap_off + 128, r_hdr_len + r_p0_ulen, r_p1_ulen)

                cur_off += new_len

            # Write updated RSB header back at offset 0
            fout.seek(0)
            fout.write(hdr)

    return stats


def verify_rsb(src_rsb: str, dst_rsb: str, touched_groups: Collection[str]) -> None:
    """Check destination RSG offsets, mirrored headers, AutoPools and untouched packets."""
    with open(src_rsb, "rb") as src, open(dst_rsb, "rb") as dst:
        _, src_meta = _read_rsb_metadata(src)
        hdr, dst_meta = _read_rsb_metadata(dst)
        ap_num, ap_info_off, ap_info_len = struct.unpack_from("<III", hdr, 0x48)
        dst_size = os.fstat(dst.fileno()).st_size
        if len(src_meta) != len(dst_meta):
            raise RuntimeError("Destination RSB group count differs from source")

        for src_entry, dst_entry in zip(src_meta, dst_meta):
            _, src_name, src_off, src_len, _ = src_entry
            info_off, name, rsg_off, rsg_len, pool_idx = dst_entry
            if name != src_name:
                raise RuntimeError(f"Expected RSG group {src_name}, found {name}")
            if rsg_off % 4096 or rsg_len % 4096:
                raise RuntimeError(f"{name}: RSG offset or length is not 4 KiB aligned")
            if rsg_off < len(hdr) or rsg_len < 0x48 or rsg_off + rsg_len > dst_size:
                raise RuntimeError(f"{name}: RSG extends outside the packet area")
            dst.seek(rsg_off)
            rsg_header = dst.read(0x48)
            if hdr[info_off + 140 : info_off + 196] != rsg_header[0x10:0x48]:
                raise RuntimeError(f"{name}: RSG header mirror differs from packet header")

            hdr_len, p0_ulen, p1_ulen = (
                struct.unpack_from("<I", rsg_header, offset)[0] for offset in (0x14, 0x20, 0x30)
            )
            ap_off = ap_info_off + pool_idx * ap_info_len
            if pool_idx >= ap_num or ap_off + 136 > len(hdr):
                raise RuntimeError(f"{name}: invalid AutoPool index {pool_idx}")
            if struct.unpack_from("<II", hdr, ap_off + 128) != (hdr_len + p0_ulen, p1_ulen):
                raise RuntimeError(f"{name}: AutoPool sizes differ from packet sizes")

            if name not in touched_groups:
                src.seek(src_off)
                dst.seek(rsg_off)
                if src_len != rsg_len or src.read(src_len) != dst.read(rsg_len):
                    raise RuntimeError(f"{name}: untouched RSG differs from source")
