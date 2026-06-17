from __future__ import annotations

from typing import Any


TIERS = {
    "aspire": "冲刺",
    "stable": "稳妥",
    "safe": "保底",
}

TIER_LIMITS = {
    "aspire": 20,
    "stable": 40,
    "safe": 20,
}
TARGET_UNITS = sum(TIER_LIMITS.values())

RISK_PREFERENCE_TARGETS = {
    "均衡": {"aspire": 20, "stable": 40, "safe": 20},
    "稳妥": {"aspire": 10, "stable": 45, "safe": 25},
    "冲刺": {"aspire": 30, "stable": 40, "safe": 10},
}

TIER_LABELS = {
    "aspire": "冲刺",
    "stable": "稳妥",
    "safe": "保底",
}

DEFAULT_STRATEGY_BANDS = [
    {"id": "aspire_15_20", "tier": "aspire", "label": "高15~20分", "scoreBand": "+15~+20", "minGap": 15, "maxGap": 20, "targetSlots": 5, "candidateSlots": 10},
    {"id": "aspire_10_15", "tier": "aspire", "label": "高10~15分", "scoreBand": "+10~+15", "minGap": 10, "maxGap": 15, "targetSlots": 5, "candidateSlots": 10},
    {"id": "aspire_5_10", "tier": "aspire", "label": "高5~10分", "scoreBand": "+5~+10", "minGap": 5, "maxGap": 10, "targetSlots": 5, "candidateSlots": 10},
    {"id": "aspire_0_5", "tier": "aspire", "label": "高0~5分", "scoreBand": "+0~+5", "minGap": 0, "maxGap": 5, "targetSlots": 5, "candidateSlots": 10},
    {"id": "stable_0_5", "tier": "stable", "label": "低0~5分", "scoreBand": "-0~-5", "minGap": -5, "maxGap": 0, "targetSlots": 15, "candidateSlots": 30},
    {"id": "stable_5_10", "tier": "stable", "label": "低5~10分", "scoreBand": "-5~-10", "minGap": -10, "maxGap": -5, "targetSlots": 15, "candidateSlots": 30},
    {"id": "stable_10_15", "tier": "stable", "label": "低10~15分", "scoreBand": "-10~-15", "minGap": -15, "maxGap": -10, "targetSlots": 10, "candidateSlots": 20},
    {"id": "safe_15_20", "tier": "safe", "label": "低15~20分", "scoreBand": "-15~-20", "minGap": -20, "maxGap": -15, "targetSlots": 5, "candidateSlots": 10},
    {"id": "safe_20_25", "tier": "safe", "label": "低20~25分", "scoreBand": "-20~-25", "minGap": -25, "maxGap": -20, "targetSlots": 5, "candidateSlots": 10},
    {"id": "safe_25_30", "tier": "safe", "label": "低25~30分", "scoreBand": "-25~-30", "minGap": -30, "maxGap": -25, "targetSlots": 5, "candidateSlots": 10},
    {"id": "safe_30_35", "tier": "safe", "label": "低30~35分", "scoreBand": "-30~-35", "minGap": -35, "maxGap": -30, "targetSlots": 5, "candidateSlots": 10},
]

MATCH_PRIORITY = {
    "严格匹配": 0,
    "扩展专业": 1,
    "扩展省份": 2,
    "全量补充": 3,
}
UNVERIFIED_LOCATION = "待核验"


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


def _distribute_slots(total: int, count: int) -> list[int]:
    if count <= 0:
        return []
    base = total // count
    remainder = total % count
    return [base + (1 if index < remainder else 0) for index in range(count)]


def strategy_for_risk_preference(risk_preference: Any) -> dict[str, Any]:
    targets = RISK_PREFERENCE_TARGETS.get(_text(risk_preference), RISK_PREFERENCE_TARGETS["均衡"])
    distributions = {
        tier: _distribute_slots(target, len([band for band in DEFAULT_STRATEGY_BANDS if band["tier"] == tier]))
        for tier, target in targets.items()
    }
    seen = {tier: 0 for tier in targets}
    bands = []
    for band in DEFAULT_STRATEGY_BANDS:
        tier = band["tier"]
        tier_index = seen[tier]
        target_slots = distributions[tier][tier_index]
        seen[tier] = tier_index + 1
        bands.append(
            {
                **band,
                "targetSlots": target_slots,
                "candidateSlots": target_slots * 2,
            }
        )
    return {"mode": "recommended", "bands": bands}


def _score_band_label(min_gap: int, max_gap: int) -> str:
    if min_gap >= 0 and max_gap >= 0:
        return f"+{min_gap}~+{max_gap}"
    if min_gap < 0 and max_gap > 0:
        return f"{min_gap}~+{max_gap}"
    return f"-{abs(max_gap)}~-{abs(min_gap)}"


def _score_band_display_label(min_gap: int, max_gap: int) -> str:
    if min_gap >= 0 and max_gap >= 0:
        return f"高{min_gap}~{max_gap}分"
    if min_gap <= 0 and max_gap <= 0:
        return f"低{abs(max_gap)}~{abs(min_gap)}分"
    return f"{min_gap}~+{max_gap}分"


def _score_ranges_overlap(first: dict[str, Any], second: dict[str, Any]) -> bool:
    return int(first["minGap"]) < int(second["maxGap"]) and int(second["minGap"]) < int(first["maxGap"])


def _normalize_strategy(strategy_config: dict[str, Any] | None = None) -> dict[str, Any]:
    raw_bands = (strategy_config or {}).get("bands") or DEFAULT_STRATEGY_BANDS
    bands = []
    for index, raw in enumerate(raw_bands, start=1):
        min_gap = int(raw.get("minGap"))
        max_gap = int(raw.get("maxGap"))
        if min_gap > max_gap:
            raise ValueError("策略分数段的最低分差不能大于最高分差。")
        band = {
            "id": _text(raw.get("id")) or f"custom_{index}",
            "tier": _text(raw.get("tier")),
            "label": _text(raw.get("label")) or _text(raw.get("scoreBand")),
            "scoreBand": _text(raw.get("scoreBand")),
            "minGap": min_gap,
            "maxGap": max_gap,
            "targetSlots": int(raw.get("targetSlots")),
            "candidateSlots": int(raw.get("candidateSlots")),
        }
        if not band["scoreBand"]:
            band["scoreBand"] = _score_band_label(band["minGap"], band["maxGap"])
        if not band["label"]:
            band["label"] = _score_band_display_label(band["minGap"], band["maxGap"])
        if band["tier"] not in TIER_LABELS:
            raise ValueError("策略分组只能是冲刺、稳妥或保底。")
        if band["targetSlots"] < 0 or band["candidateSlots"] < 0:
            raise ValueError("策略数量不能小于0。")
        bands.append(band)

    sorted_bands = sorted(bands, key=lambda item: (int(item["minGap"]), int(item["maxGap"]), item["id"]))
    for first, second in zip(sorted_bands, sorted_bands[1:]):
        if _score_ranges_overlap(first, second):
            raise ValueError("策略分数段不能重叠，请调整后再生成。")

    target_units = sum(band["targetSlots"] for band in bands)
    if target_units != 80:
        raise ValueError("当前正式志愿目标不是80，请调整策略后再生成。")

    return {
        "mode": _text((strategy_config or {}).get("mode")) or "recommended",
        "targetUnits": target_units,
        "candidateUnits": sum(band["candidateSlots"] for band in bands),
        "bands": bands,
    }


def _band_contains(band: dict[str, Any], score_gap: int) -> bool:
    min_gap = int(band["minGap"])
    max_gap = int(band["maxGap"])
    if min_gap >= 0:
        if min_gap == 0:
            return 0 <= score_gap <= max_gap
        return min_gap < score_gap <= max_gap
    return min_gap <= score_gap < max_gap


def _band_for_score_gap(score_gap: int, bands: list[dict[str, Any]]) -> dict[str, Any] | None:
    for band in bands:
        if _band_contains(band, score_gap):
            return band
    return None


def _rank_adjusted_band(candidate: dict[str, Any], band: dict[str, Any], user_rank: int, bands: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    if user_rank <= 0:
        return band, ""
    rank_gap = int(candidate.get("rank_gap") or 0)
    if rank_gap >= 0 or band["tier"] == "aspire":
        return band, ""
    if abs(rank_gap) < max(5000, round(user_rank * 0.35)):
        return band, ""
    aspire_bands = [item for item in bands if item["tier"] == "aspire"]
    if not aspire_bands:
        return band, ""
    adjusted = aspire_bands[-1]
    return adjusted, f"位次风险校正：往年最低位次比当前位次靠前 {abs(rank_gap)} 名，已按冲刺处理。"


def subjects_satisfy_requirement(selected_subjects: list[str], required_subjects: Any) -> bool:
    required = _list(required_subjects)
    if not required or required == ["不限"] or "不限" in required:
        return True
    if required == ["待核验"] or "待核验" in required:
        return False
    selected = set(selected_subjects)
    return set(required).issubset(selected)


def _matches_province(program: dict[str, Any], provinces: list[str]) -> bool:
    if not provinces:
        return True
    return _text(program.get("school_province") or program.get("province")) in provinces


def _matches_batch(program: dict[str, Any], batches: list[str]) -> bool:
    if not batches:
        return True
    return _text(program.get("batch")) in batches


def _matches_major(program: dict[str, Any], categories: list[str], majors: list[str]) -> bool:
    if not categories and not majors:
        return True
    category = _text(program.get("major_category"))
    major = _text(program.get("major"))
    tags = _text(program.get("major_tags"))
    category_matched = not categories or category in categories
    major_matched = not majors or any(keyword and (keyword in major or keyword in tags or keyword in category) for keyword in majors)
    return category_matched and major_matched


def _match_info(program: dict[str, Any], provinces: list[str], categories: list[str], majors: list[str]) -> tuple[str, str]:
    province_matched = _matches_province(program, provinces)
    major_matched = _matches_major(program, categories, majors)
    has_province_preference = bool(provinces)
    has_major_preference = bool(categories or majors)

    if province_matched and major_matched:
        return "严格匹配", "完全符合当前专业和省份偏好。"
    if province_matched and not major_matched:
        if has_major_preference:
            return "扩展专业", "为补满80个，在已选省份内从具体专业/专业门类扩展到其他专业。"
        return "严格匹配", "未限制专业，符合当前省份偏好。"
    if major_matched and not province_matched:
        if has_province_preference:
            return "扩展省份", "为补满80个，在专业偏好内从已选省份扩展到全国院校。"
        return "严格匹配", "未限制省份，符合当前专业偏好。"
    return "全量补充", "为补满80个，同时扩展了专业和省份偏好。"


def _source_evidence(program: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": program.get("source_title") or program.get("source") or "官方公开来源",
        "url": program.get("source_url") or "",
        "file": program.get("source_file") or "",
        "status": program.get("source_status") or "unverified",
        "excerpt": program.get("source_excerpt") or "请回到官方来源核对年份、批次、选科要求和专业备注。",
    }


def _official_fields(program: dict[str, Any]) -> dict[str, Any]:
    return {
        "schoolCode": program.get("school_code") or "",
        "majorCode": program.get("major_code") or "",
        "batch": program.get("batch") or "",
        "planCount": int(program.get("plan_count") or 0),
        "requiredSubjects": program.get("required_subjects") or program.get("subject") or "当前库暂无",
        "tuition": program.get("tuition") or "当前库暂无",
        "programNote": program.get("program_note") or "当前库暂无，正式填报前请回到高校招生章程核对。",
        "sourceUrl": program.get("source_url") or "",
        "sourceTitle": program.get("source_title") or program.get("source") or "官方公开来源",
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
    if required == "待核验":
        flags.append("选科要求请以高校官网或选考要求表为准")
    elif required and required != "不限":
        flags.append(f"必须满足选考科目：{required.replace(',', '+')}")
    if tier == "aspire":
        flags.append("冲刺志愿存在无法投档风险")
    if program.get("cooperation") == "是":
        flags.append("中外合作项目需确认学费、培养模式和证书")
    if program.get("school_type") == "民办":
        flags.append("民办院校需确认学费和家庭预算")
    if program.get("source_status") != "official_verified":
        flags.append("正式填报前请回到官方来源核对年份、批次、选科和专业备注")
    if program.get("rankAdjustment"):
        flags.append(program["rankAdjustment"])
    return flags


def _eligible(programs: list[dict[str, Any]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    selected_subjects = _list(profile.get("subjects"))
    batches = _list(profile.get("batchPreferences"))
    allow_private = _bool_value(profile.get("allowPrivate"), True)
    allow_cooperation = _bool_value(profile.get("allowCooperation"), True)
    rows = []
    for program in programs:
        if not program.get("source_url"):
            continue
        school_province = _text(program.get("school_province") or program.get("province"))
        city = _text(program.get("city"))
        if not school_province or school_province == UNVERIFIED_LOCATION:
            continue
        if not city or city == UNVERIFIED_LOCATION:
            continue
        if not subjects_satisfy_requirement(selected_subjects, program.get("required_subjects") or program.get("subject")):
            continue
        if not _matches_batch(program, batches):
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


def _major_fit_level(program: dict[str, Any], categories: list[str], majors: list[str]) -> int:
    if not categories and not majors:
        return 0
    category = _text(program.get("major_category"))
    major = _text(program.get("major"))
    tags = _text(program.get("major_tags"))
    if majors and any(keyword == major for keyword in majors):
        return 0
    if majors and any(keyword and (keyword in major or keyword in tags or keyword in category) for keyword in majors):
        return 0 if not categories or category in categories else 1
    if categories and category in categories:
        return 0
    return 9


def _sort_reason(item: dict[str, Any]) -> str:
    tier_label = TIER_LABELS.get(item.get("tier"), item.get("tier", ""))
    score_gap = int(item.get("scoreGap") or 0)
    if score_gap > 0:
        gap_text = f"往年最低分比当前高{score_gap}分"
    elif score_gap < 0:
        gap_text = f"往年最低分比当前低{abs(score_gap)}分"
    else:
        gap_text = "往年最低分与当前分数相同"
    return f"{tier_label}{item.get('scoreBand', '')}；{gap_text}；同段按专业方向和往年分数从高到低排序。"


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


def _select_balanced_by_score_gap(candidates: list[dict[str, Any]], count: int, used: set[tuple[Any, ...]]) -> list[dict[str, Any]]:
    groups: dict[int, list[dict[str, Any]]] = {}
    for candidate in sorted(candidates, key=_strategy_sort_key):
        groups.setdefault(int(candidate.get("scoreGap") or 0), []).append(candidate)

    selected = []
    indexes = {gap: 0 for gap in groups}
    gap_order = sorted(groups, reverse=True)
    while len(selected) < count:
        added_this_round = False
        for gap in gap_order:
            bucket = groups[gap]
            index = indexes[gap]
            while index < len(bucket):
                candidate = bucket[index]
                index += 1
                key = _candidate_key(candidate)
                if key in used:
                    continue
                selected.append(candidate)
                used.add(key)
                added_this_round = True
                break
            indexes[gap] = index
            if len(selected) >= count:
                break
        if not added_this_round:
            break
    return selected


def _fill_summary(selected: list[dict[str, Any]], target_units: int, hard_eligible_count: int) -> dict[str, Any]:
    strict_count = sum(1 for item in selected if item.get("matchLevel") == "严格匹配")
    expanded_count = len(selected) - strict_count
    expanded_levels = sorted({item.get("matchLevel") for item in selected if item.get("matchLevel") != "严格匹配"})
    notes = []
    if len(selected) < target_units:
        notes.append(f"当前硬条件下只找到 {len(selected)} 个真实正式志愿，离目标 {target_units} 个还差 {target_units - len(selected)} 个。")
    elif expanded_count:
        notes.append(f"严格匹配不足{target_units}个，已按规则补入 {expanded_count} 个扩展志愿。")
    else:
        notes.append("本次结果均为严格匹配志愿。")
    for level in expanded_levels:
        notes.append(f"本次包含{level}志愿，补入原因已写在对应志愿说明里。")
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
    batches = _list(profile.get("batchPreferences"))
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
        "batches": batches,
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


def _strategy_sort_key(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(item.get("_majorFitLevel") or 0),
        -int(item.get("min_score") or 0),
        int(item.get("min_rank") or 0),
        MATCH_PRIORITY.get(item.get("matchLevel"), 9),
        item.get("university") or "",
        item.get("major") or "",
    )


def _wishlist_display_sort_key(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        -int(item.get("min_score") or 0),
        int(item.get("min_rank") or 999999999),
        MATCH_PRIORITY.get(item.get("matchLevel"), 9),
        item.get("university") or "",
        item.get("major") or "",
    )


def _build_candidate_pool(
    candidates: list[dict[str, Any]],
    profile: dict[str, Any],
    filters: dict[str, list[str]],
    strategy: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    user_score = int(profile.get("score") or 0)
    has_major_filter = bool(filters["categories"] or filters["majors"])
    allow_major_expansion = _bool_value(profile.get("allowMajorExpansion"), False)
    used: set[tuple[Any, ...]] = set()
    candidate_pool: list[dict[str, Any]] = []
    shortages: list[dict[str, Any]] = []

    annotated = []
    for candidate in candidates:
        score_gap = int(candidate.get("min_score") or 0) - user_score
        band = _band_for_score_gap(score_gap, strategy["bands"])
        if not band:
            continue
        band, rank_adjustment = _rank_adjusted_band(candidate, band, int(profile.get("rank") or 0), strategy["bands"])
        major_fit = _major_fit_level(candidate, filters["categories"], filters["majors"])
        if has_major_filter and major_fit >= 9 and not allow_major_expansion:
            continue
        item = dict(candidate)
        item["tier"] = band["tier"]
        item["tierLabel"] = TIER_LABELS[band["tier"]]
        item["scoreBand"] = band["scoreBand"]
        item["scoreGap"] = score_gap
        item["bandId"] = band["id"]
        item["bandLabel"] = band["label"]
        item["targetSlots"] = band["targetSlots"]
        item["candidateSlots"] = band["candidateSlots"]
        item["_majorFitLevel"] = major_fit
        item["_bandOrder"] = strategy["bands"].index(band)
        item["rankAdjustment"] = rank_adjustment
        item["sortReason"] = _sort_reason(item)
        annotated.append(item)

    selected_pool: list[dict[str, Any]] = []
    for band in strategy["bands"]:
        band_items = sorted(
            [item for item in annotated if item["bandId"] == band["id"]],
            key=_strategy_sort_key,
        )
        selected = _select_balanced_by_score_gap(band_items, band["candidateSlots"], used)
        selected_pool.extend(selected)
        if len(selected) < band["candidateSlots"]:
            shortages.append(
                {
                    "bandId": band["id"],
                    "tier": band["tier"],
                    "scoreBand": band["scoreBand"],
                    "candidateSlots": band["candidateSlots"],
                    "available": len(selected),
                }
            )

    for tier in TIER_LABELS:
        tier_target = sum(band["candidateSlots"] for band in strategy["bands"] if band["tier"] == tier)
        tier_count = len([item for item in selected_pool if item["tier"] == tier])
        if tier_count >= tier_target:
            continue
        tier_items = sorted(
            [item for item in annotated if item["tier"] == tier],
            key=lambda item: (int(item.get("_bandOrder") or 0), _strategy_sort_key(item)),
        )
        selected_pool.extend(_select_unique(tier_items, tier_target - tier_count, used))

    selected_pool.sort(key=lambda item: (int(item.get("_bandOrder") or 0), _strategy_sort_key(item)))
    band_ranks: dict[str, int] = {}
    for item in selected_pool:
        band_id = item["bandId"]
        band_ranks[band_id] = band_ranks.get(band_id, 0) + 1
        item["candidateRank"] = band_ranks[band_id]
        candidate_pool.append({key: value for key, value in item.items() if not key.startswith("_")})

    return candidate_pool, shortages


def _default_wishlist_from_pool(candidate_pool: list[dict[str, Any]], strategy: dict[str, Any]) -> list[dict[str, Any]]:
    used: set[tuple[Any, ...]] = set()
    wishlist: list[dict[str, Any]] = []
    tier_targets = {
        tier: sum(band["targetSlots"] for band in strategy["bands"] if band["tier"] == tier)
        for tier in TIER_LABELS
    }

    for band in strategy["bands"]:
        band_items = [item for item in candidate_pool if item["bandId"] == band["id"]]
        selected_band_items = _select_balanced_by_score_gap(band_items, band["targetSlots"], used)
        for item in selected_band_items:
            if len([row for row in wishlist if row["tier"] == band["tier"]]) >= tier_targets[band["tier"]]:
                break
            wishlist.append(dict(item))
            if len([row for row in wishlist if row["bandId"] == band["id"]]) >= band["targetSlots"]:
                break

    for tier, target in tier_targets.items():
        tier_count = len([item for item in wishlist if item["tier"] == tier])
        if tier_count >= target:
            continue
        for item in [row for row in candidate_pool if row["tier"] == tier]:
            key = _candidate_key(item)
            if key in used:
                continue
            wishlist.append(dict(item))
            used.add(key)
            tier_count += 1
            if tier_count >= target:
                break

    wishlist.sort(key=_wishlist_display_sort_key)
    for index, item in enumerate(wishlist, start=1):
        item["fillRank"] = index
    return wishlist


def _formal_shortages(default_wishlist: list[dict[str, Any]], strategy: dict[str, Any]) -> list[dict[str, Any]]:
    shortages = []
    for band in strategy["bands"]:
        actual = len([item for item in default_wishlist if item.get("bandId") == band["id"]])
        target = int(band.get("targetSlots") or 0)
        if actual >= target:
            continue
        shortages.append(
            {
                "bandId": band["id"],
                "tier": band["tier"],
                "scoreBand": band["scoreBand"],
                "targetSlots": target,
                "actual": actual,
                "missing": target - actual,
            }
        )
    return shortages


def recommend_choices(
    programs: list[dict[str, Any]],
    profile: dict[str, Any],
    limit_per_tier: int | None = None,
    strategy_config: dict[str, Any] | None = None,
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

    strategy = _normalize_strategy(strategy_config)
    candidates, filters = _build_candidates(programs, profile)
    candidate_pool, shortages = _build_candidate_pool(candidates, profile, filters, strategy)
    default_wishlist = _default_wishlist_from_pool(candidate_pool, strategy)
    if limit_per_tier is not None:
        limited: list[dict[str, Any]] = []
        for tier in ["aspire", "stable", "safe"]:
            limited.extend([item for item in default_wishlist if item["tier"] == tier][:limit_per_tier])
        default_wishlist = limited

    for item in default_wishlist:
        tier_key = item["tier"]
        item["tierKey"] = tier_key
        item["tier"] = TIER_LABELS[tier_key]
        item["reasonDetails"] = _reason_details(tier_key, user_rank, item)
        item["reasonDetails"].append(item["sortReason"])
        item["reason"] = "；".join(item["reasonDetails"])
        item["riskFlags"] = _risk_flags(tier_key, item)
        item["risk"] = "；".join(item["riskFlags"])
        item["sourceEvidence"] = _source_evidence(item)
        item["officialFields"] = _official_fields(item)
        item["verifyRequired"] = bool(item.get("verify_required", 1))

    results = {
        "aspire": [item for item in default_wishlist if item.get("tierKey") == "aspire"],
        "stable": [item for item in default_wishlist if item.get("tierKey") == "stable"],
        "safe": [item for item in default_wishlist if item.get("tierKey") == "safe"],
    }
    selected = results["aspire"] + results["stable"] + results["safe"]
    total = len(selected)
    target_units = strategy["targetUnits"]
    if total == 0:
        message = "当前硬条件和策略分数段下没有可用候选；请放宽专业、省份或自定义分数段。"
    elif total < target_units:
        message = f"当前策略目标为{target_units}个正式志愿，已生成{total}个真实候选；不足部分不会用无关专业硬凑。"
    else:
        message = f"已按当前冲稳保策略生成{total}个正式志愿，并提供{len(candidate_pool)}个候选供拖拽选择。"

    fill_summary = _fill_summary(selected, target_units, len(candidates))
    formal_shortages = _formal_shortages(default_wishlist, strategy)
    notes = list(fill_summary.get("notes", []))
    for shortage in formal_shortages:
        if shortage["missing"] > 0:
            notes.append(
                f"{TIER_LABELS[shortage['tier']]}{shortage['scoreBand']}正式志愿仍缺 {shortage['missing']} 个：目标 {shortage['targetSlots']} 个，当前 {shortage['actual']} 个。"
            )
    fill_summary["notes"] = notes
    expansion_suggestions = [{"reason": note, "university": "", "major": ""} for note in notes]

    return {
        **results,
        "strategy": {**strategy, "shortages": shortages},
        "candidatePool": candidate_pool,
        "defaultWishlist": default_wishlist,
        "insufficientData": total == 0,
        "relaxed": bool(shortages),
        "filterSummary": {
            "subjects": _list(profile.get("subjects")),
            "directionType": profile.get("directionType") or "综合类",
            "provincePreferences": filters["provinces"],
            "batchPreferences": filters["batches"],
            "majorCategories": filters["categories"],
            "majorPreferences": filters["majors"],
        },
        "message": message,
        "targetUnits": target_units,
        "totalUnits": total,
        "tierTargets": {
            tier: sum(band["targetSlots"] for band in strategy["bands"] if band["tier"] == tier)
            for tier in ["aspire", "stable", "safe"]
        },
        "fillSummary": fill_summary,
        "expansionSuggestions": expansion_suggestions,
    }
