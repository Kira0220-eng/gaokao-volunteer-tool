from __future__ import annotations

import re
from typing import Any

from backend.official_major_categories import infer_official_major_category


UNKNOWN_REVIEW = "待核验"


def text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def normalize_school_name(university: str) -> str:
    normalized = re.sub(r"\([^()]*\)", "", text(university))
    normalized = re.sub(r"[（][^（）]*[）]", "", normalized)
    return re.sub(r"\s+", "", normalized)


def normalized_major_name(major: str) -> str:
    clean = re.sub(r"\s+", "", text(major))
    return clean.replace("（", "(").replace("）", ")")


def base_major_name(major: str) -> str:
    clean = normalized_major_name(major)
    return re.sub(r"\([^()]*\)", "", clean)


def infer_cooperation(major: str) -> str:
    clean = normalized_major_name(major)
    cooperation_keywords = [
        "中外合作办学",
        "合作办学",
        "中外合作",
        "中美合作",
        "中英合作",
        "中法合作",
        "中德合作",
        "中韩合作",
        "中澳合作",
        "中加合作",
        "双证",
    ]
    return "是" if any(keyword in clean for keyword in cooperation_keywords) else "否"


def build_program_note(major: str, existing_note: str = "") -> str:
    notes: list[str] = []
    existing = text(existing_note)
    if existing:
        notes.append(existing)
    if infer_cooperation(major) == "是":
        notes.append("专业名称含中外合作/合作办学信息，需核对学费、培养模式和证书。")
    notes.append("当前投档表未提供学费、选考要求和专业备注，请以高校招生章程和选考要求表为准。")
    return "；".join(dict.fromkeys(note for note in notes if note))


def fallback_major_category(clean_major: str) -> str:
    category, _tags = infer_official_major_category(clean_major)
    return category


def infer_major_category_from_taxonomy(
    major: str,
    taxonomy: dict[str, list[str]],
) -> tuple[str, str]:
    return infer_official_major_category(major)
