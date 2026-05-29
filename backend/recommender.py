from __future__ import annotations

from typing import Any


TIERS = {
    "aspire": "冲刺",
    "stable": "稳妥",
    "safe": "保底",
}

TIER_LIMITS = {
    "aspire": 20,
    "stable": 35,
    "safe": 25,
}
TARGET_UNITS = sum(TIER_LIMITS.values())

MATCH_PRIORITY = {
    "严格匹配": 0,
    "扩展专业": 1,
    "扩展省份": 2,
    "全量补充": 3,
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
    return [item.strip() for item in text.replace("；", ",").replace("、", ",").split(",") if item.strip()]


def _bool_value(value: Any, default: bool = True) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "是", "允许", "on"}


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
    return any(keyword and (keyword in major or keyword in tags or keyword in category) for keyword in majors)


def _match_info(program: dict[str, Any], provinces: list[str], categories: list[str], majors: list[str]) -> tuple[str, str]:
    province_matched = _matches_province(program, provinces)
    major_matched = _matches_major(program, categories, majors)
    has_province_preference = bool(provinces)
    has_major_preference = bool(categories or majors)

    if province_matched and major_matched:
        return "严格匹配", "完全符合当前专业和省份偏好。"
    if province_matched and not major_matched:
        if has_major_preference:
            return "扩展专业", "为补满80个，在已选省份内从具体专业/专业大类扩展到其他专业。"
        return "严格匹配", "未限制专业，符合当前省份偏好。"
    if major_matched and not province_matched:
        if has_province_preference:
            return "扩展省份", "为补满80个，在专业偏好内从已选省份扩展到全国院校。"
        return "严格匹配", "未限制省份，符合当前专业偏好。"
    return "全量补充", "为补满80个，同时扩展了专业和省份偏好。"


def _source_evidence(program: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": program.get("source_title") or program.get("source") or "官方公开来源待核验",
        "url": program.get("source_url") or "",
        "file": program.get("source_file") or "",
        "status": program.get("source_status") or "unverified",
        "excerpt": program.get("source_excerpt") or "请回到官方来源逐条核验。",
    }


def _reason_details(tier: str, user_rank: int, program: dict[str, Any]) -> list[str]:
    rank = int(program["min_rank"])
    gap = rank - user_rank
    if tier == "aspire":
        tier_reason = "往年最低位次比当前位次更靠前，属于冲刺参考。"
    elif tier == "stable":
        tier_reason = "在当前候选库中位次距离相对接近，适合作为稳妥参考。"
    else:
        tier_reason = "往年最低位次比当前位次靠后，有一定缓冲，可作为保底参考。"
    return [
        f"浙江普通类按“院校+专业（类）”作为一个志愿单位。",
        f"当前位次 {user_rank}，该专业往年最低位次 {rank}，位次差 {gap}。",
        f"选科要求：{program.get('required_subjects') or '不限'}。",
        f"匹配方式：{program.get('matchLevel', '严格匹配')}。{program.get('expansionReason', '')}",
        tier_reason,
        "页面分数和位次只做参考，填报前必须点击官方来源复核。",
    ]


def _risk_flags(tier: str, program: dict[str, Any]) -> list[str]:
    flags = ["需核验官方来源是否为最新年份和对应批次"]
    required = _text(program.get("required_subjects"))
    if required and required != "不限":
        flags.append(f"必须满足选考科目：{required.replace(',', '+')}")
    if tier == "aspire":
        flags.append("冲刺志愿存在无法投档风险")
    if program.get("cooperation") == "是":
        flags.append("中外合作项目需确认学费、培养模式和证书")
    if program.get("school_type") == "民办":
        flags.append("民办院校需确认学费和家庭预算")
    if program.get("source_status") != "official_verified":
        flags.append("当前字段标记为待人工核验")
    return flags


def _eligible(programs: list[dict[str, Any]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    selected_subjects = _list(profile.get("subjects"))
    allow_private = _bool_value(profile.get("allowPrivate"), True)
    allow_cooperation = _bool_value(profile.get("allowCooperation"), True)
    rows = []
    for program in programs:
        if not program.get("source_url"):
            continue
        if not subjects_satisfy_requirement(selected_subjects, program.get("required_subjects") or program.get("subject")):
            continue
        if not allow_private and program.get("school_type") == "民办":
            continue
        if not allow_cooperation and program.get("cooperation") == "是":
            continue
        rows.append(program)
    return rows


def _preference_score(program: dict[str, Any], categories: list[str], majors: list[str]) -> int:
    category = _text(program.get("major_category"))
    major = _text(program.get("major"))
    tags = _text(program.get("major_tags"))
    score = 0
    if category in categories:
        score += 20
    for keyword in majors:
        if keyword == major:
            score += 40
        elif keyword and (keyword in tags or keyword in major):
            score += 18
    return score


def _candidate_key(item: dict[str, Any]) -> tuple[Any, ...]:
    return (item.get("university"), item.get("major"), item.get("year"))


def _candidate_sort_key(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        MATCH_PRIORITY.get(item.get("matchLevel"), 9),
        -int(item.get("_preferenceScore") or 0),
        abs(int(item.get("rank_gap") or 0)),
        int(item.get("min_rank") or 0),
        item.get("university") or "",
        item.get("major") or "",
    )


def _select_unique(candidates: list[dict[str, Any]], count: int, used: set[tuple[Any, ...]]) -> list[dict[str, Any]]:
    selected = []
    for candidate in candidates:
        key = _candidate_key(candidate)
        if key in used:
            continue
        selected.append(candidate)
        used.add(key)
        if len(selected) >= count:
            break
    return selected


def _fill_summary(selected: list[dict[str, Any]], target_units: int, hard_eligible_count: int) -> dict[str, Any]:
    strict_count = sum(1 for item in selected if item.get("matchLevel") == "严格匹配")
    expanded_count = len(selected) - strict_count
    expanded_levels = sorted({item.get("matchLevel") for item in selected if item.get("matchLevel") != "严格匹配"})
    notes = []
    if expanded_count:
        notes.append(f"严格匹配不足{target_units}个，已按规则补入 {expanded_count} 个扩展志愿。")
    else:
        notes.append("本次结果均为严格匹配志愿。")
    for level in expanded_levels:
        notes.append(f"包含{level}志愿，页面每条都显示补入原因。")
    if hard_eligible_count < target_units:
        notes.append(f"硬条件下官方可用候选只有 {hard_eligible_count} 个，系统不会编造到80个。")
    return {
        "targetUnits": target_units,
        "generatedUnits": len(selected),
        "strictUnits": strict_count,
        "expandedUnits": expanded_count,
        "expandedLevels": expanded_levels,
        "notes": notes,
    }


def _build_candidates(programs: list[dict[str, Any]], profile: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    provinces = _list(profile.get("provincePreferences"))
    categories = _list(profile.get("majorCategories"))
    majors = _list(profile.get("majorPreferences"))
    user_rank = int(profile.get("rank") or 0)
    candidates = []
    for program in _eligible(programs, profile):
        try:
            program_rank = int(program["min_rank"])
        except (KeyError, TypeError, ValueError):
            continue

        item = dict(program)
        match_level, expansion_reason = _match_info(program, provinces, categories, majors)
        item["matchLevel"] = match_level
        item["expansionReason"] = expansion_reason
        item["rank_gap"] = program_rank - user_rank
        item["rankRatio"] = round(program_rank / user_rank, 3) if user_rank else 0
        item["_preferenceScore"] = _preference_score(program, categories, majors)
        candidates.append(item)

    return candidates, {
        "provinces": provinces,
        "categories": categories,
        "majors": majors,
    }


def _assign_tiers(candidates: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    used: set[tuple[Any, ...]] = set()
    aspire_candidates = sorted(
        [candidate for candidate in candidates if int(candidate["rank_gap"]) < 0],
        key=_candidate_sort_key,
    )
    easier_candidates = sorted(
        [candidate for candidate in candidates if int(candidate["rank_gap"]) >= 0],
        key=_candidate_sort_key,
    )

    results: dict[str, list[dict[str, Any]]] = {"aspire": [], "stable": [], "safe": []}
    results["aspire"] = _select_unique(aspire_candidates, TIER_LIMITS["aspire"], used)
    results["stable"] = _select_unique(easier_candidates, TIER_LIMITS["stable"], used)

    safe_target = TARGET_UNITS - len(results["aspire"]) - len(results["stable"])
    remaining_easier = sorted(
        [candidate for candidate in easier_candidates if _candidate_key(candidate) not in used],
        key=_candidate_sort_key,
    )
    results["safe"] = _select_unique(remaining_easier, safe_target, used)

    if sum(len(items) for items in results.values()) < TARGET_UNITS:
        remaining = sorted(
            [candidate for candidate in candidates if _candidate_key(candidate) not in used],
            key=_candidate_sort_key,
        )
        needed = TARGET_UNITS - sum(len(items) for items in results.values())
        results["safe"].extend(_select_unique(remaining, needed, used))

    return results


def recommend_choices(
    programs: list[dict[str, Any]],
    profile: dict[str, Any],
    limit_per_tier: int | None = None,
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
            "targetUnits": TARGET_UNITS,
            "totalUnits": 0,
            "expansionSuggestions": [],
            "fillSummary": {},
        }

    candidates, filters = _build_candidates(programs, profile)
    results = _assign_tiers(candidates)
    if limit_per_tier is not None:
        results = {key: items[:limit_per_tier] for key, items in results.items()}

    fill_rank = 1
    for tier, items in results.items():
        for item in items:
            item["tier"] = TIERS[tier]
            item["fillRank"] = fill_rank
            item["reasonDetails"] = _reason_details(tier, user_rank, item)
            item["reason"] = "；".join(item["reasonDetails"])
            item["riskFlags"] = _risk_flags(tier, item)
            item["risk"] = "；".join(item["riskFlags"])
            item["sourceEvidence"] = _source_evidence(item)
            item["verifyRequired"] = bool(item.get("verify_required", 1))
            fill_rank += 1
        results[tier] = [{key: value for key, value in item.items() if key != "_preferenceScore"} for item in items]

    selected = results["aspire"] + results["stable"] + results["safe"]
    total = sum(len(items) for items in results.values())
    if total == 0:
        message = "当前硬条件下没有可用的官方来源候选；请检查位次、选科、民办或中外合作设置。系统不会用 AI 编造结果。"
    elif total < TARGET_UNITS:
        message = f"硬条件下官方可用候选不足80个，已生成 {total} 个真实参考志愿；系统不会用 AI 编造结果。"
    else:
        message = f"已按浙江普通类“院校+专业（类）”单位生成 {total} 个参考志愿；不够严格匹配时已按规则扩展，并在每条结果中说明。"

    fill_summary = _fill_summary(selected, TARGET_UNITS, len(candidates))
    expansion_suggestions = [
        {"reason": note, "university": "", "major": ""}
        for note in fill_summary["notes"]
    ]

    return {
        **results,
        "insufficientData": total == 0,
        "relaxed": fill_summary.get("expandedUnits", 0) > 0,
        "filterSummary": {
            "subjects": _list(profile.get("subjects")),
            "directionType": profile.get("directionType") or "综合类",
            "provincePreferences": filters["provinces"],
            "majorCategories": filters["categories"],
            "majorPreferences": filters["majors"],
        },
        "message": message,
        "targetUnits": TARGET_UNITS,
        "totalUnits": total,
        "tierTargets": TIER_LIMITS,
        "fillSummary": fill_summary,
        "expansionSuggestions": expansion_suggestions,
    }
