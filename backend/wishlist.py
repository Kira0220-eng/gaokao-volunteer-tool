from __future__ import annotations

import csv
import io
from typing import Any

from backend.data_store import DEMO_PROGRAMS
from backend.recommender import subjects_satisfy_requirement


HEADER_ALIASES = {
    "院校": "university",
    "学校": "university",
    "大学": "university",
    "专业": "major",
    "省份": "school_province",
    "城市": "city",
}


def parse_wishlist_csv(content: bytes) -> list[dict[str, str]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    rows: list[dict[str, str]] = []
    for raw in reader:
        row: dict[str, str] = {}
        for key, value in raw.items():
            normalized = HEADER_ALIASES.get((key or "").strip(), (key or "").strip())
            row[normalized] = (value or "").strip()
        if row.get("university") or row.get("major"):
            rows.append(row)
    return rows


def _find_program(row: dict[str, str]) -> dict[str, Any] | None:
    university = row.get("university", "")
    major = row.get("major", "")
    province = row.get("school_province", "")
    for program in DEMO_PROGRAMS:
        if university and university not in program["university"]:
            continue
        if major and major not in program["major"]:
            continue
        if province and province != program["school_province"]:
            continue
        return program
    return None


def _tier_for_rank(user_rank: int, min_rank: int) -> str:
    gap = min_rank - user_rank
    if -12000 <= gap < -1500:
        return "冲刺"
    if -1500 <= gap <= 16000:
        return "稳妥"
    if 16000 < gap <= 90000:
        return "保底"
    return "超出当前分层"


def annotate_wishlist(rows: list[dict[str, str]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    user_rank = int(profile.get("rank") or 0)
    subjects = profile.get("subjects") or []
    annotated = []
    for index, row in enumerate(rows, start=1):
        program = _find_program(row)
        output = {
            "序号": index,
            "院校": row.get("university", ""),
            "专业": row.get("major", ""),
            "省份": row.get("school_province", ""),
            "院校代码": "",
            "专业代码": "",
            "批次": "",
            "计划数": "",
            "匹配状态": "未在当前数据库找到",
            "选考要求": "",
            "选科是否满足": "请回到官方来源核对",
            "学费": "",
            "备注": "",
            "往年最低分": "",
            "往年最低位次": "",
            "推荐梯度": "未匹配到当前数据库",
            "建议": "请核对院校名称、专业名称和官方招生计划；确认后再放入正式填报表。",
        }
        if program:
            satisfied = subjects_satisfy_requirement(subjects, program["required_subjects"])
            tier = _tier_for_rank(user_rank, int(program["min_rank"]))
            output.update(
                {
                    "院校": program["university"],
                    "专业": program["major"],
                    "省份": program["school_province"],
                    "院校代码": program.get("school_code", ""),
                    "专业代码": program.get("major_code", ""),
                    "批次": program.get("batch", ""),
                    "计划数": program.get("plan_count", ""),
                    "匹配状态": "已匹配示例数据库",
                    "选考要求": program["required_subjects"],
                    "选科是否满足": "满足" if satisfied else "不满足",
                    "学费": program.get("tuition", "") or "当前库暂无",
                    "备注": program.get("program_note", "") or "当前库暂无，正式填报前请回到高校招生章程核对。",
                    "往年最低分": program["min_score"],
                    "往年最低位次": program["min_rank"],
                    "推荐梯度": tier if satisfied else "不可报考",
                    "建议": "仅供参考，正式填报前请回到官方来源核对。" if satisfied else "当前选科不满足该专业示例选考要求。",
                }
            )
        annotated.append(output)
    return annotated


def annotated_to_csv(rows: list[dict[str, Any]]) -> str:
    headers = [
        "序号",
        "院校",
        "专业",
        "省份",
        "院校代码",
        "专业代码",
        "批次",
        "计划数",
        "匹配状态",
        "选考要求",
        "选科是否满足",
        "学费",
        "备注",
        "往年最低分",
        "往年最低位次",
        "推荐梯度",
        "建议",
    ]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()
