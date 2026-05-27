from __future__ import annotations

from typing import Any


TIERS = {
    "aspire": "冲刺",
    "stable": "稳妥",
    "safe": "保底",
}


def _text(value: Any) -> str:
    return str(value or "").strip()


def _list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = _text(value)
    if not text:
        return []
    return [item.strip() for item in text.replace("，", ",").split(",") if item.strip()]


def _bool_value(value: Any, default: bool = True) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "是", "允许"}


def subjects_satisfy_requirement(selected_subjects: list[str], required_subjects: Any) -> bool:
    required = _list(required_subjects)
    if not required or required == ["不限"] or "不限" in required:
        return True
    selected = set(selected_subjects)
    return set(required).issubset(selected)


def _matches_province(program: dict[str, Any], provinces: list[str]) -> bool:
    if not provinces:
        return True
    return _text(program.get("school_province") or program.get("province")) in provinces


def _matches_major(program: dict[str, Any], categories: list[str], majors: list[str]) -> bool:
    if not categories and not majors:
        return True
    category = _text(program.get("major_category"))
    major = _text(program.get("major"))
    tags = _text(program.get("major_tags"))
    if categories and category in categories:
        return True
    return any(keyword and (keyword in major or keyword in tags) for keyword in majors)


def _rank_gap(user_rank: int, program_rank: int) -> int:
    return program_rank - user_rank


def _tier_for_gap(gap: int) -> str | None:
    if -12000 <= gap < -1500:
        return "aspire"
    if -1500 <= gap <= 16000:
        return "stable"
    if 16000 < gap <= 90000:
        return "safe"
    return None


def _reason_for(tier: str, user_rank: int, program: dict[str, Any], relaxed: bool) -> str:
    rank = int(program["min_rank"])
    prefix = "已放宽部分省份或专业筛选；" if relaxed else ""
    if tier == "aspire":
        return f"{prefix}往年最低位次约 {rank}，比当前位次更靠前，属于冲刺参考，需重点核验招生计划变化。"
    if tier == "stable":
        return f"{prefix}往年最低位次约 {rank}，与当前位次接近，适合作为主力志愿参考。"
    return f"{prefix}往年最低位次约 {rank}，当前位次有一定缓冲，适合作为保底梯度参考。"


def _risk_for(tier: str, program: dict[str, Any]) -> str:
    warnings = ["仅供参考，最终以官方信息为准"]
    required = _text(program.get("required_subjects"))
    if required and required != "不限":
        warnings.append(f"需满足选考科目：{required.replace(',', '+')}")
    if tier == "aspire":
        warnings.append("冲刺志愿存在无法投档风险")
    if program.get("cooperation") == "是":
        warnings.append("中外合作项目需确认学费和培养模式")
    if program.get("school_type") == "民办":
        warnings.append("民办院校需确认学费和家庭预算")
    return "；".join(warnings)


def _eligible(programs: list[dict[str, Any]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    selected_subjects = _list(profile.get("subjects"))
    allow_private = _bool_value(profile.get("allowPrivate"), True)
    allow_cooperation = _bool_value(profile.get("allowCooperation"), True)
    rows = []
    for program in programs:
        if not subjects_satisfy_requirement(selected_subjects, program.get("required_subjects") or program.get("subject")):
            continue
        if not allow_private and program.get("school_type") == "民办":
            continue
        if not allow_cooperation and program.get("cooperation") == "是":
            continue
        rows.append(program)
    return rows


def _apply_preferences(
    programs: list[dict[str, Any]],
    profile: dict[str, Any],
    relax: bool,
) -> list[dict[str, Any]]:
    provinces = [] if relax else _list(profile.get("provincePreferences"))
    categories = [] if relax else _list(profile.get("majorCategories"))
    majors = [] if relax else _list(profile.get("majorPreferences"))
    return [
        program
        for program in programs
        if _matches_province(program, provinces) and _matches_major(program, categories, majors)
    ]


def recommend_choices(
    programs: list[dict[str, Any]],
    profile: dict[str, Any],
    limit_per_tier: int = 26,
) -> dict[str, Any]:
    user_rank = int(profile.get("rank") or 0)
    if user_rank <= 0:
        return {
            "aspire": [],
            "stable": [],
            "safe": [],
            "insufficientData": True,
            "relaxed": False,
            "filterSummary": {},
            "message": "数据不足：缺少有效位次，无法进行可靠匹配。",
        }

    eligible = _eligible(programs, profile)
    filtered = _apply_preferences(eligible, profile, relax=False)
    relaxed = False
    if len(filtered) < 3 and eligible:
        filtered = _apply_preferences(eligible, profile, relax=True)
        relaxed = True

    results: dict[str, list[dict[str, Any]]] = {"aspire": [], "stable": [], "safe": []}
    for program in filtered:
        try:
            program_rank = int(program["min_rank"])
        except (KeyError, TypeError, ValueError):
            continue

        tier = _tier_for_gap(_rank_gap(user_rank, program_rank))
        if not tier:
            continue

        item = dict(program)
        item["tier"] = TIERS[tier]
        item["rank_gap"] = program_rank - user_rank
        item["reason"] = _reason_for(tier, user_rank, program, relaxed)
        item["risk"] = _risk_for(tier, program)
        results[tier].append(item)

    for tier, items in results.items():
        items.sort(key=lambda item: abs(int(item["min_rank"]) - user_rank))
        results[tier] = items[:limit_per_tier]

    total = sum(len(items) for items in results.values())
    message = "已按浙江7选3选科要求和位次优先原则生成参考志愿表。"
    if relaxed:
        message = "当前筛选过窄，已放宽省份或专业条件展示可选参考项；选科要求未放宽。"
    if total == 0:
        message = "数据不足：当前条件下没有匹配到足够志愿，请核验位次或放宽筛选。"

    return {
        **results,
        "insufficientData": total == 0,
        "relaxed": relaxed,
        "filterSummary": {
            "subjects": _list(profile.get("subjects")),
            "directionType": profile.get("directionType") or "综合类",
            "provincePreferences": _list(profile.get("provincePreferences")),
            "majorCategories": _list(profile.get("majorCategories")),
            "majorPreferences": _list(profile.get("majorPreferences")),
        },
        "message": message,
    }
