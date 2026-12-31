import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from struct import pack

sys.path.insert(0, str(Path(__file__).resolve().parent))
from local_two_players import recover_characters


def character(level=3):
    values = dict.fromkeys(("gold", "spawn x", "spawn y", "pts attr", "pts skl", "pts prof",
                            "party stacks", "party pris stacks"), 0)
    values.update(level=level, xp=900)
    for prefix, n in (("attr", 4), ("skl", 42), ("wp", 7), ("itm", 10), ("imd", 10)):
        values.update({f"{prefix} {i}": 0 for i in range(n)})
    return dictionary({"char " + key: value for key, value in values.items()})


def dictionary(values):
    raw = pack("<4sII", b"DESW", 2, len(values))
    for key, value in values.items():
        k, v = key.encode(), str(value).encode()
        raw += pack("<II", len(k), len(v)) + k + v
    return raw


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.archive = self.folder / "Recovery"
        self.main = self.folder / "coop char Test.wsedict"
        self.bak = self.folder / "coop char bak Test.wsedict"
        self.bak.write_bytes(character())

    def recover(self):
        recover_characters(self.folder, self.archive)

    def test_healthy_primary_wins(self):
        self.main.write_bytes(character(5))
        self.recover()
        self.assertEqual(self.main.read_bytes(), character(5))
        self.assertFalse(self.archive.exists())

    def test_missing_primary(self):
        self.recover()
        self.assertEqual(self.main.read_bytes(), character())

    def stage(self):
        from audit_saves import decode
        staged = character(4)
        (self.folder / "coop delivery pending.wsedict").write_bytes(dictionary({
            "entries": 1, "target 0": self.main.stem, self.main.stem: 0,
            "size 0": len(decode(staged)),
        }))
        image = self.folder / "coop delivery file 0.wsedict"
        image.write_bytes(staged)
        return image

    def test_journal_takes_priority_over_old_backup(self):
        image = self.stage()
        self.main.write_bytes(b"partial")
        self.recover()
        # The engine must replay the whole transaction, not just this file.
        self.assertEqual(self.main.read_bytes(), b"partial")
        self.assertEqual(image.read_bytes(), character(4))
        self.assertEqual(self.bak.read_bytes(), character())

    def test_journal_may_carry_the_captive_list(self):
        from audit_saves import decode
        self.stage()
        (self.folder / "coop delivery pending.wsedict").write_bytes(dictionary({
            "entries": 2, "target 0": self.main.stem, self.main.stem: 0,
            "size 0": len(decode(character(4))),
            "target 1": "coop captives", "coop captives": 1, "size 1": 1,
        }))
        (self.folder / "coop delivery file 1.wsedict").write_bytes(dictionary({"n": 0}))
        self.recover()
        self.assertFalse(self.main.exists())  # left for the engine to publish

    def test_partial_journal_blocks_start(self):
        image = self.stage()
        for broken in (b"", character()[:-1], character(0), dictionary({"char level": 3})):
            image.write_bytes(broken)
            with self.assertRaises(RuntimeError):
                self.recover()
            self.assertFalse(self.main.exists())
        image.unlink()
        with self.assertRaises(RuntimeError):
            self.recover()

    def test_invalid_primary_archived(self):
        for damaged in (b"", character()[:-1], character(0)):
            self.main.write_bytes(damaged)
            self.recover()
            self.assertIn(damaged, [p.read_bytes() for p in self.archive.iterdir()])
            self.assertEqual(self.main.read_bytes(), character())
            self.assertEqual(self.bak.read_bytes(), character())

    def test_bad_pair_blocks_all_repairs(self):
        other = self.folder / "coop char Z.wsedict"
        other.write_bytes(b"broken")
        (self.folder / "coop char bak Z.wsedict").write_bytes(character(0))
        with self.assertRaises(RuntimeError):
            self.recover()
        self.assertFalse(self.main.exists())
        self.assertEqual(other.read_bytes(), b"broken")

    def test_failed_replace_preserves_both_files(self):
        self.main.write_bytes(b"broken")
        with patch.object(os, "replace", side_effect=OSError), self.assertRaises(OSError):
            self.recover()
        self.assertEqual(self.main.read_bytes(), b"broken")
        self.assertEqual(self.bak.read_bytes(), character())


if __name__ == "__main__":
    unittest.main()
