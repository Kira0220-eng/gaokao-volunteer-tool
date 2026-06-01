import unittest

from backend.official_admissions import parse_zhejiang_admission_rows


class OfficialAdmissionsTests(unittest.TestCase):
    def test_parse_zhejiang_rows_maps_exam_columns_to_programs(self):
        rows = [
            ["学校代号", "学校名称", "专业代号", "专业名称", "计划数", "分数线", "位次"],
            ["0001", "浙江大学", "013", "工科试验班", 412, 673, 2895],
            ["0006", "杭州电子科技大学", "001", "计算机科学与技术", 100, 650, 9000],
            ["9999", "缺分大学", "001", "测试专业", 1, "", ""],
        ]

        programs = parse_zhejiang_admission_rows(
            rows,
            source_key="zj-2025-first-line",
            source_url="https://www.zjzs.net/art/2025/7/21/art_155_11451.html",
            source_title="浙江省2025年普通高校招生普通类第一段平行投档分数线表",
            source_file="data/official_sources/first.xls",
            batch="第一段",
            year=2025,
        )

        self.assertEqual(len(programs), 2)
        self.assertEqual(programs[0]["university"], "浙江大学")
        self.assertEqual(programs[0]["school_code"], "0001")
        self.assertEqual(programs[0]["major_code"], "013")
        self.assertEqual(programs[0]["plan_count"], 412)
        self.assertEqual(programs[0]["min_score"], 673)
        self.assertEqual(programs[0]["min_rank"], 2895)
        self.assertEqual(programs[0]["school_province"], "浙江")
        self.assertEqual(programs[0]["source_type"], "zhejiang_exam")
        self.assertEqual(programs[1]["major_category"], "计算机类")
        self.assertEqual(programs[1]["required_subjects"], "待核验")


if __name__ == "__main__":
    unittest.main()
