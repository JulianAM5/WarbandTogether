"""Campaign integration tests with independent Documents and WSE directories."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from test_save_recovery import character, dictionary, recover_characters
import coop_campaign_store as storage


class CampaignTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.store = storage.Campaigns(root, "WTLocalTest", root / "docs")
        self.live = self.store.active
        self.live.mkdir(parents=True)
        self.world = self.store.world(2)
        self.world.parent.mkdir(parents=True)
        self.world.write_bytes(b"WRDR" + b"A" * 64)
        self.hero = self.live / "coop char One.wsedict"
        self.other = self.live / "coop char Two.wsedict"
        self.pool = self.live / "coop captures.wsedict"
        self.battle = self.live / "coop battle 0.wsedict"
        self.hero.write_bytes(character(4))
        self.other.write_bytes(character(8))
        self.pool.write_bytes(dictionary({"serial": 4}))
        self.battle.write_bytes(dictionary({"battle state": 4}))
        self.start = self.image()

    def image(self):
        return [p.read_bytes() for p in (self.world, self.hero, self.other, self.pool, self.battle)]

    def advance(self):
        self.world.write_bytes(b"WRDR" + b"B" * 64)
        self.hero.write_bytes(character(5))
        self.other.write_bytes(character(9))
        self.pool.write_bytes(dictionary({"serial": 5}))
        self.battle.write_bytes(dictionary({"battle state": 0}))
        return self.store.snapshot(2)

    def test_migrate_even_if_b_launched_first(self):
        self.store.activate(3, repair=recover_characters)
        self.assertFalse(self.store.files())
        self.assertNotEqual(self.store.identity(2)["id"], self.store.identity(3)["id"])
        self.store.world(3).write_bytes(b"WRDR" + b"C" * 64)
        self.hero.write_bytes(character(1))
        self.store.snapshot(3)
        self.store.activate(2)
        self.assertEqual(self.start, self.image())
        self.store.activate(3)
        self.assertEqual(self.hero.read_bytes(), character(1))
        self.assertFalse(self.pool.exists())

    def test_resume_keeps_later_claims(self):
        self.store.activate(2)
        self.hero.write_bytes(character(7))
        self.store.activate(2)
        self.assertEqual(self.hero.read_bytes(), character(7))

    def test_missing_roster_recovers_both_players(self):
        self.store.activate(2)
        self.hero.unlink()
        self.other.write_bytes(character(10))
        self.store.activate(2)
        self.assertEqual(self.image(), self.start)

    def test_server_branch_survives_resume_but_changes_on_switch_and_restore(self):
        def activate(slot, restore=None):
            self.store.activate(slot, restore)
            cfg = storage.decode((self.live / "coop server cfg initial.wsedict").read_bytes())
            self.assertEqual(cfg["initial"], "0" if self.store.world(slot).exists() else "1")
            branch = int(cfg["branch"])
            self.assertGreater(branch, 0)
            self.assertLess(branch, 2**31)
            return branch

        original = activate(2)
        self.assertNotEqual(activate(3), original)
        self.assertEqual(activate(2), original)
        restored = activate(2, "latest")
        self.assertNotEqual(restored, original)
        self.assertEqual(activate(2), restored)
        self.assertNotEqual(activate(2, "latest"), restored)

    def test_client_queue_cannot_cross_campaigns_or_restore(self):
        client = self.live.parents[1] / "Player1"
        queue = client / "WSE/WTLocalTest/coop client outbox.wsedict"
        self.store.activate(2)
        self.store.client(client, 2)
        queue.write_bytes(b"future")
        self.store.activate(3)
        self.store.client(client, 3)
        self.assertFalse(queue.exists())
        self.store.activate(2)
        self.store.client(client, 2)
        self.assertEqual(queue.read_bytes(), b"future")
        self.store.activate(2, "latest")
        self.store.client(client, 2)
        self.assertFalse(queue.exists())

    def test_restore_and_restart_after_interruption(self):
        self.store.activate(2)
        old = self.store.history(2)[0]
        self.advance()
        extra = self.live / "coop char Three.wsedict"
        extra.write_bytes(character(1))
        original = storage.write
        def interrupted(path, data):
            if path == self.world:
                raise OSError("power loss")
            original(path, data)
        with patch.object(storage, "write", interrupted), self.assertRaises(OSError):
            self.store.restore(2, old)
        self.assertTrue(self.store.pending.exists())
        self.store.activate(2)
        self.assertEqual(self.start, self.image())
        self.assertFalse(extra.exists())
        self.assertEqual(next(self.store.folder(2).glob("before-*/" + extra.name)).read_bytes(), character(1))
        self.assertFalse(self.store.pending.exists())

    def test_bad_world_and_corrupt_latest_fall_back_together(self):
        self.store.activate(2)
        latest = self.advance()
        (self.store.folder(2) / latest / self.hero.name).write_bytes(character(99))
        self.world.write_bytes(b"broken")
        self.store.activate(2)
        self.assertEqual(self.start, self.image())

    def test_old_world_replaced_externally(self):
        self.store.activate(2)
        self.advance()
        self.world.write_bytes(self.start[0])
        self.store.activate(2)
        self.assertEqual(self.start, self.image())

    def test_bad_save_does_not_publish(self):
        self.store.activate(2)
        self.hero.write_bytes(b"incomplete")
        with self.assertRaises(ValueError):
            self.store.snapshot(2)
        self.assertEqual(len(self.store.history(2)), 1)
        with self.assertRaises(RuntimeError):
            self.store.snapshot(3)

    def test_retention_protects_original(self):
        self.store.activate(2)
        first = self.store.history(2)[0]
        for _ in range(10):
            self.advance()
        self.assertIn(first, self.store.history(2))
        self.assertEqual(len(self.store.history(2)), 9)


if __name__ == "__main__":
    unittest.main()
