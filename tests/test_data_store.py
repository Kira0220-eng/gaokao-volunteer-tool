import tempfile
import unittest
from pathlib import Path

from backend.official_major_categories import OFFICIAL_MAJOR_CATEGORIES
from backend.data_store import OFFICIAL_SOURCES, DataStore


WRONG_2024_PDF_URL = "https://www.zjzs.net/attach/0/a9189771c9514010accbac9b2699af95.pdf"


class DataStoreTests(unittest.TestCase):
    def test_official_2025_sources_do_not_include_known_2024_pdf(self):
        self.assertTrue(OFFICIAL_SOURCES)
        self.assertTrue(all(source["year"] == 2025 for source in OFFICIAL_SOURCES if source["source_key"] != "zj-2024-subject-requirements"))
        self.assertNotIn(WRONG_2024_PDF_URL, [source["source_url"] for source in OFFICIAL_SOURCES])

    def test_initialize_removes_obsolete_2024_pdf_source_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            conn = store.connect()
            try:
                conn.execute(
                    """
                    INSERT INTO sources
                    (source_key, source_title, source_url, source_file, year, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "zj-2025-plan-pdf",
                        "浙江省2025年普通高校招生公开PDF资料",
                        WRONG_2024_PDF_URL,
                        "data/official_sources/a9189771c9514010accbac9b2699af95.pdf",
                        2025,
                        "downloaded",
                    ),
                )
                conn.commit()
            finally:
                conn.close()

            store.initialize()

            self.assertNotIn(WRONG_2024_PDF_URL, [source["source_url"] for source in store.list_sources()])

    def test_connect_uses_memory_temp_store_for_index_rebuilds(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            conn = store.connect()
            try:
                temp_store = conn.execute("PRAGMA temp_store").fetchone()[0]
            finally:
                conn.close()

        self.assertEqual(temp_store, 2)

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

    def test_options_include_full_provinces_and_undergraduate_major_categories(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            options = store.list_options()

        self.assertGreaterEqual(len(options["provinces"]), 31)
        self.assertIn("\u82f1\u8bed", options["majors"])
        self.assertIn("\u7ffb\u8bd1", options["majors"])
        self.assertEqual(options["majorCategories"], OFFICIAL_MAJOR_CATEGORIES)
        self.assertIn("文学", options["majorCategories"])
        self.assertIn("工学", options["majorCategories"])
        self.assertNotIn("语言类", options["majorCategories"])
        self.assertNotIn("计算机类", options["majorCategories"])
        self.assertNotIn("待核验", options["provinces"])

    def test_options_include_batches_and_real_database_majors(self):
        known = OFFICIAL_SOURCES[0]
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.import_official_programs(
                known,
                [
                    {
                        "university": "杭州测试大学",
                        "major": "酒店管理与数字化运营",
                        "city": "杭州",
                        "province": "浙江",
                        "school_province": "浙江",
                        "required_subjects": "不限",
                        "subject": "不限",
                        "major_category": "管理学",
                        "major_tags": "酒店管理与数字化运营",
                        "school_type": "公办",
                        "cooperation": "否",
                        "min_score": 520,
                        "min_rank": 80000,
                        "year": 2025,
                        "source": known["source_title"],
                        "source_key": known["source_key"],
                        "source_url": known["source_url"],
                        "source_title": known["source_title"],
                        "source_file": "data/official_sources/first.xls",
                        "source_status": "official_exam_parsed",
                        "source_excerpt": "浙江省教育考试院官方投档表",
                        "verify_required": 1,
                        "source_type": "zhejiang_exam",
                        "school_code": "9999",
                        "major_code": "001",
                        "batch": "第一段",
                        "plan_count": 10,
                        "tuition": "",
                        "program_note": "",
                    }
                ],
            )

            options = store.list_options()
            searched = store.list_options("酒店")

        self.assertIn("第一段", options["batches"])
        self.assertIn("酒店管理与数字化运营", options["majors"])
        self.assertEqual(searched["majors"], ["酒店管理与数字化运营"])

    def test_hotel_digital_operations_maps_to_management_not_computer(self):
        known = OFFICIAL_SOURCES[0]
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.import_official_programs(
                known,
                [
                    {
                        "university": "杭州测试大学",
                        "major": "酒店管理与数字化运营",
                        "city": "杭州",
                        "province": "浙江",
                        "school_province": "浙江",
                        "required_subjects": "不限",
                        "subject": "不限",
                        "major_category": "未分类",
                        "major_tags": "酒店管理与数字化运营",
                        "school_type": "公办",
                        "cooperation": "否",
                        "min_score": 520,
                        "min_rank": 80000,
                        "year": 2025,
                        "source": known["source_title"],
                        "source_key": known["source_key"],
                        "source_url": known["source_url"],
                        "source_title": known["source_title"],
                        "source_file": "data/official_sources/first.xls",
                        "source_status": "official_exam_parsed",
                        "source_excerpt": "浙江省教育考试院官方投档表",
                        "verify_required": 1,
                        "source_type": "zhejiang_exam",
                        "school_code": "9999",
                        "major_code": "001",
                        "batch": "第一段",
                        "plan_count": 10,
                        "tuition": "",
                        "program_note": "",
                    }
                ],
            )

            program = store.list_programs()[0]

        self.assertEqual(program["major_category"], "管理学")

    def test_data_quality_reports_missing_subject_and_tuition_fields(self):
        known = OFFICIAL_SOURCES[0]
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.import_official_programs(
                known,
                [
                    {
                        "university": "杭州测试大学",
                        "major": "待核验专业",
                        "city": "杭州",
                        "province": "浙江",
                        "school_province": "浙江",
                        "required_subjects": "待核验",
                        "subject": "待核验",
                        "major_category": "未分类",
                        "major_tags": "待核验专业",
                        "school_type": "公办",
                        "cooperation": "否",
                        "min_score": 520,
                        "min_rank": 80000,
                        "year": 2025,
                        "source": known["source_title"],
                        "source_key": known["source_key"],
                        "source_url": known["source_url"],
                        "source_title": known["source_title"],
                        "source_file": "data/official_sources/first.xls",
                        "source_status": "official_exam_parsed",
                        "source_excerpt": "浙江省教育考试院官方投档表",
                        "verify_required": 1,
                        "source_type": "zhejiang_exam",
                        "school_code": "9999",
                        "major_code": "002",
                        "batch": "第一段",
                        "plan_count": 10,
                        "tuition": "",
                        "program_note": "",
                    }
                ],
            )

            quality = store.official_data_stats()["dataQuality"]

        self.assertIn("pendingSubjectRequirementCount", quality)
        self.assertIn("missingTuitionCount", quality)
        self.assertIn("fieldCompletenessWarnings", quality)
        self.assertTrue(any("选科" in warning for warning in quality["fieldCompletenessWarnings"]))
        self.assertTrue(any("学费" in warning for warning in quality["fieldCompletenessWarnings"]))

    def test_sources_are_listed_with_local_and_original_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            sources = store.list_sources()

        self.assertTrue(sources)
        self.assertTrue(all(source["source_url"] for source in sources))
        self.assertTrue(all("status" in source for source in sources))
        self.assertTrue(any(source["source_key"] == "zj-2024-subject-requirements" for source in sources))

    def test_parse_completion_stats_only_count_parse_display_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            stats = store.official_data_stats()

        quality = stats["dataQuality"]
        self.assertEqual(quality["parseRequiredSourceCount"], 4)
        self.assertEqual(quality["parseDisplaySourceCount"], 2)
        self.assertEqual(quality["parsedDisplaySourceCount"], 0)
        self.assertTrue(quality["showParseCompletion"])

    def test_seed_reference_data_preserves_parsed_source_status(self):
        known = OFFICIAL_SOURCES[0]
        official_rows = [
            {
                "university": "杭州电子科技大学",
                "major": f"计算机科学与技术{i}",
                "city": "杭州",
                "province": "浙江",
                "school_province": "浙江",
                "required_subjects": "待核验",
                "subject": "待核验",
                "major_category": "工学",
                "major_tags": "计算机科学与技术,工学",
                "school_type": "待核验",
                "cooperation": "否",
                "min_score": 650 - i,
                "min_rank": 9000 + i,
                "year": 2025,
                "source": known["source_title"],
                "source_key": known["source_key"],
                "source_url": known["source_url"],
                "source_title": known["source_title"],
                "source_file": "data/official_sources/first.xls",
                "source_status": "official_exam_parsed",
                "source_excerpt": "浙江省教育考试院官方投档表",
                "verify_required": 1,
                "source_type": "zhejiang_exam",
                "school_code": "0006",
                "major_code": f"{i:03d}",
                "batch": "第一段",
                "plan_count": 10 + i,
                "tuition": "",
                "program_note": "",
            }
            for i in range(3)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.import_official_programs(known, official_rows)

            store.seed_official_reference_data(programs=[])

            source = next(row for row in store.list_sources() if row["source_key"] == known["source_key"])
            quality = store.official_data_stats()["dataQuality"]

        self.assertEqual(source["status"], "parsed")
        self.assertEqual(source["parsed_count"], 3)
        self.assertTrue(source["synced_at"])
        self.assertEqual(quality["parsedDisplaySourceCount"], 1)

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

    def test_import_official_programs_updates_source_counts_and_replaces_seed_rows(self):
        known = OFFICIAL_SOURCES[0]
        official_rows = [
            {
                "university": "杭州电子科技大学",
                "major": f"计算机科学与技术{i}",
                "city": "杭州",
                "province": "浙江",
                "school_province": "浙江",
                "required_subjects": "待核验",
                "subject": "待核验",
                "major_category": "工学",
                "major_tags": "计算机科学与技术,工学",
                "school_type": "待核验",
                "cooperation": "否",
                "min_score": 650 - i,
                "min_rank": 9000 + i,
                "year": 2025,
                "source": known["source_title"],
                "source_key": known["source_key"],
                "source_url": known["source_url"],
                "source_title": known["source_title"],
                "source_file": "data/official_sources/first.xls",
                "source_status": "official_exam_parsed",
                "source_excerpt": "浙江省教育考试院官方投档表",
                "verify_required": 1,
                "source_type": "zhejiang_exam",
                "school_code": "0006",
                "major_code": f"{i:03d}",
                "batch": "第一段",
                "plan_count": 10 + i,
                "tuition": "",
                "program_note": "",
            }
            for i in range(12)
        ]

        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_official_reference_data()

            store.import_official_programs(known, official_rows)
            programs = [
                row
                for row in store.list_programs()
                if row["source_key"] == known["source_key"] and row["university"] == "杭州电子科技大学"
            ]
            sources = [source for source in store.list_sources() if source["source_key"] == known["source_key"]]

        self.assertEqual(len(programs), 12)
        self.assertEqual(sources[0]["parsed_count"], 12)
        self.assertEqual(programs[0]["source_type"], "zhejiang_exam")
        self.assertEqual(programs[0]["batch"], "第一段")

    def test_refresh_derived_program_fields_maps_major_and_marks_cooperation(self):
        known = OFFICIAL_SOURCES[0]
        official_rows = [
            {
                "university": "杭州电子科技大学",
                "major": "数字媒体技术(中外合作办学)",
                "city": "杭州",
                "province": "浙江",
                "school_province": "浙江",
                "required_subjects": "待核验",
                "subject": "待核验",
                "major_category": "未分类",
                "major_tags": "数字媒体技术(中外合作办学)",
                "school_type": "待核验",
                "cooperation": "否",
                "min_score": 650,
                "min_rank": 9000,
                "year": 2025,
                "source": known["source_title"],
                "source_key": known["source_key"],
                "source_url": known["source_url"],
                "source_title": known["source_title"],
                "source_file": "data/official_sources/first.xls",
                "source_status": "official_exam_parsed",
                "source_excerpt": "浙江省教育考试院官方投档表",
                "verify_required": 1,
                "source_type": "zhejiang_exam",
                "school_code": "0006",
                "major_code": "008",
                "batch": "第一段",
                "plan_count": 20,
                "tuition": "",
                "program_note": "",
            }
        ]

        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.import_official_programs(known, official_rows)
            program = store.list_programs()[0]
            stats = store.official_data_stats()

        self.assertEqual(program["major_category"], "工学")
        self.assertEqual(program["cooperation"], "是")
        self.assertIn("中外合作", program["program_note"])
        self.assertEqual(stats["dataQuality"]["cooperationProgramCount"], 1)
        self.assertEqual(stats["dataQuality"]["uncategorizedProgramCount"], 0)
        self.assertEqual(stats["dataQuality"]["majorMappingCoveragePercent"], 100)

    def test_import_official_programs_removes_demo_reference_rows(self):
        known = OFFICIAL_SOURCES[0]
        official_rows = [
            {
                "university": "浙江大学",
                "major": "工科试验班",
                "city": "杭州",
                "province": "浙江",
                "school_province": "浙江",
                "required_subjects": "待核验",
                "subject": "待核验",
                "major_category": "工学",
                "major_tags": "工科试验班,工学",
                "school_type": "待核验",
                "cooperation": "否",
                "min_score": 673,
                "min_rank": 2895,
                "year": 2025,
                "source": known["source_title"],
                "source_key": known["source_key"],
                "source_url": known["source_url"],
                "source_title": known["source_title"],
                "source_file": "data/official_sources/first.xls",
                "source_status": "official_exam_parsed",
                "source_excerpt": "浙江省教育考试院官方投档表",
                "verify_required": 1,
                "source_type": "zhejiang_exam",
                "school_code": "0001",
                "major_code": "013",
                "batch": "第一段",
                "plan_count": 412,
                "tuition": "",
                "program_note": "",
            }
        ]

        with tempfile.TemporaryDirectory() as tmp:
            store = DataStore(Path(tmp) / "admissions.db")
            store.initialize()
            store.seed_demo_data()

            store.import_official_programs(known, official_rows)
            programs = store.list_programs()

        self.assertEqual(len(programs), 1)
        self.assertEqual(programs[0]["source_type"], "zhejiang_exam")


if __name__ == "__main__":
    unittest.main()
