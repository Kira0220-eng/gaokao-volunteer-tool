import unittest

from backend.recommender import recommend_choices
from backend.subject_requirements import normalize_subject_requirement, parse_school_requirement_page


PKU_HTML = """
<span class="renmin">北京大学</span>
<span class="lcode">（院校国标码：10001)</span>
<table>
  <tr><th>层次</th><th>专业(类)名称</th><th>选考科目要求</th><th>类中所含专业</th></tr>
  <tr><td>本科</td><td>国际政治</td><td>思想政治(1门科目考生必须选考方可报考)</td><td></td></tr>
  <tr><td>本科</td><td>计算机类</td><td>物理,化学(2门科目考生均须选考方可报考)</td><td>计算机科学与技术、软件工程</td></tr>
  <tr><td>本科</td><td>法学</td><td>不提科目要求</td><td></td></tr>
</table>
"""


class SubjectRequirementTests(unittest.TestCase):
    def test_normalize_subject_requirement_extracts_official_subjects(self):
        self.assertEqual(normalize_subject_requirement("思想政治(1门科目考生必须选考方可报考)"), "思想政治")
        self.assertEqual(normalize_subject_requirement("物理,化学(2门科目考生均须选考方可报考)"), "物理,化学")
        self.assertEqual(normalize_subject_requirement("不提科目要求"), "不限")

    def test_parse_school_requirement_page_reads_major_requirements(self):
        rows = parse_school_requirement_page(PKU_HTML, "https://www.zjzs.net/col/xk2024/10001.html")

        politics = next(row for row in rows if row["major"] == "国际政治")
        self.assertEqual(politics["university"], "北京大学")
        self.assertEqual(politics["school_code"], "10001")
        self.assertEqual(politics["required_subjects"], "思想政治")

        computer = next(row for row in rows if row["major"] == "计算机类")
        self.assertEqual(computer["required_subjects"], "物理,化学")
        self.assertIn("软件工程", computer["included_majors"])

    def test_recommendation_excludes_subject_mismatched_major_after_requirement_is_known(self):
        programs = [
            {
                "university": "北京大学",
                "major": "国际政治",
                "city": "北京",
                "province": "北京",
                "school_province": "北京",
                "required_subjects": "思想政治",
                "subject": "思想政治",
                "major_category": "文学",
                "major_tags": "国际政治,政治",
                "school_type": "公办",
                "cooperation": "否",
                "min_score": 680,
                "min_rank": 900,
                "year": 2025,
                "source": "测试来源",
                "source_key": "test",
                "source_url": "https://example.com",
                "source_title": "测试来源",
                "source_file": "",
                "source_status": "official_verified",
                "source_excerpt": "",
                "verify_required": 0,
                "source_type": "zhejiang_exam",
                "school_code": "10001",
                "major_code": "001",
                "batch": "第一段",
                "plan_count": 1,
                "tuition": "",
                "program_note": "",
            },
            {
                "university": "北京大学",
                "major": "法学",
                "city": "北京",
                "province": "北京",
                "school_province": "北京",
                "required_subjects": "不限",
                "subject": "不限",
                "major_category": "文学",
                "major_tags": "法学",
                "school_type": "公办",
                "cooperation": "否",
                "min_score": 679,
                "min_rank": 950,
                "year": 2025,
                "source": "测试来源",
                "source_key": "test",
                "source_url": "https://example.com",
                "source_title": "测试来源",
                "source_file": "",
                "source_status": "official_verified",
                "source_excerpt": "",
                "verify_required": 0,
                "source_type": "zhejiang_exam",
                "school_code": "10001",
                "major_code": "002",
                "batch": "第一段",
                "plan_count": 1,
                "tuition": "",
                "program_note": "",
            },
        ]

        result = recommend_choices(
            programs,
            {
                "score": 690,
                "rank": 800,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        majors = {item["major"] for item in result["candidatePool"]}
        self.assertNotIn("国际政治", majors)
        self.assertIn("法学", majors)


if __name__ == "__main__":
    unittest.main()
