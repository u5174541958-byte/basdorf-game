"""Regression cases for source selection and malformed/unsafe BDW1 ranges."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest

from check_world import ValidationError, check_seams, parse_world, read_zone_bytes, valid_range, EXPECTED, GRID


class SourceSelection(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.north = self.root / "0_1"
        self.east = self.root / "1_0"
        self.legacy = self.root / "legacy"
        for path in (self.north, self.east, self.legacy):
            path.mkdir()
        old = b"".join(bytes([i]) for i in range(4))
        for i in range(4):
            (self.legacy / f"north{i}.bin").write_bytes(bytes([i]))
        (self.legacy / "sha256.txt").write_text(hashlib.sha256(old).hexdigest())

    def tearDown(self):
        self.temp.cleanup()

    def test_reads_each_current_split_instead_of_old_north(self):
        for path, content in ((self.north, b"north"), (self.east, b"east")):
            (path/"world-part0.bytes").write_bytes(content)
            (path/"world-part1.bytes").write_bytes(b"-data")
            data, source = read_zone_bytes(path, self.legacy)
            self.assertEqual(data, content+b"-data")
            self.assertIn("world-part1.bytes", source)

    def test_legacy_allowed_only_for_north(self):
        self.assertEqual(read_zone_bytes(self.north, self.legacy)[0], b"\x00\x01\x02\x03")
        with self.assertRaisesRegex(ValidationError, "no world.bytes"):
            read_zone_bytes(self.east, self.legacy)

    def test_missing_part_must_not_fall_back(self):
        (self.north/"world-part0.bytes").write_bytes(b"first")
        (self.north/"world-part2.bytes").write_bytes(b"third")
        with self.assertRaisesRegex(ValidationError, "incomplete split"):
            read_zone_bytes(self.north, self.legacy)

    def test_noncanonical_part_rejected(self):
        (self.east/"world-part01.bytes").write_bytes(b"first")
        with self.assertRaisesRegex(ValidationError, "invalid part name"):
            read_zone_bytes(self.east, self.legacy)

    def test_ambiguous_full_and_split_rejected(self):
        (self.east/"world.bytes").write_bytes(b"full")
        (self.east/"world-part0.bytes").write_bytes(b"part")
        with self.assertRaisesRegex(ValidationError, "ambiguous"):
            read_zone_bytes(self.east, self.legacy)

    def test_legacy_checksum(self):
        (self.legacy/"north1.bin").write_bytes(b"bad")
        with self.assertRaisesRegex(ValidationError, "SHA-256 mismatch"):
            read_zone_bytes(self.north, self.legacy)

    def test_optional_checksum_checks_current_bytes(self):
        (self.east/"world.bytes").write_bytes(b"good")
        (self.east/"world.sha256").write_text(hashlib.sha256(b"good").hexdigest())
        self.assertEqual(read_zone_bytes(self.east, self.legacy)[0], b"good")
        (self.east/"world.bytes").write_bytes(b"changed")
        with self.assertRaisesRegex(ValidationError, "world.sha256 mismatch"):
            read_zone_bytes(self.east, self.legacy)

    def test_optional_split_checksum_rejects_missing_last_part(self):
        (self.east/"world-part0.bytes").write_bytes(b"first")
        (self.east/"world.sha256").write_text(hashlib.sha256(b"firstlast").hexdigest())
        with self.assertRaisesRegex(ValidationError, "world.sha256 mismatch"):
            read_zone_bytes(self.east, self.legacy)


class BinaryValidation(unittest.TestCase):
    @staticmethod
    def make_world(arrays=None, payload=b""):
        meta = {"v": 1, "E": 614.4, "a": arrays or {k:[0,0,t] for k,t in EXPECTED.items()}}
        h = json.dumps(meta).encode()
        raw = b"BDW1" + struct.pack("<I", len(h)) + h
        return raw + b"\0"*((-len(raw))%4) + payload

    def test_valid_gzip_header(self):
        _, arrays = parse_world(gzip.compress(self.make_world()))
        self.assertEqual(len(arrays), len(EXPECTED))

    def test_overrun(self):
        arrays = {k:[0,0,t] for k,t in EXPECTED.items()}
        arrays["si"] = [12,1,"u4"]
        with self.assertRaisesRegex(ValidationError, "outside payload"):
            parse_world(self.make_world(arrays))

    def test_wrong_type(self):
        arrays = {k:[0,0,t] for k,t in EXPECTED.items()}
        arrays["si"] = [0,0,"f4"]
        with self.assertRaisesRegex(ValidationError, "wrong type"):
            parse_world(self.make_world(arrays))

    def test_overlapping_arrays_rejected(self):
        arrays = {k:[0,0,t] for k,t in EXPECTED.items()}
        arrays["si"] = arrays["gi"] = [0,1,"u4"]
        with self.assertRaisesRegex(ValidationError, "overlapping arrays"):
            parse_world(self.make_world(arrays, b"\x00"*4))

    def test_negative_range(self):
        with self.assertRaises(ValidationError):
            valid_range(-1, 2, 100, "test")

    def test_triangle_range_overrun(self):
        with self.assertRaises(ValidationError):
            valid_range(3, 6, 6, "test", aligned=True)

    def test_seam_new_zone(self):
        # Sparse positive/negative coordinates exercise the neighbor search.
        base = [0] * (GRID * GRID)
        self.assertEqual(check_seams({(-1,0): {"hg":base,"hf":base,"hk":base},
                                      (0,0): {"hg":base,"hf":base,"hk":base}}), 1)
        wrong = base.copy()
        wrong[0] = 1
        with self.assertRaisesRegex(ValidationError, "hg mismatch"):
            check_seams({(-1,0): {"hg":base,"hf":base,"hk":base},
                        (0,0): {"hg":wrong,"hf":base,"hk":base}})


if __name__ == "__main__":
    unittest.main()
