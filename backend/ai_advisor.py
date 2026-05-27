from __future__ import annotations

import json
import os
from typing import Any

import requests


FORBIDDEN_PHRASES = {
    "稳录": "需结合官方信息核验",
    "保录": "需结合官方信息核验",
    "必上": "需结合官方信息核验",
    "包录取": "需结合官方信息核验",
}


def sanitize_ai_text(text: str) -> str:
    safe = text or ""
    for forbidden, replacement in FORBIDDEN_PHRASES.items():
        safe = safe.replace(forbidden, replacement)
    return safe


def build_fallback_advice(profile: dict[str, Any], recommendations: dict[str, Any]) -> dict[str, Any]:
    counts = {
        "冲刺": len(recommendations.get("aspire", [])),
        "稳妥": len(recommendations.get("stable", [])),
        "保底": len(recommendations.get("safe", [])),
    }
    rank_note = "位次为估算值，建议拿到正式一分一段位次后重新生成。" if profile.get("rankEstimated") else "位次来自用户填写。"
    majors = "、".join(profile.get("majorPreferences") or profile.get("majorCategories") or [profile.get("majorPreference") or "不限"])
    provinces = "、".join(profile.get("provincePreferences") or ["不限"])
    return {
        "title": "AI建议暂不可用，已生成规则版参考建议",
        "sections": [
            {
                "heading": "整体定位",
                "content": f"当前分数 {profile.get('score')}，参考位次 {profile.get('rank')}。{rank_note}",
            },
            {
                "heading": "志愿梯度",
                "content": f"本次匹配到冲刺 {counts['冲刺']} 条、稳妥 {counts['稳妥']} 条、保底 {counts['保底']} 条。建议以稳妥和保底为主体，冲刺志愿控制数量。",
            },
            {
                "heading": "专业与省份",
                "content": f"已优先匹配“{majors}”方向，并参考院校省份“{provinces}”。如果结果较少，可适当放宽省份或专业筛选。",
            },
            {
                "heading": "风险提醒",
                "content": "仅供参考。正式填报前请逐条核验浙江省教育考试院、高校招生章程、选科要求、学费、体检和单科限制。",
            },
        ],
        "source": "fallback",
    }


def build_prompt(profile: dict[str, Any], recommendations: dict[str, Any]) -> str:
    payload = {
        "考生信息": profile,
        "推荐数量": {
            "冲刺": len(recommendations.get("aspire", [])),
            "稳妥": len(recommendations.get("stable", [])),
            "保底": len(recommendations.get("safe", [])),
        },
        "要求": [
            "只做参考建议，不承诺录取。",
            "不要使用稳录、保录、必上、包录取等表达。",
            "输出整体定位、专业方向、志愿排序、风险提醒。",
        ],
    }
    return "请基于以下信息生成浙江普通类高考志愿参考建议：\n" + json.dumps(payload, ensure_ascii=False)


def generate_ai_advice(profile: dict[str, Any], recommendations: dict[str, Any]) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("AI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        return build_fallback_advice(profile, recommendations)

    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "你是谨慎、合规的高考志愿辅助顾问。"},
                    {"role": "user", "content": build_prompt(profile, recommendations)},
                ],
                "temperature": 0.3,
            },
            timeout=25,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return {
            "title": "AI个性化志愿建议",
            "sections": [{"heading": "AI分析", "content": sanitize_ai_text(content)}],
            "source": "ai",
        }
    except Exception as exc:
        fallback = build_fallback_advice(profile, recommendations)
        fallback["title"] = "AI建议暂不可用，已使用安全模板建议"
        fallback["error"] = str(exc)
        return fallback
