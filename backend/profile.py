from __future__ import annotations

from typing import Any


def _required_text(data: dict[str, Any], key: str, label: str, errors: list[str]) -> str:
    value = str(data.get(key) or "").strip()
    if not value:
        errors.append(label)
    return value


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
    score_text = _required_text(data, "score", "高考分数", errors)
    subject = _required_text(data, "subject", "选科", errors)
    major_preference = _required_text(data, "majorPreference", "专业偏好", errors)

    if errors:
        raise ValueError("请补充：" + "、".join(errors))

    try:
        score = int(score_text)
    except ValueError as exc:
        raise ValueError("高考分数必须是数字。") from exc

    rank_text = str(data.get("rank") or "").strip()
    rank_estimated = False
    if rank_text:
        try:
            rank = int(rank_text)
        except ValueError as exc:
            raise ValueError("全省位次必须是数字。") from exc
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
        "subject": subject,
        "gender": str(data.get("gender") or "未填写").strip(),
        "cityPreference": str(data.get("cityPreference") or "").strip(),
        "majorPreference": major_preference,
        "allowPrivate": data.get("allowPrivate", True),
        "allowCooperation": data.get("allowCooperation", True),
        "budget": str(data.get("budget") or "").strip(),
        "riskPreference": str(data.get("riskPreference") or "稳妥").strip(),
    }
