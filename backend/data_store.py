from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


DEMO_PROGRAMS = [
    ("浙江大学城市学院", "计算机类", "杭州", "浙江", "物理", "公办", "否", 610, 18000, 2025, "示例数据，待官方核验"),
    ("宁波理工学院", "计算机科学与技术", "宁波", "浙江", "物理", "公办", "否", 590, 28000, 2025, "示例数据，待官方核验"),
    ("杭州电子科技大学", "软件工程", "杭州", "浙江", "物理", "公办", "否", 625, 14500, 2025, "示例数据，待官方核验"),
    ("浙江工业大学", "自动化", "杭州", "浙江", "物理", "公办", "否", 615, 17000, 2025, "示例数据，待官方核验"),
    ("浙江师范大学", "小学教育", "金华", "浙江", "不限", "公办", "否", 600, 25500, 2025, "示例数据，待官方核验"),
    ("温州医科大学", "临床医学", "温州", "浙江", "物理", "公办", "否", 620, 15000, 2025, "示例数据，待官方核验"),
    ("浙江工商大学", "工商管理类", "杭州", "浙江", "不限", "公办", "否", 585, 33000, 2025, "示例数据，待官方核验"),
    ("浙江海洋大学", "计算机科学与技术", "舟山", "浙江", "物理", "公办", "否", 560, 56000, 2025, "示例数据，待官方核验"),
    ("浙江树人学院", "计算机科学与技术", "杭州", "浙江", "物理", "民办", "否", 520, 78000, 2025, "示例数据，待官方核验"),
    ("宁波诺丁汉大学", "计算机科学", "宁波", "浙江", "物理", "中外合作", "是", 595, 29000, 2025, "示例数据，待官方核验"),
]


DEMO_RANK_SEGMENTS = [
    (650, 7000, 2025, "示例一分一段，待官方核验"),
    (630, 13000, 2025, "示例一分一段，待官方核验"),
    (610, 21000, 2025, "示例一分一段，待官方核验"),
    (600, 26000, 2025, "示例一分一段，待官方核验"),
    (590, 31000, 2025, "示例一分一段，待官方核验"),
    (570, 47000, 2025, "示例一分一段，待官方核验"),
    (550, 65000, 2025, "示例一分一段，待官方核验"),
    (520, 90000, 2025, "示例一分一段，待官方核验"),
    (490, 125000, 2025, "示例一分一段，待官方核验"),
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
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS programs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    university TEXT NOT NULL,
                    major TEXT NOT NULL,
                    city TEXT NOT NULL,
                    province TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    school_type TEXT NOT NULL,
                    cooperation TEXT NOT NULL,
                    min_score INTEGER NOT NULL,
                    min_rank INTEGER NOT NULL,
                    year INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    UNIQUE(university, major, year, source)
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
                    UNIQUE(score, year, source)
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
                INSERT OR IGNORE INTO programs
                (university, major, city, province, subject, school_type, cooperation, min_score, min_rank, year, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                DEMO_PROGRAMS,
            )
            conn.executemany(
                """
                INSERT OR IGNORE INTO rank_segments (score, rank, year, source)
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
                SELECT university, major, city, province, subject, school_type, cooperation,
                       min_score, min_rank, year, source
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
