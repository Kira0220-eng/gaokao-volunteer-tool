import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from backend.official_admissions import (
    extract_locations_from_moe_rows,
    extract_locations_from_reference_text,
    infer_major_category,
    load_verified_locations,
    parse_zhejiang_admission_rows,
)


class OfficialAdmissionsTests(unittest.TestCase):
    def test_extract_locations_from_reference_text_reads_official_location_blocks(self):
        text = """
0002 中国美术学院( 浙江·杭州)
0013 中国计量大学( 浙江·杭州)
0150 浙江金华科贸职业技术学院( 民办学校) ( 浙江·金华)
1103 北京大学( 北京)
4034

华中科技大学( 湖北·武汉)
"""

        locations = extract_locations_from_reference_text(text)

        self.assertEqual(locations["中国美术学院"], ("浙江", "杭州"))
        self.assertEqual(locations["中国计量大学"], ("浙江", "杭州"))
        self.assertEqual(locations["浙江金华科贸职业技术学院"], ("浙江", "金华"))
        self.assertEqual(locations["北京大学"], ("北京", "北京"))
        self.assertEqual(locations["华中科技大学"], ("湖北", "武汉"))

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
            location_map={
                "浙江大学": ("浙江", "杭州"),
                "杭州电子科技大学": ("浙江", "杭州"),
            },
        )

        self.assertEqual(len(programs), 2)
        self.assertEqual(programs[0]["university"], "浙江大学")
        self.assertEqual(programs[0]["school_code"], "0001")
        self.assertEqual(programs[0]["major_code"], "013")
        self.assertEqual(programs[0]["plan_count"], 412)
        self.assertEqual(programs[0]["min_score"], 673)
        self.assertEqual(programs[0]["min_rank"], 2895)
        self.assertEqual(programs[0]["school_province"], "浙江")
        self.assertEqual(programs[0]["city"], "杭州")
        self.assertEqual(programs[0]["source_type"], "zhejiang_exam")
        self.assertEqual(programs[1]["major_category"], "计算机类")
        self.assertEqual(programs[1]["required_subjects"], "待核验")

    def test_high_frequency_uncategorized_major_names_are_mapped(self):
        examples = {
            "市场营销": "管理类",
            "机电一体化技术": "工科类",
            "数字媒体技术": "计算机类",
            "网络与新媒体": "文史法类",
            "新能源汽车技术": "工科类",
            "大数据技术": "计算机类",
            "建筑学": "工科类",
            "康复治疗学": "医学类",
            "审计学": "管理类",
            "统计学": "理学类",
            "针灸推拿学": "医学类",
        }

        for major, expected_category in examples.items():
            with self.subTest(major=major):
                category, tags = infer_major_category(major)

                self.assertEqual(category, expected_category)
                self.assertIn(expected_category, tags)

    def test_current_official_uncategorized_major_names_are_all_mapped(self):
        examples = {
            "烹饪工艺与营养": "管理类",
            "西式烹饪工艺": "管理类",
            "运动康复": "医学类",
            "智慧交通": "工科类",
            "智能焊接技术": "工科类",
            "海洋渔业科学与技术": "农学类",
            "中西面点工艺": "管理类",
            "工业智能": "工科类",
            "智能装备与系统": "工科类",
            "增材制造技术": "工科类",
            "智能互联网络技术": "计算机类",
            "安全防范技术": "工科类",
            "智能交通技术": "工科类",
            "机场电工技术": "工科类",
            "运动人体科学": "艺术体育类",
            "量子信息科学": "理学类",
            "针织技术与针织服装": "工科类",
            "康复作业治疗": "医学类",
            "数理基础科学": "理学类",
            "文科试验班类": "文史法类",
            "新媒体技术": "计算机类",
            "有色金属智能冶金技术": "工科类",
            "柬埔寨语": "语言类",
            "森林保护": "农学类",
            "殡葬设备维护技术": "工科类",
            "氢能技术应用": "工科类",
            "水土保持与荒漠化防治": "农学类",
            "水质科学与技术": "理学类",
            "波斯语": "语言类",
            "现代分析测试技术": "工科类",
            "理化测试与质检技术": "工科类",
            "电力储能应用技术": "工科类",
            "电力系统继电保护技术": "工科类",
            "电影制作": "艺术体育类",
            "电影学": "艺术体育类",
            "监狱学": "文史法类",
            "矿物加工技术": "工科类",
            "社区康复": "医学类",
            "纺织类": "工科类",
            "绿色低碳技术": "工科类",
            "职业健康安全技术": "工科类",
            "蚕学": "农学类",
            "蜂学": "农学类",
            "装配化装修技术": "工科类",
            "视觉训练与康复": "医学类",
            "辐射防护与核安全": "工科类",
            "运动健康指导": "艺术体育类",
            "运动训练": "艺术体育类",
            "邮政快递智能技术": "管理类",
            "酿酒技术": "农学类",
            "钢铁智能冶金技术": "工科类",
            "中西面点工艺(中外合作办学)": "管理类",
            "健行学院实验班(人文社科)": "文史法类",
            "健行学院实验班(理工)": "工科类",
            "启新卓越实验班（数智经管创新班）": "管理类",
            "启新卓越实验班（智联创新班）": "工科类",
            "启新卓越实验班（现代纺织创新班）": "工科类",
            "商学院": "管理类",
            "国际法": "文史法类",
            "安全防范技术(集成技术与产品制造)": "工科类",
            "嵌入式技术应用": "计算机类",
            "工业产品质量检测技术": "工科类",
            "技术科学试验班": "工科类",
            "数字影像档案技术": "文史法类",
            "数理基础科学(中外合作办学)": "理学类",
            "文科试验班类(弘毅学堂)": "文史法类",
            "文科试验班类(文科各专业)": "文史法类",
            "文科试验班类(郭秉文班)": "文史法类",
            "文科试验班类（不限选考科目类专业）": "文史法类",
            "斯瓦希里语": "语言类",
            "新农科求真实验班": "农学类",
            "新文科求真实验班": "文史法类",
            "智慧交通(茅以升班)": "工科类",
            "智慧应急": "工科类",
            "智能地球探测": "理学类",
            "智能无人系统技术": "工科类",
            "柬埔寨语(国家基地班)": "语言类",
            "核电站动力设备运行与维护": "工科类",
            "档案学": "文史法类",
            "森林和草原资源保护": "农学类",
            "水土保持与荒漠化防治(梁希实验班)": "农学类",
            "水土保持技术": "农学类",
            "水文与水资源技术": "工科类",
            "海外利益安全": "文史法类",
            "火灾勘查": "工科类",
            "理工学院": "工科类",
            "理论与应用力学(基地班)": "理学类",
            "电力技术类": "工科类",
            "电影学(中外合作办学)": "艺术体育类",
            "电影学(制片与市场)": "艺术体育类",
            "直升机驾驶技术": "工科类",
            "石油炼制技术": "工科类",
            "种子生产与经营": "农学类",
            "粮食储运与质量安全": "农学类",
            "罗马尼亚语": "语言类",
            "老挝语": "语言类",
            "职业病危害检测评价技术": "工科类",
            "船舶智能焊接技术": "工科类",
            "菲律宾语": "语言类",
            "行政执行": "文史法类",
            "行星科学": "理学类",
            "装备智能化技术": "工科类",
            "资源综合利用技术": "工科类",
            "轻工类": "工科类",
            "轻工类(烟工类)": "工科类",
            "运动康复(中外合作办学)": "医学类",
            "运动能力开发": "艺术体育类",
            "运动防护": "艺术体育类",
            "邮轮内装技术": "工科类",
            "量子信息科学(创新实验班)": "理学类",
            "量子信息科学(试验班)": "理学类",
            "钢琴调律": "艺术体育类",
            "防灾减灾救灾技术": "工科类",
            "阳明创新班(人文)": "文史法类",
            "阳明创新班(理工)": "工科类",
            "陶瓷制造技术与工艺": "工科类",
            "雷电防护技术": "工科类",
            "音像技术": "艺术体育类",
            "食用菌生产与加工技术": "农学类",
            "马业科学": "农学类",
            "马来语": "语言类",
            "马来语(国家基地班)": "语言类",
            "高分子合成技术": "工科类",
        }

        for major, expected_category in examples.items():
            with self.subTest(major=major):
                category, tags = infer_major_category(major)

                self.assertEqual(category, expected_category)
                self.assertNotEqual(category, "未分类")
                self.assertIn(expected_category, tags)

    def test_unknown_new_major_name_uses_a_real_category_instead_of_uncategorized(self):
        category, tags = infer_major_category("未来交叉融合实验班")

        self.assertNotEqual(category, "未分类")
        self.assertIn(category, tags)

    def test_parse_rows_marks_cooperation_and_program_note_from_major_name(self):
        rows = [
            ["学校代号", "学校名称", "专业代号", "专业名称", "计划数", "分数线", "位次"],
            ["0006", "杭州电子科技大学", "008", "计算机科学与技术(中外合作办学)", 20, 650, 9000],
        ]

        programs = parse_zhejiang_admission_rows(
            rows,
            source_key="zj-2025-first-line",
            source_url="https://www.zjzs.net/art/2025/7/21/art_155_11451.html",
            source_title="浙江省2025年普通高校招生普通类第一段平行投档分数线表",
            source_file="data/official_sources/first.xls",
            batch="第一段",
            year=2025,
            location_map={"杭州电子科技大学": ("浙江", "杭州")},
        )

        self.assertEqual(programs[0]["major_category"], "计算机类")
        self.assertEqual(programs[0]["cooperation"], "是")
        self.assertIn("中外合作", programs[0]["program_note"])
        self.assertEqual(programs[0]["tuition"], "")

    def test_extract_locations_from_moe_rows_reads_2025_ministry_sheet(self):
        rows = [
            ["序号", "学校名称", "学校标识码", "主管部门", "所在地", "办学层次", "备注"],
            ["北京市（92所）", "", "", "", "", "", ""],
            [1, "北京大学", "4111010001", "教育部", "北京市", "本科", ""],
            ["广西壮族自治区（89所）", "", "", "", "", "", ""],
            [2, "南宁职业技术大学", "4145011355", "广西壮族自治区", "南宁市", "本科", ""],
            ["新疆维吾尔自治区（67所）", "", "", "", "", "", ""],
            [3, "吐鲁番职业技术学院", "4165014685", "新疆维吾尔自治区教育厅", "吐鲁番市", "专科", ""],
        ]

        locations = extract_locations_from_moe_rows(rows)

        self.assertEqual(locations["北京大学"], ("北京", "北京"))
        self.assertEqual(locations["南宁职业技术大学"], ("广西", "南宁"))
        self.assertEqual(locations["吐鲁番职业技术学院"], ("新疆", "吐鲁番"))

    def test_load_verified_locations_reads_local_override_json(self):
        with TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "verified.json"
            path.write_text(
                json.dumps(
                    {
                        "schools": {
                            "杭州职业技术大学": {
                                "province": "浙江",
                                "city": "杭州",
                                "source_url": "https://www.hzvtc.edu.cn/ss.jsp?wbtreeid=1043",
                            }
                        }
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            locations = load_verified_locations(path)

        self.assertEqual(locations["杭州职业技术大学"], ("浙江", "杭州"))


if __name__ == "__main__":
    unittest.main()
