from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, request, send_from_directory
from flask_cors import CORS

from backend.ai_advisor import generate_ai_advice
from backend.data_store import DataStore
from backend.official_sync import download_official_sources
from backend.profile import normalize_profile
from backend.recommender import recommend_choices
from backend.wishlist import annotated_to_csv, annotate_wishlist, parse_wishlist_csv


DISCLAIMER = "本工具仅基于历年数据与AI算法提供参考建议，不替代官方考试院填报系统，最终填报请以浙江省教育考试院及高校官方信息为准。"


def create_app(db_path: str | Path = "data/admissions.db") -> Flask:
    static_dir = Path(__file__).resolve().parent.parent / "frontend"
    app = Flask(__name__, static_folder=str(static_dir), static_url_path="")
    CORS(app)
    store = DataStore(db_path)
    store.initialize()
    if store.program_count() == 0:
        store.seed_demo_data()

    @app.get("/")
    def index():
        return send_from_directory(static_dir, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "programCount": store.program_count(),
                "disclaimer": DISCLAIMER,
            }
        )

    @app.post("/api/recommend")
    def recommend():
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        try:
            profile = normalize_profile(payload, store.list_rank_segments())
        except ValueError as exc:
            return jsonify({"error": str(exc), "disclaimer": DISCLAIMER}), 400

        recommendations = recommend_choices(store.list_programs(), profile)
        advice = generate_ai_advice(profile, recommendations)
        return jsonify(
            {
                "profile": profile,
                "recommendations": recommendations,
                "advice": advice,
                "dataNotice": "当前包含示例数据；官方数据下载后仍需人工核验字段格式和来源。",
                "disclaimer": DISCLAIMER,
            }
        )

    @app.post("/api/data/sync")
    def sync_data():
        results = download_official_sources()
        return jsonify(
            {
                "status": "ok",
                "results": results,
                "notice": "已尽量下载官方页面和附件；不同年份格式可能不同，正式使用前需要核验解析结果。",
            }
        )

    @app.get("/api/wishlist/template")
    def wishlist_template():
        csv_text = "院校,专业,省份\n浙江大学,工科试验班,浙江\n杭州电子科技大学,软件工程,浙江\n"
        return Response(
            "\ufeff" + csv_text,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=wishlist-template.csv"},
        )

    @app.post("/api/wishlist/annotate")
    def wishlist_annotate():
        if "file" not in request.files:
            return jsonify({"error": "请上传CSV志愿名单文件。", "disclaimer": DISCLAIMER}), 400
        payload = request.form.to_dict(flat=True)
        for key in ["subjects", "provincePreferences", "majorCategories", "majorPreferences"]:
            if key in payload:
                payload[key] = [item for item in payload[key].split(",") if item]
        try:
            profile = normalize_profile(payload, store.list_rank_segments())
            rows = parse_wishlist_csv(request.files["file"].read())
            annotated = annotate_wishlist(rows, profile)
        except ValueError as exc:
            return jsonify({"error": str(exc), "disclaimer": DISCLAIMER}), 400
        csv_text = annotated_to_csv(annotated)
        return Response(
            "\ufeff" + csv_text,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=filled-wishlist.csv"},
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
