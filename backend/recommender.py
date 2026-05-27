from __future__ import annotations

from typing import Any


TIERS = {
    "aspire": "冲刺",
    "stable": "稳妥",
    "safe": "保底",
}


def _text(value: Any) -> str:
    return str(value or "").strip()


def _bool_value(value: Any, default: bool = True) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "是", "允许"}


def _matches_text_filter(actual: Any, expected: Any) -> bool:
    expected_text = _text(expected)
    if not expected_text or expected_text in {"不限", "全部"}:
        return True
    return expected_text in _text(actual)


def _subject_matches(program_subject: Any, user_subject: Any) -> bool:
    required = _text(program_subject)
    selected = _text(user_subject)
    if not required or required in {"不限", "无"}:
        return True
    if not selected:
        return False
    return required in selected or selected in required


def _rank_gap(user_rank: int, program_rank: int) -> int:
    return program_rank - user_rank


def _tier_for_gap(gap: int) -> str | None:
    if -8000 <= gap < -1000:
        return "aspire"
    if -1000 <= gap <= 12000:
        return "stable"
    if 12000 < gap <= 70000:
        return "safe"
    return None


def _reason_for(tier: str, user_rank: int, program: dict[str, Any]) -> str:
    rank = int(program["min_rank"])
    gap = abs(rank - user_rank)
    if tier == "aspire":
        return f"往年最低位次约 {rank}，比当前位次更靠前，属于小幅冲刺，需重点核验招生计划变化。"
    if tier == "stable":
        return f"往年最低位次约 {rank}，与当前位次接近，适合作为主力志愿，仍需查看选科和单科要求。"
    return f"往年最低位次约 {rank}，当前位次有约 {gap} 名缓冲，适合作为保底梯度参考。"


def _risk_for(tier: str, program: dict[str, Any]) -> str:
    warnings = ["仅供参考，最终以官方信息为准"]
    if tier == "aspire":
        warnings.append("冲刺志愿存在退档或无法投档风险")
    if program.get("cooperation") == "是":
        warnings.append("中外合作项目需重点确认学费和培养模式")
    if program.get("school_type") == "民办":
        warnings.append("民办院校需重点确认学费和家庭预算")
    return "；".join(warnings)


def recommend_choices(
    programs: list[dict[str, Any]],
    profile: dict[str, Any],
    limit_per_tier: int = 20,
) -> dict[str, Any]:
    user_rank = int(profile.get("rank") or 0)
    if user_rank <= 0:
        return {
            "aspire": [],
            "stable": [],
            "safe": [],
            "insufficientData": True,
            "message": "数据不足：缺少有效位次，无法进行可靠匹配。",
        }

    allow_private = _bool_value(profile.get("allowPrivate"), True)
    allow_cooperation = _bool_value(profile.get("allowCooperation"), True)
    results: dict[str, list[dict[str, Any]]] = {"aspire": [], "stable": [], "safe": []}

    for program in programs:
        if not _subject_matches(program.get("subject"), profile.get("subject")):
            continue
        if not _matches_text_filter(program.get("city"), profile.get("cityPreference")):
            continue
        if not _matches_text_filter(program.get("major"), profile.get("majorPreference")):
            continue
        if not allow_private and program.get("school_type") == "民办":
            continue
        if not allow_cooperation and program.get("cooperation") == "是":
            continue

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
        item["reason"] = _reason_for(tier, user_rank, program)
        item["risk"] = _risk_for(tier, program)
        results[tier].append(item)

    for tier, items in results.items():
        items.sort(key=lambda item: abs(int(item["min_rank"]) - user_rank))
        results[tier] = items[:limit_per_tier]

    total = sum(len(items) for items in results.values())
    return {
        **results,
        "insufficientData": total == 0,
        "message": "数据不足：当前条件下没有匹配到足够志愿，请放宽城市、专业或院校类型限制。"
        if total == 0
        else "已按位次优先原则生成参考志愿表。",
    }
