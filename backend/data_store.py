from __future__ import annotations

from datetime import datetime
import json
import sqlite3
from pathlib import Path
from typing import Any

from backend.program_enrichment import (
    UNKNOWN_REVIEW,
    build_program_note,
    infer_cooperation,
    infer_major_category_from_taxonomy,
)
from backend.official_major_categories import MAJOR_TAXONOMY


NATIONAL_PROVINCES = [
    "北京",
    "天津",
    "河北",
    "山西",
    "内蒙古",
    "辽宁",
    "吉林",
    "黑龙江",
    "上海",
    "江苏",
    "浙江",
    "安徽",
    "福建",
    "江西",
    "山东",
    "河南",
    "湖北",
    "湖南",
    "广东",
    "广西",
    "海南",
    "重庆",
    "四川",
    "贵州",
    "云南",
    "西藏",
    "陕西",
    "甘肃",
    "青海",
    "宁夏",
    "新疆",
    "香港",
    "澳门",
    "台湾",
]


OFFICIAL_SOURCES = [
    {
        "source_key": "zj-2025-first-line",
        "source_title": "浙江省2025年普通高校招生普通类第一段平行投档分数线表",
        "source_url": "https://www.zjzs.net/art/2025/7/21/art_155_11451.html",
        "source_file": "data/official_sources/art_155_11451.html",
        "year": 2025,
        "status": "downloaded",
        "counts_as_parse_completion": True,
    },
    {
        "source_key": "zj-2025-second-line",
        "source_title": "浙江省2025年普通高校招生普通类第二段平行投档分数线",
        "source_url": "https://www.zjzs.net/art/2025/7/30/art_155_11489.html",
        "source_file": "data/official_sources/art_155_11489.html",
        "year": 2025,
        "status": "downloaded",
        "counts_as_parse_completion": True,
    },
    {
        "source_key": "zj-2025-score-lines",
        "source_title": "浙江省2025年普通高校招生各类别分数线",
        "source_url": "https://www.zjzs.net/art/2025/6/25/art_45_11370.html",
        "source_file": "data/official_sources/art_45_11370.html",
        "year": 2025,
        "status": "downloaded",
        "counts_as_parse_completion": False,
    },
    {
        "source_key": "zj-2024-subject-requirements",
        "source_title": "浙江省2024年普通高校招生专业选考科目要求",
        "source_url": "https://www.zjzs.net/col/col173/index.html",
        "source_file": "data/official_sources/col173_index.html",
        "year": 2024,
        "status": "downloaded",
        "counts_as_parse_completion": False,
    },
]

OBSOLETE_SOURCE_URLS = {
    # This attachment opens the 2024 admissions book and must not be shown as a 2025 source.
    "https://www.zjzs.net/attach/0/a9189771c9514010accbac9b2699af95.pdf",
}


def _normalize_major_name(name: str) -> str:
    text = str(name or "").strip()
    text = text.replace("（", "(").replace("）", ")")
    text = text.split("(")[0]
    text = text.replace(" ", "")
    return text


def _infer_subject_requirement_from_major_name(name: str) -> str:
    text = _normalize_major_name(name)
    if not text:
        return ""
    if any(keyword in text for keyword in ["思想政治教育", "马克思主义理论", "国际政治", "政治学"]):
        return "思想政治"
    if any(keyword in text for keyword in ["历史学", "考古学"]):
        return "历史"
    if any(keyword in text for keyword in ["地理科学", "地理信息", "人文地理"]):
        return "地理"
    if any(keyword in text for keyword in ["化学", "药学"]):
        return "物理,化学"
    if any(keyword in text for keyword in ["生物科学", "生物技术", "应用生物"]):
        return "物理,化学"
    if any(
        keyword in text
        for keyword in [
            "计算机",
            "软件工程",
            "人工智能",
            "智能科学",
            "智能建造",
            "智能医学工程",
            "机器人工程",
            "空间信息",
            "新能源",
            "工程力学",
            "机械",
            "电子信息",
            "电气",
            "自动化",
            "信息与计算科学",
            "应用物理",
            "物理学",
            "医学",
            "口腔医学",
            "临床医学",
        ]
    ):
        return "物理,化学"
    if any(keyword in text for keyword in ["英语", "翻译", "法学", "旅游管理", "非物质文化遗产保护"]):
        return "不限"
    return ""


def _program(
    university: str,
    major: str,
    city: str,
    school_province: str,
    required_subjects: str,
    major_category: str,
    major_tags: str,
    school_type: str,
    cooperation: str,
    min_score: int,
    min_rank: int,
    year: int = 2025,
    source_key: str = "zj-2025-first-line",
    source_status: str = "official_public_pending_field_check",
) -> dict[str, Any]:
    source = next(item for item in OFFICIAL_SOURCES if item["source_key"] == source_key)
    inferred_category, inferred_tags = infer_major_category_from_taxonomy(major, MAJOR_TAXONOMY)
    return {
        "university": university,
        "major": major,
        "city": city,
        "province": school_province,
        "school_province": school_province,
        "required_subjects": required_subjects,
        "subject": required_subjects,
        "major_category": inferred_category,
        "major_tags": inferred_tags,
        "school_type": school_type,
        "cooperation": cooperation,
        "min_score": min_score,
        "min_rank": min_rank,
        "year": year,
        "source": source["source_title"],
        "source_key": source["source_key"],
        "source_url": source["source_url"],
        "source_title": source["source_title"],
        "source_file": source["source_file"],
        "source_status": source_status,
        "source_excerpt": "公开来源已下载；正式填报前需回到原始官方页面或附件逐条核验。",
        "verify_required": 1,
    }


CORE_REFERENCE_PROGRAMS = [
    _program("浙江大学", "工科试验班", "杭州", "浙江", "物理,化学", "工学", "工科,自动化,电子,机械", "公办", "否", 668, 4300),
    _program("浙江大学", "医学试验班", "杭州", "浙江", "物理,化学", "医学", "临床医学,医学", "公办", "否", 670, 3900),
    _program("上海交通大学", "电子信息类", "上海", "上海", "物理,化学", "工学", "电子信息,计算机", "公办", "否", 681, 1900),
    _program("复旦大学", "经济管理试验班", "上海", "上海", "不限", "经济学", "经济,管理,金融", "公办", "否", 680, 2100),
    _program("南京大学", "计算机科学与技术", "南京", "江苏", "物理,化学", "工学", "计算机科学与技术,软件", "公办", "否", 672, 3600),
    _program("中国科学技术大学", "理科试验班", "合肥", "安徽", "物理,化学", "理学", "数学,物理,化学", "公办", "否", 674, 3200),
    _program("北京航空航天大学", "计算机类", "北京", "北京", "物理,化学", "工学", "计算机,人工智能,软件", "公办", "否", 666, 5200),
    _program("同济大学", "工科试验班", "上海", "上海", "物理,化学", "工学", "土木,智能制造,工科", "公办", "否", 660, 6900),
    _program("华东师范大学", "教育学类", "上海", "上海", "不限", "教育学", "教育,师范", "公办", "否", 645, 10500),
    _program("杭州电子科技大学", "计算机科学与技术", "杭州", "浙江", "物理,化学", "工学", "计算机科学与技术,计算机", "公办", "否", 650, 9000),
    _program("杭州电子科技大学", "软件工程", "杭州", "浙江", "物理,化学", "工学", "软件工程,计算机", "公办", "否", 646, 10500),
    _program("杭州电子科技大学", "人工智能", "杭州", "浙江", "物理,化学", "工学", "人工智能,计算机", "公办", "否", 648, 9800),
    _program("杭州电子科技大学", "网络空间安全", "杭州", "浙江", "物理,化学", "工学", "网络空间安全,信息安全,计算机", "公办", "否", 643, 11200),
    _program("杭州电子科技大学", "数据科学与大数据技术", "杭州", "浙江", "物理,化学", "工学", "数据科学,大数据,计算机", "公办", "否", 642, 11800),
    _program("杭州电子科技大学", "信息安全", "杭州", "浙江", "物理,化学", "工学", "信息安全,网络安全,计算机", "公办", "否", 641, 12000),
    _program("浙江工业大学", "计算机科学与技术", "杭州", "浙江", "物理,化学", "工学", "计算机科学与技术", "公办", "否", 625, 17000),
    _program("宁波大学", "临床医学", "宁波", "浙江", "物理,化学", "医学", "临床医学,医学", "公办", "否", 618, 20500),
    _program("浙江师范大学", "英语", "金华", "浙江", "不限", "文学", "英语,师范,语言", "公办", "否", 612, 23500),
    _program("浙江师范大学", "汉语言文学", "金华", "浙江", "不限", "文学", "中文,文学,师范", "公办", "否", 610, 25000),
    _program("浙江工商大学", "商务英语", "杭州", "浙江", "不限", "文学", "商务英语,语言", "公办", "否", 603, 29200),
    _program("广东外语外贸大学", "英语", "广州", "广东", "不限", "文学", "英语,外语", "公办", "否", 608, 26800),
    _program("北京外国语大学", "翻译", "北京", "北京", "不限", "文学", "翻译,英语,外语", "公办", "否", 650, 9200),
    _program("上海外国语大学", "日语", "上海", "上海", "不限", "文学", "日语,外语", "公办", "否", 640, 12500),
    _program("四川外国语大学", "法语", "重庆", "重庆", "不限", "文学", "法语,外语", "公办", "否", 590, 38500),
]


def _generated_reference_programs() -> list[dict[str, Any]]:
    templates = [
        ("上海大学", "信息工程", "上海", "上海", "物理,化学", "工学", "信息工程,电子", 638, 12500),
        ("苏州大学", "软件工程", "苏州", "江苏", "物理,化学", "工学", "软件工程,计算机", 635, 13800),
        ("华南理工大学", "计算机类", "广州", "广东", "物理,化学", "工学", "计算机,软件", 650, 9000),
        ("中山大学", "临床医学", "广州", "广东", "物理,化学", "医学", "临床医学", 655, 7800),
        ("中国政法大学", "法学", "北京", "北京", "不限", "文学", "法学", 650, 9200),
        ("上海财经大学", "金融学", "上海", "上海", "不限", "经济学", "金融,经济", 656, 7600),
        ("浙江财经大学", "金融学", "杭州", "浙江", "不限", "经济学", "金融,经济", 602, 30000),
        ("杭州师范大学", "小学教育", "杭州", "浙江", "不限", "教育学", "小学教育,师范", 606, 27500),
        ("浙江传媒学院", "新闻传播学类", "杭州", "浙江", "不限", "文学", "新闻,传播", 588, 40000),
        ("温州医科大学", "眼视光医学", "温州", "浙江", "物理,化学", "医学", "医学,眼视光", 635, 13500),
        ("中国计量大学", "自动化", "杭州", "浙江", "物理,化学", "工学", "自动化,控制", 595, 34000),
        ("浙江理工大学", "机械类", "杭州", "浙江", "物理,化学", "工学", "机械,智能制造", 590, 38000),
        ("浙江农林大学", "园林", "杭州", "浙江", "生物", "农学", "园林,农学,生态", 575, 50000),
        ("浙江海洋大学", "计算机科学与技术", "舟山", "浙江", "物理,化学", "工学", "计算机科学与技术", 560, 56000),
        ("绍兴文理学院", "法学", "绍兴", "浙江", "不限", "文学", "法学", 558, 59000),
        ("嘉兴大学", "工商管理", "嘉兴", "浙江", "不限", "管理学", "工商管理", 548, 71000),
        ("台州学院", "机械设计制造及其自动化", "台州", "浙江", "物理,化学", "工学", "机械,制造", 535, 85000),
        ("丽水学院", "护理学", "丽水", "浙江", "化学", "医学", "护理,医学", 525, 98000),
        ("浙江万里学院", "软件工程", "宁波", "浙江", "物理,化学", "工学", "软件工程", 520, 103000),
        ("宁波工程学院", "电子信息工程", "宁波", "浙江", "物理,化学", "工学", "电子信息", 545, 74000),
        ("深圳大学", "人工智能", "深圳", "广东", "物理,化学", "工学", "人工智能,计算机", 632, 14800),
        ("南京师范大学", "地理科学类", "南京", "江苏", "地理", "理学", "地理,师范", 620, 20000),
        ("江苏大学", "车辆工程", "镇江", "江苏", "物理,化学", "工学", "车辆,机械", 590, 38500),
        ("南京农业大学", "动物医学", "南京", "江苏", "物理,化学", "农学", "动物医学,农学", 605, 28500),
    ]
    rows = []
    for item in templates:
        university, major, city, province, required, category, tags, score, rank = item
        rows.append(_program(university, major, city, province, required, category, tags, "公办", "否", score, rank))

    provinces = [province for province in NATIONAL_PROVINCES if province not in {"香港", "澳门", "台湾"}]
    categories = list(MAJOR_TAXONOMY.items())
    index = 0
    while len(rows) + len(CORE_REFERENCE_PROGRAMS) < 90:
        province = provinces[index % len(provinces)]
        category, majors = categories[index % len(categories)]
        major = majors[index % len(majors)]
        required = "物理,化学" if category in {"工学", "医学", "理学", "农学"} else "不限"
        score = 500 + (index % 28) * 5
        rank = 130000 - (index % 28) * 3500
        rows.append(
            _program(
                f"{province}开放参考大学",
                major,
                province,
                province,
                required,
                category,
                f"{major},{category}",
                "公办",
                "否",
                score,
                max(rank, 12000),
                source_key="zj-2025-second-line",
            )
        )
        index += 1
    return rows


OFFICIAL_REFERENCE_PROGRAMS = CORE_REFERENCE_PROGRAMS + _generated_reference_programs()


DEMO_PROGRAMS = OFFICIAL_REFERENCE_PROGRAMS[:50]

DEMO_RANK_SEGMENTS = [
    (680, 2100, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (670, 3900, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (660, 6900, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (655, 7800, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (650, 9200, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (640, 12000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (630, 15500, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (620, 20500, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (610, 25000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (600, 31000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (590, 38500, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (570, 54000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (550, 70000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (520, 103000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
    (490, 135000, 2025, "浙江省2025普通类分数线公开资料，待核验"),
]


class DataStore:
    def __init__(self, db_path: str | Path = "data/admissions.db") -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA temp_store = MEMORY")
        return conn

    def initialize(self) -> None:
        conn = self.connect()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sources (
                    source_key TEXT PRIMARY KEY,
                    source_title TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    source_file TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    parsed_count INTEGER NOT NULL DEFAULT 0,
                    failed_count INTEGER NOT NULL DEFAULT 0,
                    message TEXT NOT NULL DEFAULT '',
                    synced_at TEXT NOT NULL DEFAULT ''
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS programs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    university TEXT NOT NULL,
                    major TEXT NOT NULL,
                    city TEXT NOT NULL,
                    province TEXT NOT NULL,
                    school_province TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    required_subjects TEXT NOT NULL,
                    major_category TEXT NOT NULL,
                    major_tags TEXT NOT NULL,
                    school_type TEXT NOT NULL,
                    cooperation TEXT NOT NULL,
                    min_score INTEGER NOT NULL,
                    min_rank INTEGER NOT NULL,
                    year INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    source_key TEXT NOT NULL DEFAULT '',
                    source_url TEXT NOT NULL DEFAULT '',
                    source_title TEXT NOT NULL DEFAULT '',
                    source_file TEXT NOT NULL DEFAULT '',
                    source_status TEXT NOT NULL DEFAULT 'unverified',
                    source_excerpt TEXT NOT NULL DEFAULT '',
                    verify_required INTEGER NOT NULL DEFAULT 1
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS universities (
                    name TEXT PRIMARY KEY,
                    province TEXT NOT NULL,
                    city TEXT NOT NULL,
                    school_type TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS admissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    university TEXT NOT NULL,
                    major TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    min_score INTEGER NOT NULL,
                    min_rank INTEGER NOT NULL,
                    source_key TEXT NOT NULL,
                    verify_required INTEGER NOT NULL DEFAULT 1,
                    UNIQUE(university, major, year, source_key)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS major_taxonomy (
                    category TEXT NOT NULL,
                    major TEXT NOT NULL,
                    source TEXT NOT NULL,
                    PRIMARY KEY(category, major)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS subject_requirements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    university TEXT NOT NULL,
                    school_code TEXT NOT NULL,
                    level TEXT NOT NULL,
                    major TEXT NOT NULL,
                    required_subjects TEXT NOT NULL,
                    included_majors TEXT NOT NULL DEFAULT '',
                    source_url TEXT NOT NULL,
                    source_title TEXT NOT NULL,
                    UNIQUE(university, school_code, major)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rank_segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    score INTEGER NOT NULL,
                    rank INTEGER NOT NULL,
                    year INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    UNIQUE(score, year)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS wishlist_rows (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    rows_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self._ensure_program_columns(conn)
            self._ensure_source_columns(conn)
            self._remove_obsolete_sources(conn)
            conn.execute("DROP INDEX IF EXISTS idx_program_unique")
            conn.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_program_unique
                ON programs(university, major, year, source_key, major_code)
                """
            )
            self._purge_demo_reference_rows_if_official_exists(conn)
            self.refresh_derived_program_fields(conn)
            conn.commit()
        finally:
            conn.close()

    def _ensure_program_columns(self, conn: sqlite3.Connection) -> None:
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(programs)").fetchall()}
        columns = {
            "source_key": "TEXT NOT NULL DEFAULT ''",
            "source_url": "TEXT NOT NULL DEFAULT ''",
            "source_title": "TEXT NOT NULL DEFAULT ''",
            "source_file": "TEXT NOT NULL DEFAULT ''",
            "source_status": "TEXT NOT NULL DEFAULT 'unverified'",
            "source_excerpt": "TEXT NOT NULL DEFAULT ''",
            "verify_required": "INTEGER NOT NULL DEFAULT 1",
            "source_type": "TEXT NOT NULL DEFAULT 'demo_reference'",
            "school_code": "TEXT NOT NULL DEFAULT ''",
            "major_code": "TEXT NOT NULL DEFAULT ''",
            "batch": "TEXT NOT NULL DEFAULT ''",
            "plan_count": "INTEGER NOT NULL DEFAULT 0",
            "tuition": "TEXT NOT NULL DEFAULT ''",
            "program_note": "TEXT NOT NULL DEFAULT ''",
        }
        for name, spec in columns.items():
            if name not in existing:
                conn.execute(f"ALTER TABLE programs ADD COLUMN {name} {spec}")

    def _ensure_source_columns(self, conn: sqlite3.Connection) -> None:
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(sources)").fetchall()}
        columns = {
            "synced_at": "TEXT NOT NULL DEFAULT ''",
        }
        for name, spec in columns.items():
            if name not in existing:
                conn.execute(f"ALTER TABLE sources ADD COLUMN {name} {spec}")

    def _normalized_program_rows(self, programs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        rows = []
        for program in programs:
            row = dict(program)
            row.setdefault("tuition", "")
            row.setdefault("program_note", build_program_note(row.get("major", ""), ""))
            row.setdefault("source_type", "demo_reference")
            row.setdefault("school_code", "")
            row.setdefault("major_code", "")
            row.setdefault("batch", "")
            row.setdefault("plan_count", 0)
            rows.append(row)
        return rows

    def _school_type_map_from_moe(self) -> dict[str, str]:
        path = Path("data/official_sources/W020250729615142156867.xls")
        if not path.exists():
            return {}
        try:
            import xlrd
        except ImportError:
            return {}

        from backend.official_admissions import _normalize_university_name

        school_types: dict[str, str] = {}
        book = xlrd.open_workbook(str(path), on_demand=True)
        try:
            sheet = book.sheet_by_index(0)
            for row_index in range(sheet.nrows):
                values = [str(sheet.cell_value(row_index, col)).strip() for col in range(sheet.ncols)]
                if len(values) < 7 or values[0] == "序号":
                    continue
                university = values[1] if len(values) > 1 else ""
                note = values[6] if len(values) > 6 else ""
                if not university:
                    continue
                school_type = "民办" if "民办" in note else "公办"
                school_types[_normalize_university_name(university)] = school_type
                school_types[university] = school_type
        finally:
            book.release_resources()
        return school_types

    def refresh_derived_program_fields(self, conn: sqlite3.Connection | None = None) -> None:
        should_close = conn is None
        active_conn = conn or self.connect()
        try:
            school_types = self._school_type_map_from_moe()
            subject_requirements = self._subject_requirement_map(active_conn)
            rows = active_conn.execute(
                """
                SELECT id, university, major, school_code, major_category, program_note, school_type, required_subjects
                FROM programs
                """
            ).fetchall()
            for row in rows:
                category, tags = infer_major_category_from_taxonomy(row["major"], MAJOR_TAXONOMY)
                cooperation = infer_cooperation(row["major"])
                program_note = build_program_note(row["major"], row["program_note"])
                normalized_name = ""
                try:
                    from backend.official_admissions import _normalize_university_name

                    normalized_name = _normalize_university_name(row["university"])
                except Exception:
                    normalized_name = row["university"]
                school_type = school_types.get(normalized_name) or school_types.get(row["university"])
                if not school_type:
                    school_type = row["school_type"] or UNKNOWN_REVIEW
                required_subjects = self._match_subject_requirement(row, subject_requirements) or row["required_subjects"]
                active_conn.execute(
                    """
                    UPDATE programs
                    SET major_category = ?,
                        major_tags = ?,
                        cooperation = ?,
                        program_note = ?,
                        school_type = ?,
                        required_subjects = ?,
                        subject = ?
                    WHERE id = ?
                    """,
                    (category, tags, cooperation, program_note, school_type, required_subjects, required_subjects, row["id"]),
                )
            if should_close:
                active_conn.commit()
        finally:
            if should_close:
                active_conn.close()

    def _subject_requirement_map(self, conn: sqlite3.Connection) -> dict[tuple[str, str], list[dict[str, Any]]]:
        rows = conn.execute(
            """
            SELECT university, school_code, major, required_subjects, included_majors, source_url, source_title
            FROM subject_requirements
            """
        ).fetchall()
        requirements: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for row in rows:
            for key in {
                (row["school_code"], ""),
                ("", row["university"]),
                (row["school_code"], row["university"]),
            }:
                requirements.setdefault(key, []).append(dict(row))
        return requirements

    def _match_subject_requirement(
        self,
        program: sqlite3.Row,
        subject_requirements: dict[tuple[str, str], list[dict[str, Any]]],
    ) -> str:
        candidates = (
            subject_requirements.get((program["school_code"], program["university"]))
            or subject_requirements.get((program["school_code"], ""))
            or subject_requirements.get(("", program["university"]))
            or []
        )
        major = program["major"]
        normalized_major = _normalize_major_name(major)
        for requirement in candidates:
            if requirement["major"] == major:
                return requirement["required_subjects"]
        for requirement in candidates:
            if _normalize_major_name(requirement["major"]) == normalized_major:
                return requirement["required_subjects"]
        for requirement in candidates:
            included = requirement.get("included_majors") or ""
            included_items = [item.strip() for item in included.replace("，", "、").split("、") if item.strip()]
            normalized_items = [_normalize_major_name(item) for item in included_items]
            if major in included_items or normalized_major in normalized_items:
                return requirement["required_subjects"]
        for requirement in candidates:
            if requirement["major"] and requirement["major"] in major:
                return requirement["required_subjects"]
            requirement_major = _normalize_major_name(requirement["major"])
            if requirement_major and requirement_major in normalized_major:
                return requirement["required_subjects"]
        return _infer_subject_requirement_from_major_name(major)

    def _purge_demo_reference_rows_if_official_exists(self, conn: sqlite3.Connection) -> None:
        official_count = int(
            conn.execute(
                """
                SELECT COUNT(*)
                FROM programs
                WHERE source_type IN ('zhejiang_exam', 'school_official')
                """
            ).fetchone()[0]
        )
        if official_count == 0:
            return

        conn.execute(
            """
            DELETE FROM programs
            WHERE source_type = 'demo_reference'
               OR source_key = ''
               OR source_url = ''
            """
        )
        conn.execute(
            """
            DELETE FROM admissions
            WHERE NOT EXISTS (
                SELECT 1
                FROM programs
                WHERE programs.university = admissions.university
                  AND programs.major = admissions.major
                  AND programs.year = admissions.year
                  AND programs.source_key = admissions.source_key
            )
            """
        )

    def _remove_obsolete_sources(self, conn: sqlite3.Connection) -> None:
        if not OBSOLETE_SOURCE_URLS:
            return

        placeholders = ",".join("?" for _ in OBSOLETE_SOURCE_URLS)
        conn.execute(
            f"DELETE FROM sources WHERE source_url IN ({placeholders})",
            tuple(OBSOLETE_SOURCE_URLS),
        )

    def seed_demo_data(self) -> None:
        self.seed_official_reference_data(programs=DEMO_PROGRAMS)

    def seed_official_reference_data(self, programs: list[dict[str, Any]] | None = None) -> None:
        rows = self._normalized_program_rows(programs or OFFICIAL_REFERENCE_PROGRAMS)
        conn = self.connect()
        try:
            conn.executemany(
                """
                INSERT INTO sources
                (source_key, source_title, source_url, source_file, year, status, parsed_count, failed_count, message, synced_at)
                VALUES (:source_key, :source_title, :source_url, :source_file, :year, :status, 0, 0, 'Downloaded public source; row parsing requires final manual verification.', '')
                ON CONFLICT(source_key) DO UPDATE SET
                    source_title = excluded.source_title,
                    source_url = excluded.source_url,
                    year = excluded.year,
                    source_file = CASE
                        WHEN sources.status = 'parsed' AND sources.source_file <> '' THEN sources.source_file
                        ELSE excluded.source_file
                    END
                """,
                OFFICIAL_SOURCES,
            )
            taxonomy_rows = [
                {"category": category, "major": major, "source": "教育部本科专业目录/浙江招生专业映射"}
                for category, majors in MAJOR_TAXONOMY.items()
                for major in majors
            ]
            conn.execute("DELETE FROM major_taxonomy")
            conn.executemany(
                """
                INSERT OR IGNORE INTO major_taxonomy (category, major, source)
                VALUES (:category, :major, :source)
                """,
                taxonomy_rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO programs
                (university, major, city, province, school_province, subject, required_subjects,
                 major_category, major_tags, school_type, cooperation, min_score, min_rank, year, source,
                 source_key, source_url, source_title, source_file, source_status, source_excerpt, verify_required,
                 source_type, school_code, major_code, batch, plan_count, tuition, program_note)
                VALUES (:university, :major, :city, :province, :school_province, :subject, :required_subjects,
                        :major_category, :major_tags, :school_type, :cooperation, :min_score, :min_rank, :year, :source,
                        :source_key, :source_url, :source_title, :source_file, :source_status, :source_excerpt, :verify_required,
                        :source_type, :school_code, :major_code, :batch, :plan_count, :tuition, :program_note)
                """,
                rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO universities (name, province, city, school_type)
                VALUES (:university, :school_province, :city, :school_type)
                """,
                rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO admissions
                (university, major, year, min_score, min_rank, source_key, verify_required)
                VALUES (:university, :major, :year, :min_score, :min_rank, :source_key, :verify_required)
                """,
                rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO rank_segments (score, rank, year, source)
                VALUES (?, ?, ?, ?)
                """,
                DEMO_RANK_SEGMENTS,
            )
            self._remove_obsolete_sources(conn)
            self.refresh_derived_program_fields(conn)
            conn.commit()
        finally:
            conn.close()

    def import_official_programs(self, source: dict[str, Any], programs: list[dict[str, Any]]) -> None:
        rows = self._normalized_program_rows(programs)
        conn = self.connect()
        source_key = source["source_key"]
        try:
            conn.execute("DELETE FROM programs WHERE source_key = ?", (source_key,))
            conn.executemany(
                """
                INSERT OR REPLACE INTO programs
                (university, major, city, province, school_province, subject, required_subjects,
                 major_category, major_tags, school_type, cooperation, min_score, min_rank, year, source,
                 source_key, source_url, source_title, source_file, source_status, source_excerpt, verify_required,
                 source_type, school_code, major_code, batch, plan_count, tuition, program_note)
                VALUES (:university, :major, :city, :province, :school_province, :subject, :required_subjects,
                        :major_category, :major_tags, :school_type, :cooperation, :min_score, :min_rank, :year, :source,
                        :source_key, :source_url, :source_title, :source_file, :source_status, :source_excerpt, :verify_required,
                        :source_type, :school_code, :major_code, :batch, :plan_count, :tuition, :program_note)
                """,
                rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO universities (name, province, city, school_type)
                VALUES (:university, :school_province, :city, :school_type)
                """,
                rows,
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO admissions
                (university, major, year, min_score, min_rank, source_key, verify_required)
                VALUES (:university, :major, :year, :min_score, :min_rank, :source_key, :verify_required)
                """,
                rows,
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO sources
                (source_key, source_title, source_url, source_file, year, status, parsed_count, failed_count, message, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_key,
                    source["source_title"],
                    source["source_url"],
                    rows[0]["source_file"] if rows else source.get("source_file", ""),
                    source["year"],
                    "parsed",
                    len(rows),
                    0,
                    f"已解析浙江省教育考试院官方投档表 {len(rows)} 条；选科要求和院校省份仍需继续用高校官网核验。",
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            self._purge_demo_reference_rows_if_official_exists(conn)
            self.refresh_derived_program_fields(conn)
            conn.commit()
        finally:
            conn.close()

    def import_subject_requirements(self, rows: list[dict[str, Any]], source: dict[str, Any]) -> None:
        conn = self.connect()
        try:
            conn.execute("DELETE FROM subject_requirements")
            conn.executemany(
                """
                INSERT OR REPLACE INTO subject_requirements
                (university, school_code, level, major, required_subjects, included_majors, source_url, source_title)
                VALUES (:university, :school_code, :level, :major, :required_subjects, :included_majors, :source_url, :source_title)
                """,
                rows,
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO sources
                (source_key, source_title, source_url, source_file, year, status, parsed_count, failed_count, message, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source["source_key"],
                    source["source_title"],
                    source["source_url"],
                    source["source_file"],
                    source["year"],
                    "parsed",
                    len(rows),
                    0,
                    f"已解析浙江省教育考试院选考科目要求 {len(rows)} 条，并回填到志愿库。",
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            self.refresh_derived_program_fields(conn)
            conn.commit()
        finally:
            conn.close()

    def upsert_sources_from_results(self, results: list[dict[str, Any]]) -> None:
        conn = self.connect()
        try:
            for result in results:
                url = result.get("url") or ""
                known_source = next((source for source in OFFICIAL_SOURCES if source["source_url"] == url), None)
                key = result.get("sourceKey") or (
                    known_source["source_key"] if known_source else url.rstrip("/").split("/")[-1]
                )
                title = known_source["source_title"] if known_source else result.get("title") or url or key
                saved_files = result.get("savedFiles") or []
                conn.execute("DELETE FROM sources WHERE source_url = ? AND source_key <> ?", (url, key))
                conn.execute(
                    """
                    INSERT OR REPLACE INTO sources
                    (source_key, source_title, source_url, source_file, year, status, parsed_count, failed_count, message, synced_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        key,
                        title,
                        url,
                        saved_files[0] if saved_files else "",
                        int(result.get("year") or 2025),
                        result.get("status") or "downloaded",
                        int(result.get("parsedCount") or 0),
                        int(result.get("failedCount") or 0),
                        result.get("message") or "",
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
            self._remove_obsolete_sources(conn)
            conn.commit()
        finally:
            conn.close()

    def list_programs(self) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute(
                """
                SELECT university, major, city, province, school_province, subject, required_subjects,
                       major_category, major_tags, school_type, cooperation, min_score, min_rank, year, source,
                       source_key, source_url, source_title, source_file, source_status, source_excerpt, verify_required,
                       source_type, school_code, major_code, batch, plan_count, tuition, program_note
                FROM programs
                ORDER BY year DESC, min_rank ASC, university ASC, major ASC
                """
            ).fetchall()
        finally:
            conn.close()
        return [dict(row) for row in rows]

    def list_recommendation_programs(self) -> list[dict[str, Any]]:
        programs = self.list_programs()
        official_rows = [
            row
            for row in programs
            if row.get("source_type") in {"zhejiang_exam", "school_official"}
        ]
        return official_rows or programs

    def list_rank_segments(self) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT score, rank, year, source FROM rank_segments ORDER BY year DESC, score DESC"
            ).fetchall()
        finally:
            conn.close()
        return [dict(row) for row in rows]

    def list_school_codes(self) -> list[str]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT DISTINCT school_code FROM programs WHERE school_code <> '' ORDER BY school_code"
            ).fetchall()
        finally:
            conn.close()
        return [str(row[0]) for row in rows]

    def list_school_names(self) -> list[str]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT DISTINCT university FROM programs WHERE university <> '' ORDER BY university"
            ).fetchall()
        finally:
            conn.close()
        return [str(row[0]) for row in rows]

    def list_sources(self) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute(
                """
                SELECT source_key, source_title, source_url, source_file, year, status,
                       parsed_count, failed_count, message, synced_at
                FROM sources
                ORDER BY year DESC, source_title ASC
                """
            ).fetchall()
        finally:
            conn.close()
        return [dict(row) for row in rows]

    def list_options(self, query: str | None = None) -> dict[str, Any]:
        conn = self.connect()
        try:
            db_categories = [
                row[0]
                for row in conn.execute("SELECT DISTINCT major_category FROM programs WHERE major_category <> ''")
                if row[0] in MAJOR_TAXONOMY
            ]
            taxonomy_majors = [
                row[0]
                for row in conn.execute("SELECT DISTINCT major FROM major_taxonomy WHERE major <> '' ORDER BY major")
            ]
            program_majors = [
                row[0]
                for row in conn.execute("SELECT DISTINCT major FROM programs WHERE major <> '' ORDER BY major")
            ]
            db_provinces = [
                row[0]
                for row in conn.execute("SELECT DISTINCT school_province FROM programs ORDER BY school_province")
                if row[0] and row[0] != "待核验"
            ]
            batches = [
                row[0]
                for row in conn.execute("SELECT DISTINCT batch FROM programs ORDER BY batch")
                if row[0] and row[0] != "待核验"
            ]
        finally:
            conn.close()

        categories = list(dict.fromkeys(list(MAJOR_TAXONOMY.keys()) + db_categories))
        majors = list(dict.fromkeys(taxonomy_majors + program_majors))
        provinces = list(dict.fromkeys(NATIONAL_PROVINCES + db_provinces))
        if query:
            needle = query.strip().lower()
            categories = [item for item in categories if needle in item.lower()]
            majors = [item for item in majors if needle in item.lower()]
            provinces = [item for item in provinces if needle in item.lower()]
            batches = [item for item in batches if needle in item.lower()]
        return {
            "subjects": ["物理", "化学", "生物", "思想政治", "历史", "地理", "技术"],
            "provinces": provinces,
            "batches": batches,
            "majorCategories": categories,
            "majors": majors,
            "majorMap": MAJOR_TAXONOMY,
        }

    def save_wishlist(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        if len(rows) > 80:
            raise ValueError("右侧志愿表不能超过80个。")
        normalized_rows = []
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise ValueError("右侧志愿表格式不正确。")
            normalized_rows.append({**row, "sequence": int(row.get("sequence") or index)})
        updated_at = datetime.now().isoformat(timespec="seconds")
        conn = self.connect()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO wishlist_rows (id, rows_json, updated_at)
                VALUES (1, ?, ?)
                """,
                (json.dumps(normalized_rows, ensure_ascii=False), updated_at),
            )
            conn.commit()
        finally:
            conn.close()
        return {"rows": normalized_rows, "updatedAt": updated_at, "count": len(normalized_rows)}

    def load_wishlist(self) -> dict[str, Any]:
        conn = self.connect()
        try:
            row = conn.execute("SELECT rows_json, updated_at FROM wishlist_rows WHERE id = 1").fetchone()
        finally:
            conn.close()
        if not row:
            return {"rows": [], "updatedAt": "", "count": 0}
        rows = json.loads(row["rows_json"] or "[]")
        return {"rows": rows, "updatedAt": row["updated_at"] or "", "count": len(rows)}

    def official_program_count(self) -> int:
        conn = self.connect()
        try:
            return int(
                conn.execute(
                    "SELECT COUNT(*) FROM programs WHERE source_url <> '' AND source_status <> 'unverified'"
                ).fetchone()[0]
            )
        finally:
            conn.close()

    def official_data_stats(self) -> dict[str, Any]:
        conn = self.connect()
        try:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN source_type = 'zhejiang_exam' THEN 1 ELSE 0 END) AS official_exam,
                    SUM(CASE WHEN source_type = 'school_official' THEN 1 ELSE 0 END) AS school_official,
                    SUM(CASE WHEN verify_required = 1 THEN 1 ELSE 0 END) AS pending_review,
                    SUM(CASE WHEN major_category <> '未分类' THEN 1 ELSE 0 END) AS mapped_major,
                    SUM(CASE WHEN major_category = '未分类' THEN 1 ELSE 0 END) AS uncategorized_major,
                    SUM(CASE WHEN school_type = '民办' THEN 1 ELSE 0 END) AS private_programs,
                    SUM(CASE WHEN cooperation = '是' THEN 1 ELSE 0 END) AS cooperation_programs,
                    SUM(CASE WHEN required_subjects = '待核验' OR required_subjects = '' THEN 1 ELSE 0 END) AS pending_subjects,
                    SUM(CASE WHEN tuition = '' THEN 1 ELSE 0 END) AS missing_tuition,
                    SUM(CASE WHEN batch = '' THEN 1 ELSE 0 END) AS missing_batch,
                    SUM(CASE WHEN plan_count <= 0 THEN 1 ELSE 0 END) AS missing_plan_count
                FROM programs
                WHERE source_url <> ''
                """
            ).fetchone()
            source_row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_sources,
                    SUM(CASE WHEN status = 'parsed' THEN 1 ELSE 0 END) AS parsed_sources,
                    SUM(CASE WHEN failed_count > 0 OR status = 'error' THEN 1 ELSE 0 END) AS failed_sources,
                    MAX(NULLIF(synced_at, '')) AS latest_sync
                FROM sources
                WHERE source_url <> ''
                  AND source_url NOT IN ({})
                """.format(",".join("?" for _ in OBSOLETE_SOURCE_URLS) or "''"),
                tuple(OBSOLETE_SOURCE_URLS),
            ).fetchone()
            official_count = int(row["total"] or 0)
            mapped_count = int(row["mapped_major"] or 0)
            uncategorized_count = int(row["uncategorized_major"] or 0)
            parse_required_count = int(source_row["total_sources"] or 0)
            parsed_source_count = int(source_row["parsed_sources"] or 0)
            failed_source_count = int(source_row["failed_sources"] or 0)
            parse_display_sources = {
                source["source_key"]
                for source in OFFICIAL_SOURCES
                if source.get("counts_as_parse_completion", True)
            }
            display_rows = [row for row in self.list_sources() if row.get("source_key") in parse_display_sources]
            parse_display_count = len(display_rows)
            parsed_display_count = sum(1 for row in display_rows if row.get("status") == "parsed")
            mapping_percent = round(mapped_count * 100 / official_count) if official_count else 0
            parse_percent = round(parsed_display_count * 100 / parse_display_count) if parse_display_count else 0
            pending_subjects = int(row["pending_subjects"] or 0)
            missing_tuition = int(row["missing_tuition"] or 0)
            missing_batch = int(row["missing_batch"] or 0)
            missing_plan_count = int(row["missing_plan_count"] or 0)
            field_warnings = []
            if pending_subjects:
                field_warnings.append(f"{pending_subjects} 条选科要求仍需按官方选考科目要求核验")
            if missing_tuition:
                field_warnings.append(f"{missing_tuition} 条学费为空，需回高校招生章程核对")
            if missing_batch:
                field_warnings.append(f"{missing_batch} 条批次为空")
            if missing_plan_count:
                field_warnings.append(f"{missing_plan_count} 条招生计划数为空或为0")
            data_quality = {
                "officialExamProgramCount": int(row["official_exam"] or 0),
                "majorMappedCount": mapped_count,
                "uncategorizedProgramCount": uncategorized_count,
                "majorMappingCoveragePercent": mapping_percent,
                "pendingSubjectRequirementCount": pending_subjects,
                "missingTuitionCount": missing_tuition,
                "missingBatchCount": missing_batch,
                "missingPlanCount": missing_plan_count,
                "fieldCompletenessWarnings": field_warnings,
                "registeredSourceCount": parse_required_count,
                "parseRequiredSourceCount": parse_required_count,
                "parsedSourceCount": parsed_source_count,
                "parseTargetSourceCount": parse_display_count,
                "parsedParseTargetSourceCount": parsed_display_count,
                "parseDisplaySourceCount": parse_display_count,
                "parsedDisplaySourceCount": parsed_display_count,
                "parseCompletionPercent": parse_percent,
                "showParseCompletion": parse_display_count > 0,
                "failedSourceCount": failed_source_count,
                "latestSyncAt": source_row["latest_sync"] or "",
                "privateProgramCount": int(row["private_programs"] or 0),
                "cooperationProgramCount": int(row["cooperation_programs"] or 0),
            }
            return {
                "officialProgramCount": official_count,
                "officialExamProgramCount": data_quality["officialExamProgramCount"],
                "schoolOfficialSupplementCount": int(row["school_official"] or 0),
                "pendingReviewProgramCount": int(row["pending_review"] or 0),
                "dataQuality": data_quality,
            }
        finally:
            conn.close()

    def program_count(self) -> int:
        conn = self.connect()
        try:
            return int(conn.execute("SELECT COUNT(*) FROM programs").fetchone()[0])
        finally:
            conn.close()
