import tempfile
import unittest
from pathlib import Path

from backend.data_store import OFFICIAL_SOURCES, DataStore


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

    def test_initialize_preserves_imported_official_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()
            before = store.program_count()

            store.initialize()
            after = store.program_count()

        self.assertGreater(before, 50)
        self.assertEqual(after, before)

    def test_options_include_full_provinces_and_language_majors(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            options = store.list_options()

        self.assertGreaterEqual(len(options["provinces"]), 31)
        self.assertIn("\u82f1\u8bed", options["majors"])
        self.assertIn("\u7ffb\u8bd1", options["majors"])
        self.assertIn("\u8bed\u8a00\u7c7b", options["majorCategories"])

    def test_sources_are_listed_with_local_and_original_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            sources = store.list_sources()

        self.assertTrue(sources)
        self.assertTrue(all(source["source_url"] for source in sources))
        self.assertTrue(all("status" in source for source in sources))

    def test_upsert_known_source_uses_clean_canonical_title_and_key(self):
        known = OFFICIAL_SOURCES[0]
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.upsert_sources_from_results(
                [
                    {
                        "url": known["source_url"],
                        "title": "æµ™æ±Ÿçœ�ä¹±ç ",
                        "year": known["year"],
                        "status": "ok",
                        "savedFiles": ["data/official_sources/art_155_11451.html"],
                        "parsedCount": 0,
                        "failedCount": 0,
                        "message": "ok",
                    }
                ]
            )

            sources = [source for source in store.list_sources() if source["source_url"] == known["source_url"]]

        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_key"], known["source_key"])
        self.assertEqual(sources[0]["source_title"], known["source_title"])


if __name__ == "__main__":
    unittest.main()
