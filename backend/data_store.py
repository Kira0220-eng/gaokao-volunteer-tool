from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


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
) -> dict[str, Any]:
    return {
        "university": university,
        "major": major,
        "city": city,
        "province": school_province,
        "school_province": school_province,
        "required_subjects": required_subjects,
        "subject": required_subjects,
        "major_category": major_category,
        "major_tags": major_tags,
        "school_type": school_type,
        "cooperation": cooperation,
        "min_score": min_score,
        "min_rank": min_rank,
        "year": year,
        "source": "示例数据，待官方核验",
    }


DEMO_PROGRAMS = [
    _program("浙江大学", "工科试验班", "杭州", "浙江", "物理,化学", "工科类", "工科,自动化,电子,机械", "公办", "否", 668, 4300),
    _program("浙江大学", "医学试验班", "杭州", "浙江", "物理,化学", "医学类", "临床医学,医学", "公办", "否", 670, 3900),
    _program("上海交通大学", "电子信息类", "上海", "上海", "物理,化学", "工科类", "电子信息,计算机", "公办", "否", 681, 1900),
    _program("复旦大学", "经济管理试验班", "上海", "上海", "不限", "经济类", "经济,管理,金融", "公办", "否", 680, 2100),
    _program("南京大学", "计算机科学与技术", "南京", "江苏", "物理,化学", "计算机类", "计算机科学与技术,软件", "公办", "否", 672, 3600),
    _program("中国科学技术大学", "理科试验班", "合肥", "安徽", "物理,化学", "理学类", "数学,物理,化学", "公办", "否", 674, 3200),
    _program("北京航空航天大学", "计算机类", "北京", "北京", "物理,化学", "计算机类", "计算机,人工智能,软件", "公办", "否", 666, 5200),
    _program("同济大学", "工科试验班", "上海", "上海", "物理,化学", "工科类", "土木,智能制造,工科", "公办", "否", 660, 6900),
    _program("华东师范大学", "教育学类", "上海", "上海", "不限", "师范教育类", "教育,师范", "公办", "否", 645, 10500),
    _program("浙江工业大学", "计算机科学与技术", "杭州", "浙江", "物理,化学", "计算机类", "计算机科学与技术", "公办", "否", 625, 17000),
    _program("杭州电子科技大学", "软件工程", "杭州", "浙江", "物理,化学", "计算机类", "软件工程,计算机", "公办", "否", 622, 18500),
    _program("宁波大学", "临床医学", "宁波", "浙江", "物理,化学", "医学类", "临床医学,医学", "公办", "否", 618, 20500),
    _program("浙江师范大学", "汉语言文学", "金华", "浙江", "不限", "文史法类", "中文,文学,师范", "公办", "否", 610, 25000),
    _program("浙江工商大学", "会计学", "杭州", "浙江", "不限", "管理类", "会计,财务,管理", "公办", "否", 604, 28500),
    _program("温州医科大学", "眼视光医学", "温州", "浙江", "物理,化学", "医学类", "医学,眼视光", "公办", "否", 635, 13500),
    _program("中国计量大学", "自动化", "杭州", "浙江", "物理,化学", "工科类", "自动化,控制", "公办", "否", 595, 34000),
    _program("浙江理工大学", "机械类", "杭州", "浙江", "物理,化学", "工科类", "机械,智能制造", "公办", "否", 590, 38000),
    _program("杭州师范大学", "小学教育", "杭州", "浙江", "不限", "师范教育类", "小学教育,师范", "公办", "否", 606, 27500),
    _program("浙江财经大学", "金融学", "杭州", "浙江", "不限", "经济类", "金融,经济", "公办", "否", 602, 30000),
    _program("浙江农林大学", "园林", "杭州", "浙江", "生物", "农学类", "园林,农学,生态", "公办", "否", 575, 50000),
    _program("浙江海洋大学", "计算机科学与技术", "舟山", "浙江", "物理,化学", "计算机类", "计算机科学与技术", "公办", "否", 560, 56000),
    _program("湖州师范学院", "数学与应用数学", "湖州", "浙江", "物理,化学", "理学类", "数学,师范", "公办", "否", 555, 62000),
    _program("绍兴文理学院", "法学", "绍兴", "浙江", "不限", "文史法类", "法学", "公办", "否", 558, 59000),
    _program("嘉兴大学", "工商管理", "嘉兴", "浙江", "不限", "管理类", "工商管理", "公办", "否", 548, 71000),
    _program("台州学院", "机械设计制造及其自动化", "台州", "浙江", "物理,化学", "工科类", "机械,制造", "公办", "否", 535, 85000),
    _program("丽水学院", "护理学", "丽水", "浙江", "化学", "医学类", "护理,医学", "公办", "否", 525, 98000),
    _program("浙江万里学院", "软件工程", "宁波", "浙江", "物理,化学", "计算机类", "软件工程", "公办", "否", 520, 103000),
    _program("宁波工程学院", "电子信息工程", "宁波", "浙江", "物理,化学", "工科类", "电子信息", "公办", "否", 545, 74000),
    _program("上海大学", "信息工程", "上海", "上海", "物理,化学", "工科类", "信息工程,电子", "公办", "否", 638, 12500),
    _program("苏州大学", "软件工程", "苏州", "江苏", "物理,化学", "计算机类", "软件工程", "公办", "否", 635, 13800),
    _program("南京师范大学", "地理科学类", "南京", "江苏", "地理", "理学类", "地理,师范", "公办", "否", 620, 20000),
    _program("华南理工大学", "计算机类", "广州", "广东", "物理,化学", "计算机类", "计算机,软件", "公办", "否", 650, 9000),
    _program("中山大学", "临床医学", "广州", "广东", "物理,化学", "医学类", "临床医学", "公办", "否", 655, 7800),
    _program("北京师范大学", "心理学", "北京", "北京", "物理", "师范教育类", "心理学,教育", "公办", "否", 658, 7200),
    _program("中国政法大学", "法学", "北京", "北京", "不限", "文史法类", "法学", "公办", "否", 650, 9200),
    _program("上海财经大学", "金融学", "上海", "上海", "不限", "经济类", "金融,经济", "公办", "否", 656, 7600),
    _program("宁波诺丁汉大学", "计算机科学", "宁波", "浙江", "物理,化学", "计算机类", "计算机,中外合作", "中外合作", "是", 595, 31000),
    _program("温州肯恩大学", "经济学", "温州", "浙江", "不限", "经济类", "经济,中外合作", "中外合作", "是", 570, 54000),
    _program("浙江树人学院", "计算机科学与技术", "杭州", "浙江", "物理,化学", "计算机类", "计算机科学与技术", "民办", "否", 505, 125000),
    _program("宁波财经学院", "财务管理", "宁波", "浙江", "不限", "管理类", "财务管理,会计", "民办", "否", 500, 132000),
    _program("杭州医学院", "医学影像学", "杭州", "浙江", "物理,化学", "医学类", "医学影像,医学", "公办", "否", 565, 52000),
    _program("浙江中医药大学", "中医学", "杭州", "浙江", "化学", "医学类", "中医学,医学", "公办", "否", 592, 36500),
    _program("浙江传媒学院", "新闻传播学类", "杭州", "浙江", "不限", "文史法类", "新闻,传播", "公办", "否", 588, 40000),
    _program("浙江科技大学", "数据科学与大数据技术", "杭州", "浙江", "物理,化学", "计算机类", "数据科学,大数据", "公办", "否", 575, 50000),
    _program("上海理工大学", "数据科学与大数据技术", "上海", "上海", "物理,化学", "计算机类", "大数据,计算机", "公办", "否", 610, 24500),
    _program("江苏大学", "车辆工程", "镇江", "江苏", "物理,化学", "工科类", "车辆,机械", "公办", "否", 590, 38500),
    _program("广东外语外贸大学", "国际经济与贸易", "广州", "广东", "不限", "经济类", "国际贸易,经济", "公办", "否", 600, 31500),
    _program("北京林业大学", "园林", "北京", "北京", "生物", "农学类", "园林,生态", "公办", "否", 618, 21000),
    _program("南京农业大学", "动物医学", "南京", "江苏", "物理,化学", "农学类", "动物医学,农学", "公办", "否", 605, 28500),
    _program("深圳大学", "人工智能", "深圳", "广东", "物理,化学", "计算机类", "人工智能,计算机", "公办", "否", 632, 14800),
]


DEMO_RANK_SEGMENTS = [
    (680, 2100, 2025, "示例一分一段，待官方核验"),
    (670, 3900, 2025, "示例一分一段，待官方核验"),
    (660, 6900, 2025, "示例一分一段，待官方核验"),
    (655, 7800, 2025, "示例一分一段，待官方核验"),
    (650, 9200, 2025, "示例一分一段，待官方核验"),
    (640, 12000, 2025, "示例一分一段，待官方核验"),
    (630, 15500, 2025, "示例一分一段，待官方核验"),
    (620, 20500, 2025, "示例一分一段，待官方核验"),
    (610, 25000, 2025, "示例一分一段，待官方核验"),
    (600, 31000, 2025, "示例一分一段，待官方核验"),
    (590, 38500, 2025, "示例一分一段，待官方核验"),
    (570, 54000, 2025, "示例一分一段，待官方核验"),
    (550, 70000, 2025, "示例一分一段，待官方核验"),
    (520, 103000, 2025, "示例一分一段，待官方核验"),
    (490, 135000, 2025, "示例一分一段，待官方核验"),
]


class DataStore:
    def __init__(self, db_path: str | Path = "data/admissions.db") -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        conn = self.connect()
        try:
            conn.execute("DROP TABLE IF EXISTS programs")
            conn.execute("DROP TABLE IF EXISTS rank_segments")
            conn.execute(
                """
                CREATE TABLE programs (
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
                    source TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE rank_segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    score INTEGER NOT NULL,
                    rank INTEGER NOT NULL,
                    year INTEGER NOT NULL,
                    source TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def seed_demo_data(self) -> None:
        conn = self.connect()
        try:
            conn.executemany(
                """
                INSERT INTO programs
                (university, major, city, province, school_province, subject, required_subjects,
                 major_category, major_tags, school_type, cooperation, min_score, min_rank, year, source)
                VALUES (:university, :major, :city, :province, :school_province, :subject, :required_subjects,
                        :major_category, :major_tags, :school_type, :cooperation, :min_score, :min_rank, :year, :source)
                """,
                DEMO_PROGRAMS,
            )
            conn.executemany(
                """
                INSERT INTO rank_segments (score, rank, year, source)
                VALUES (?, ?, ?, ?)
                """,
                DEMO_RANK_SEGMENTS,
            )
            conn.commit()
        finally:
            conn.close()

    def list_programs(self) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute(
                """
                SELECT university, major, city, province, school_province, subject, required_subjects,
                       major_category, major_tags, school_type, cooperation, min_score, min_rank, year, source
                FROM programs
                ORDER BY year DESC, min_rank ASC
                """
            ).fetchall()
        finally:
            conn.close()
        return [dict(row) for row in rows]

    def list_rank_segments(self) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT score, rank, year, source FROM rank_segments ORDER BY year DESC, score DESC"
            ).fetchall()
        finally:
            conn.close()
        return [dict(row) for row in rows]

    def program_count(self) -> int:
        conn = self.connect()
        try:
            return int(conn.execute("SELECT COUNT(*) FROM programs").fetchone()[0])
        finally:
            conn.close()
