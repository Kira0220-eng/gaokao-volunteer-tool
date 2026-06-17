from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, request, send_from_directory
from flask_cors import CORS

from backend.ai_advisor import generate_ai_advice
from backend.data_store import DataStore
from backend.official_admissions import import_zhejiang_exam_excels
from backend.official_sync import download_official_sources
from backend.profile import normalize_profile
from backend.recommender import recommend_choices, strategy_for_risk_preference
from backend.subject_requirements import SUBJECT_REQUIREMENTS_SOURCE, download_subject_requirement_pages
from backend.xlsx_export import build_template_workbook_bytes, build_wishlist_workbook_bytes


DISCLAIMER = "本工具只做浙江普通类志愿参考和官方来源核对辅助，不承诺录取，不替代浙江省正式填报系统。正式填报前请回到官方来源核对后再使用。"


def server_config_from_env() -> dict[str, Any]:
    host = os.environ.get("GAOKAO_HOST", "127.0.0.1").strip() or "127.0.0.1"
    try:
        port = int(os.environ.get("GAOKAO_PORT", "5000"))
    except ValueError:
        port = 5000
    return {"host": host, "port": port}


def create_app(db_path: str | Path = "data/admissions.db") -> Flask:
    static_dir = Path(__file__).resolve().parent.parent / "frontend"
    app = Flask(__name__, static_folder=str(static_dir), static_url_path="")
    CORS(app)
    store = DataStore(db_path)
    store.initialize()
    if store.official_program_count() == 0:
        store.seed_official_reference_data()

    def data_stats() -> dict[str, int]:
        return store.official_data_stats()

    def data_notice(stats: dict[str, int]) -> str:
        warnings = stats.get("dataQuality", {}).get("fieldCompletenessWarnings", [])
        warning_text = f"仍有字段需复核：{'；'.join(warnings[:2])}。" if warnings else ""
        return (
            f"当前官方投档库 {stats['officialExamProgramCount']} 条；"
            f"高校官网补充 {stats['schoolOfficialSupplementCount']} 条；"
            f"AI 已自动整理官方投档线，可先用于筛选、排序和参考。{warning_text}"
            "正式填报前请回到官方来源核对。"
        )

    @app.get("/")
    def index():
        return send_from_directory(static_dir, "index.html")

    @app.get("/api/health")
    def health():
        stats = data_stats()
        return jsonify(
            {
                "status": "ok",
                "programCount": store.program_count(),
                "officialProgramCount": store.official_program_count(),
                **stats,
                "disclaimer": DISCLAIMER,
            }
        )

    @app.get("/api/options")
    def options():
        return jsonify(store.list_options(request.args.get("q") or None))

    @app.get("/api/sources")
    def sources():
        return jsonify({"sources": store.list_sources(), "disclaimer": DISCLAIMER})

    @app.post("/api/recommend")
    def recommend():
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        try:
            profile = normalize_profile(payload, store.list_rank_segments())
        except ValueError as exc:
            return jsonify({"error": str(exc), "disclaimer": DISCLAIMER}), 400

        try:
            recommendations = recommend_choices(
                store.list_recommendation_programs(),
                profile,
                strategy_config=payload.get("strategy") or strategy_for_risk_preference(payload.get("riskPreference")),
            )
        except ValueError as exc:
            return jsonify({"error": str(exc), "disclaimer": DISCLAIMER}), 400
        advice = generate_ai_advice(profile, recommendations)
        stats = data_stats()
        return jsonify(
            {
                "profile": profile,
                "recommendations": recommendations,
                "advice": advice,
                "dataStats": stats,
                "dataNotice": data_notice(stats),
                "disclaimer": DISCLAIMER,
            }
        )

    @app.post("/api/data/sync")
    def sync_data():
        before = store.official_program_count()
        results = download_official_sources()
        store.upsert_sources_from_results(results)
        store.seed_official_reference_data()
        saved_excels = [
            saved_file
            for result in results
            for saved_file in result.get("savedFiles", [])
            if str(saved_file).lower().endswith(".xls")
        ]
        parsed_results = import_zhejiang_exam_excels(store, files=saved_excels)
        subject_rows, subject_result = download_subject_requirement_pages(
            store.list_school_codes(),
            store.list_school_names(),
        )
        store.import_subject_requirements(subject_rows, SUBJECT_REQUIREMENTS_SOURCE)
        results.append(subject_result)
        after = store.official_program_count()
        stats = data_stats()
        return jsonify(
            {
                "status": "ok",
                "results": results,
                "parsedResults": parsed_results,
                "subjectRequirementParsedCount": len(subject_rows),
                "sources": store.list_sources(),
                "importedCount": max(after - before, 0),
                "totalOfficialPrograms": after,
                "dataStats": stats,
                "notice": "已下载/刷新官方来源，并同步更新可用参考数据；AI 自动整理官方来源，可以先用于筛选、排序和参考，正式填报前请回到官方来源核对。",
            }
        )

    @app.post("/api/data/import")
    def import_data():
        before = store.official_program_count()
        store.seed_official_reference_data()
        after = store.official_program_count()
        return jsonify(
            {
                "status": "ok",
                "importedCount": max(after - before, 0),
                "totalOfficialPrograms": after,
                "sources": store.list_sources(),
                "notice": "已导入官方公开来源参考数据，并由 AI 自动整理官方来源；可以先用于筛选、排序和参考，正式填报前请回到官方来源核对。",
            }
        )

    @app.get("/api/recommend/export")
    def export_recommend_template():
        return Response(
            build_template_workbook_bytes(),
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=recommendation-export-template.xlsx"},
        )

    @app.post("/api/wishlist/export")
    def export_wishlist():
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        rows = payload.get("rows")
        if not isinstance(rows, list):
            return jsonify({"error": "导出失败：缺少右侧志愿表数据。", "disclaimer": DISCLAIMER}), 400
        return Response(
            build_wishlist_workbook_bytes(rows),
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=right-side-80-wishlist.xlsx"},
        )

    @app.get("/api/wishlist")
    def get_wishlist():
        data = store.load_wishlist()
        return jsonify({**data, "disclaimer": DISCLAIMER})

    @app.put("/api/wishlist")
    def put_wishlist():
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        rows = payload.get("rows")
        if not isinstance(rows, list):
            return jsonify({"error": "保存失败：缺少右侧志愿表数据。", "disclaimer": DISCLAIMER}), 400
        try:
            data = store.save_wishlist(rows)
        except ValueError as exc:
            return jsonify({"error": str(exc), "disclaimer": DISCLAIMER}), 400
        return jsonify({**data, "status": "ok", "disclaimer": DISCLAIMER})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(**server_config_from_env(), debug=False)
