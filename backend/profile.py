from __future__ import annotations

from typing import Any


ZHEJIANG_SUBJECTS = {"物理", "化学", "生物", "思想政治", "历史", "地理", "技术"}


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    if not text:
        return []
    return [item.strip() for item in text.replace("；", ",").replace("、", ",").split(",") if item.strip()]


def estimate_rank_from_score(score: int, rows: list[dict[str, Any]]) -> int | None:
    if not rows:
        return None
    sorted_rows = sorted(rows, key=lambda row: int(row["score"]), reverse=True)
    for row in sorted_rows:
        if score >= int(row["score"]):
            return int(row["rank"])
    return int(sorted_rows[-1]["rank"])


def normalize_profile(data: dict[str, Any], rank_rows: list[dict[str, Any]]) -> dict[str, Any]:
    errors: list[str] = []
    score_text = str(data.get("score") or "").strip()
    if not score_text:
        errors.append("高考分数")

    subjects = _as_list(data.get("subjects"))
    if not subjects and data.get("subject"):
        subjects = _as_list(data.get("subject"))
    if len(subjects) != 3:
        errors.append("选科必须正好选择3门")
    elif any(subject not in ZHEJIANG_SUBJECTS for subject in subjects):
        errors.append("选科包含浙江7选3以外的科目")

    major_categories = _as_list(data.get("majorCategories"))
    major_preferences = _as_list(data.get("majorPreferences"))
    if not major_preferences and data.get("majorPreference"):
        major_preferences = _as_list(data.get("majorPreference"))

    if errors:
        raise ValueError("请补充或修正：" + "、".join(errors))

    try:
        score = int(score_text)
    except ValueError as exc:
        raise ValueError("高考分数必须是数字。") from exc
    if score < 0 or score > 750:
        raise ValueError("高考分数必须在 0 到 750 之间。")

    raw_rank = data.get("rank")
    rank_text = "" if raw_rank is None else str(raw_rank).strip()
    rank_estimated = False
    if rank_text:
        try:
            rank = int(rank_text)
        except ValueError as exc:
            raise ValueError("全省位次必须是数字。") from exc
        if rank <= 0:
            raise ValueError("全省位次必须是大于 0 的数字。")
    else:
        estimated = estimate_rank_from_score(score, rank_rows)
        if estimated is None:
            raise ValueError("缺少位次，且当前没有一分一段表可用于估算。")
        rank = estimated
        rank_estimated = True

    return {
        "score": score,
        "rank": rank,
        "rankEstimated": rank_estimated,
        "subjects": subjects,
        "subject": ",".join(subjects),
        "directionType": str(data.get("directionType") or "综合类").strip(),
        "gender": str(data.get("gender") or "未填写").strip(),
        "provincePreferences": _as_list(data.get("provincePreferences")),
        "batchPreferences": _as_list(data.get("batchPreferences")),
        "majorCategories": major_categories,
        "majorPreferences": major_preferences,
        "majorPreference": "、".join(major_preferences or major_categories),
        "allowPrivate": data.get("allowPrivate", True),
        "allowCooperation": data.get("allowCooperation", True),
        "allowMajorExpansion": data.get("allowMajorExpansion", False),
        "budget": str(data.get("budget") or "").strip(),
        "riskPreference": str(data.get("riskPreference") or "稳妥").strip(),
    }
