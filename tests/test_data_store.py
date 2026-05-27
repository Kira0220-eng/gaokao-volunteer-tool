import tempfile
import unittest
from pathlib import Path

from backend.data_store import DataStore


class DataStoreTests(unittest.TestCase):
    def test_seed_creates_programs_and_rank_segments(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_demo_data()

            programs = store.list_programs()
            ranks = store.list_rank_segments()

        self.assertGreaterEqual(len(programs), 8)
        self.assertGreaterEqual(len(ranks), 8)
        self.assertIn("university", programs[0])
        self.assertIn("rank", ranks[0])


if __name__ == "__main__":
    unittest.main()
