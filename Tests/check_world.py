"""Validate the actual BDW1 files used by Unity, without running Unity.

Run from any directory: python3 Tests/check_world.py
Validation failures exit non-zero even under python -O.
"""
import array
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
TYPES = {"i2": "h", "i1": "b", "u1": "B", "u2": "H", "u4": "I", "f4": "f"}
EXPECTED = dict(
    sp="i2", sn="i1", su="i2", sc="u1", si="u4",
    gp="i2", gn="i1", gi="u4",
    mp="i2", mn="i1", mu="i2", mc="u1", mi="u4",
    hg="u2", hf="i1", hk="u1",
    id="f4", cs="f4", cc="f4", cb="f4", ct="f4",
)
GRID = 1025
CELLS = 576
ZONE_RE = re.compile(r"-?\d+_-?\d+")
PART_RE = re.compile(r"world-part(0|[1-9]\d*)\.bytes")


class ValidationError(ValueError):
    """Invalid or incomplete world data."""


def require(condition, detail):
    if not condition:
        raise ValidationError(detail)


def read_zone_bytes(zone_path, legacy_dir):
    """Match the current split convention, never substitute another zone."""
    zone_path = Path(zone_path)
    full = zone_path / "world.bytes"
    parts = {}
    for part in zone_path.glob("world-part*.bytes"):
        match = PART_RE.fullmatch(part.name)
        require(match is not None, f"invalid part name {part.name}")
        require(part.is_file() and part.stat().st_size > 0, f"empty or invalid part {part.name}")
        parts[int(match[1])] = part
    require(not (full.exists() and parts), "ambiguous world.bytes and split files")

    def verify(data, source):
        checksum = zone_path / "world.sha256"
        if checksum.exists():
            expected = checksum.read_text().strip().lower()
            require(re.fullmatch(r"[a-f0-9]{64}", expected) is not None, "malformed world.sha256")
            require(hashlib.sha256(data).hexdigest() == expected, "world.sha256 mismatch")
        return data, source

    if full.exists():
        require(full.is_file() and full.stat().st_size > 0, "empty or invalid world.bytes")
        return verify(full.read_bytes(), full.name)
    if parts:
        indices = sorted(parts)
        require(indices == list(range(len(indices))),
                f"incomplete split files: found indices {indices}")
        return verify(b"".join(parts[i].read_bytes() for i in indices), "+".join(parts[i].name for i in indices))
    # Backwards compatibility only for the original north zone.
    require(zone_path.name == "0_1", "no world.bytes or split files")
    legacy_dir = Path(legacy_dir)
    require(all((legacy_dir / f"north{i}.bin").is_file() for i in range(4))
            and (legacy_dir / "sha256.txt").is_file(), "missing legacy north parts/hash")
    data = b"".join((legacy_dir / f"north{i}.bin").read_bytes() for i in range(4))
    require(hashlib.sha256(data).hexdigest() == (legacy_dir / "sha256.txt").read_text().strip().lower(),
            "legacy north SHA-256 mismatch")
    return verify(data, "legacy Northern/Binary")


def parse_world(data):
    raw = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    require(len(raw) >= 8 and raw[:4] == b"BDW1", "invalid magic/header")
    n = struct.unpack_from("<I", raw, 4)[0]
    base = (8 + n + 3) & ~3
    require(n > 0 and base <= len(raw), "header exceeds data length")
    meta = json.loads(raw[8:8+n])
    require(isinstance(meta, dict) and meta.get("v") == 1, "unsupported BDW1 version")
    require(meta.get("E") == 614.4, "zone size mismatch")
    arrays = meta["a"]
    require(isinstance(arrays, dict), "invalid array manifest")
    decoded = {}
    spans = []
    for key, entry in arrays.items():
        require(isinstance(entry, list) and len(entry) == 3, f"{key}: malformed descriptor")
        offset, count, kind = entry
        require(type(offset) is int and type(count) is int and offset >= 0 and count >= 0,
                f"{key}: invalid offset/count")
        require(kind in TYPES, f"{key}: unsupported type {kind}")
        require(key not in EXPECTED or kind == EXPECTED[key], f"{key}: wrong type {kind}")
        a = array.array(TYPES[kind])
        end = offset + count * a.itemsize
        require(base + end <= len(raw), f"{key}: array outside payload")
        if count:
            spans.append((offset, end, key))
        a.frombytes(raw[base + offset:base + end])
        if sys.byteorder != "little":
            a.byteswap()
        decoded[key] = a
    require(EXPECTED.keys() <= decoded.keys(), f"missing arrays: {sorted(EXPECTED.keys()-decoded.keys())}")
    spans.sort()
    for previous, current in zip(spans, spans[1:]):
        require(previous[1] <= current[0], f"overlapping arrays {previous[2]} / {current[2]}")
    return meta, decoded


def valid_range(start, count, limit, label, aligned=False):
    require(type(start) is int and type(count) is int and 0 <= start <= start + count <= limit,
            f"{label}: range {start}+{count} exceeds {limit}")
    if aligned:
        require(count % 3 == 0 and (count == 0 or start % 3 == 0), f"{label}: unaligned triangle range")


def validate_geometry(meta, a):
    for pos, norm, uv, color in (("sp", "sn", "su", "sc"), ("mp", "mn", "mu", "mc"), ("gp", "gn", None, None)):
        require(len(a[pos]) % 3 == 0, f"{pos}: partial vertex")
        vertices = len(a[pos]) // 3
        require(len(a[norm]) == vertices * 4, f"{norm}: channel length")
        if uv:
            require(len(a[uv]) == vertices * 2 and len(a[color]) == vertices * 4, f"{uv}/{color}: channel length")
    for k in ("hg", "hf", "hk"):
        require(len(a[k]) == GRID * GRID, f"{k}: invalid grid size")
    sp, si, gp, gi, mp, mi, cs, cc, cb, ct, inst = (a[k] for k in ("sp", "si", "gp", "gi", "mp", "mi", "cs", "cc", "cb", "ct", "id"))
    require(len(si) % 3 == len(gi) % 3 == len(mi) % 3 == 0, "partial triangle")
    nv = len(sp) // 3
    cells = meta["cells"]
    require(len(cells) == CELLS, "wrong cell count")
    ends = [c[0] for c in cells[1:]] + [nv]
    for i, (c, e) in enumerate(zip(cells, ends)):
        require(type(c[0]) is int and 0 <= c[0] <= e <= nv and len(c[4]) == 4, f"cell {i}: invalid vertex range")
        for s, k in c[4]:
            valid_range(s, k, len(si), f"cell {i}: town", True)
            if k:
                require(c[0] + max(si[s:s+k]) < e, f"cell {i}: town index crosses cell vertex range")
        s, k = c[5]
        valid_range(s, k, len(gi), f"cell {i}: ground", True)
        if k:
            require(max(gi[s:s+k]) < len(gp)//3, f"cell {i}: ground index")
    if mi:
        require(max(mi) < len(mp)//3, "model index")
    for values, width in ((cs, 7), (cc, 5), (cb, 7), (ct, 9), (inst, 11)):
        require(len(values) % width == 0 and all(map(math.isfinite, values)), "invalid collider/instance numbers")
    require(all(max(cs[i+5], cs[i+6]) > cs[i+4] for i in range(0, len(cs), 7)), "wall height")
    require(all(cc[i+4] > cc[i+3] and 0 < cc[i+2] < 1.5 for i in range(0, len(cc), 5)), "posts")
    require(all(min(cb[i+4:i+7]) > 0 for i in range(0, len(cb), 7)), "boxes")
    require(all(min(inst[i+4:i+7]) > 0 for i in range(0, len(inst), 11)), "model instance scale")

    for m in meta["models"]:
        valid_range(m["o"], m["n"], len(inst)//11, f"model {m['name']}: instances")
        for s, k in m["lod"]:
            valid_range(s, k, len(mi), f"model {m['name']}: LOD", True)
    for o in meta["objs"]:
        name = f"object {o[0]}"
        require(type(o[4]) is int and -1 <= o[4] < CELLS, f"{name}: cell")
        for i, limit in ((7, len(cs)//7), (9, len(cc)//5), (11, len(cb)//7), (15, len(ct)//9)):
            valid_range(o[i], o[i+1], limit, f"{name}: collider")
        if o[4] >= 0:
            for s, k in o[5]:
                valid_range(s, k, len(si), f"{name}: mesh", True)
                if k:
                    require(any(p <= s and s+k <= p+n for p, n in cells[o[4]][4]),
                            f"{name}: object mesh outside its cell")
    return (len(meta["objs"]), sum(m["n"] for m in meta["models"]),
            (len(si)+len(gi))//3, len(cs)//7, len(ct)//9, len(cc)//5, len(cb)//7)


def validate_zone(zone_path, legacy_dir):
    raw, source = read_zone_bytes(zone_path, legacy_dir)
    meta, decoded = parse_world(raw)
    stats = validate_geometry(meta, decoded)
    require((zone_path/"surface.bytes").is_file()
            and (zone_path/"surface.bytes").stat().st_size == 2048*2048, "wrong surface map size")
    for filename in ("ground_colour.jpg", "roof_colour.jpg", "map.jpg", "classes_1.png", "classes_2.png"):
        require((zone_path/filename).is_file() and (zone_path/filename).stat().st_size > 0, f"missing/empty {filename}")
    print(f"PASS zone {zone_path.name} [{source}] SHA256={hashlib.sha256(raw).hexdigest()[:16]}:",
          f"{stats[0]} objects, {stats[1]} instances, {stats[2]} triangles,",
          f"{stats[3]} wall colliders, {stats[4]} roof colliders, {stats[5]} posts, {stats[6]} boxes")
    return {k: decoded[k] for k in ("hg", "hf", "hk")}


def check_seams(zones):
    """Adjacent native grid samples must match; hg is in millimetres."""
    count = 0
    for (x, z), grids in sorted(zones.items()):
        for neighbor, east in (((x+1, z), True), ((x, z+1), False)):
            if neighbor not in zones:
                continue
            differences = {}
            for key, values in grids.items():
                target = zones[neighbor][key]
                # Rows proceed north to south; columns proceed west to east.
                first = values[GRID-1::GRID] if east else values[:GRID]
                second = target[::GRID] if east else target[-GRID:]
                difference = max(abs(a-b) for a, b in zip(first, second))
                differences[key] = difference
                require(difference == 0, f"seam {(x,z)} -> {neighbor}: {key} mismatch ({difference})")
            print(f"PASS seam {x}_{z} -> {neighbor[0]}_{neighbor[1]}: "
                  f"height {differences['hg']} mm; terrain masks equal")
            count += 1
    return count


def main():
    data = ROOT / "Assets/Data"
    paths = sorted(p for p in (data/"Zones").iterdir() if p.is_dir() and ZONE_RE.fullmatch(p.name))
    require(any(p.name == "0_0" for p in paths), "start zone missing")
    zones = {}
    for path in paths:
        key = tuple(map(int, path.name.split("_")))
        require(key not in zones, f"duplicate zone coordinates {key}")
        try:
            zones[key] = validate_zone(path, ROOT/"Northern/Binary")
        except (ValidationError, OSError, EOFError, ValueError, TypeError, KeyError, IndexError, struct.error) as error:
            raise ValidationError(f"zone {path.name}: {error}") from error
    count = check_seams(zones)
    texture_path = data/"Textures"
    f = {p.name for p in texture_path.iterdir() if p.is_file() and p.stat().st_size > 0}
    need = [f"tile_{i:02d}.jpg" for i in range(20)] + [f"relief_{i:02d}.jpg" for i in range(20)] + [
        "noise.png", "sky.png", "leaves.png", "leaf_normals.png", "trees.png", "tree_normals.png"]
    require(set(need) <= f, f"missing textures {sorted(set(need)-f)}")
    require(len([x for x in f if x.startswith("atlas_") and x.endswith(".png")]) == 7, "missing or extra atlas")
    print(f"PASS shared pictures {len(f)}; validated {len(zones)} actual zones and {count} adjacent seams")


if __name__ == "__main__":
    try:
        main()
    except (ValidationError, OSError, EOFError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        sys.exit(1)
