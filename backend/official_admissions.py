from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

from backend.data_store import MAJOR_TAXONOMY, OFFICIAL_SOURCES, DataStore
from backend.program_enrichment import (
    build_program_note,
    infer_cooperation,
    infer_major_category_from_taxonomy,
    normalize_school_name,
)


UNKNOWN_REVIEW = "待核验"
ZHEJIANG_EXAM_SOURCE_TYPE = "zhejiang_exam"
LOCATION_REFERENCE_PDF = "data/official_sources/a9189771c9514010accbac9b2699af95.pdf"
EDUCATION_MINISTRY_LOCATION_XLS = "data/official_sources/W020250729615142156867.xls"
VERIFIED_LOCATION_FILE = "data/verified_school_locations.json"
DIRECT_CONTROLLED_LOCATIONS = {"北京", "上海", "天津", "重庆", "香港", "澳门", "台湾"}


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _int_value(value: Any) -> int | None:
    text = _text(value).replace(",", "")
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def _header_map(header: Iterable[Any]) -> dict[str, int]:
    normalized = [_text(item) for item in header]
    aliases = {
        "school_code": ["学校代号", "院校代号", "院校代码", "学校代码"],
        "university": ["学校名称", "院校名称", "学校", "院校"],
        "major_code": ["专业代号", "专业代码"],
        "major": ["专业名称", "专业", "专业（类）名称"],
        "plan_count": ["计划数", "招生计划", "计划"],
        "min_score": ["分数线", "最低分", "投档分", "分数"],
        "min_rank": ["位次", "最低位次", "投档位次"],
    }
    result: dict[str, int] = {}
    for key, names in aliases.items():
        for name in names:
            if name in normalized:
                result[key] = normalized.index(name)
                break
    required = {"school_code", "university", "major_code", "major", "plan_count", "min_score", "min_rank"}
    missing = sorted(required - set(result))
    if missing:
        raise ValueError(f"官方投档表缺少字段：{', '.join(missing)}")
    return result


def _normalize_university_name(university: str) -> str:
    return normalize_school_name(university)


def _parse_location_text(location: str) -> tuple[str, str] | None:
    clean = re.sub(r"\s+", "", _text(location))
    if not clean:
        return None
    if "·" in clean:
        province, city = clean.split("·", 1)
        if province and city:
            return province, city
    if clean in DIRECT_CONTROLLED_LOCATIONS:
        return clean, clean
    return None


def extract_locations_from_reference_text(text: str) -> dict[str, tuple[str, str]]:
    locations: dict[str, tuple[str, str]] = {}
    pending_code = ""
    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if not line:
            continue
        if re.fullmatch(r"\d{4}", line):
            pending_code = line
            continue
        if pending_code and not re.match(r"^\d{4}\s+", line):
            line = f"{pending_code} {line}"
            pending_code = ""
        if not re.match(r"^\d{4}\s+", line):
            continue
        pending_code = ""
        line = line.replace("（", "(").replace("）", ")")
        name_part = re.sub(r"^\d{4}\s+", "", line).strip()
        groups = re.findall(r"\(([^()]+)\)", name_part)
        if not groups:
            continue
        parsed_location = _parse_location_text(groups[-1])
        if not parsed_location:
            continue
        university = _normalize_university_name(name_part)
        if university:
            locations[university] = parsed_location
    return locations


def _normalize_moe_province_heading(text: str) -> str:
    clean = _text(text)
    clean = re.sub(r"[（(].*$", "", clean)
    replacements = {
        "北京市": "北京",
        "天津市": "天津",
        "上海市": "上海",
        "重庆市": "重庆",
        "河北省": "河北",
        "山西省": "山西",
        "内蒙古自治区": "内蒙古",
        "辽宁省": "辽宁",
        "吉林省": "吉林",
        "黑龙江省": "黑龙江",
        "江苏省": "江苏",
        "浙江省": "浙江",
        "安徽省": "安徽",
        "福建省": "福建",
        "江西省": "江西",
        "山东省": "山东",
        "河南省": "河南",
        "湖北省": "湖北",
        "湖南省": "湖南",
        "广东省": "广东",
        "广西壮族自治区": "广西",
        "海南省": "海南",
        "四川省": "四川",
        "贵州省": "贵州",
        "云南省": "云南",
        "西藏自治区": "西藏",
        "陕西省": "陕西",
        "甘肃省": "甘肃",
        "青海省": "青海",
        "宁夏回族自治区": "宁夏",
        "新疆维吾尔自治区": "新疆",
        "香港特别行政区": "香港",
        "澳门特别行政区": "澳门",
        "台湾省": "台湾",
        "新疆生产建设兵团": "新疆",
    }
    return replacements.get(clean, clean)


def _normalize_moe_city(text: str, province: str) -> str:
    clean = _text(text)
    if not clean:
        return ""
    if clean in {"北京市", "天津市", "上海市", "重庆市"}:
        return clean[:-1]
    if province in DIRECT_CONTROLLED_LOCATIONS:
        return province
    if clean.endswith("市"):
        return clean[:-1]
    return clean


def extract_locations_from_moe_rows(rows: Iterable[Iterable[Any]]) -> dict[str, tuple[str, str]]:
    locations: dict[str, tuple[str, str]] = {}
    current_province = ""
    for row in rows:
        values = [_text(item) for item in row]
        if not any(values):
            continue
        heading = values[0]
        if re.match(r"^[^\s（(]+[（(]\d+所[）)]$", heading):
            current_province = _normalize_moe_province_heading(heading)
            continue
        if heading == "序号" or len(values) < 5:
            continue
        university = _text(values[1])
        city = _normalize_moe_city(values[4], current_province)
        if not university or not current_province or not city:
            continue
        normalized = _normalize_university_name(university)
        if normalized:
            locations[normalized] = (current_province, city)
        locations[university] = (current_province, city)
    return locations


def load_moe_locations(xls_path: str | Path = EDUCATION_MINISTRY_LOCATION_XLS) -> dict[str, tuple[str, str]]:
    path = Path(xls_path)
    if not path.exists():
        return {}

    import xlrd

    book = xlrd.open_workbook(str(path), on_demand=True)
    try:
        sheet = book.sheet_by_index(0)
        rows = ([sheet.cell_value(row, col) for col in range(sheet.ncols)] for row in range(sheet.nrows))
        return extract_locations_from_moe_rows(rows)
    finally:
        book.release_resources()


def load_verified_locations(json_path: str | Path = VERIFIED_LOCATION_FILE) -> dict[str, tuple[str, str]]:
    path = Path(json_path)
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}

    schools = payload.get("schools") if isinstance(payload, dict) else None
    if not isinstance(schools, dict):
        return {}

    locations: dict[str, tuple[str, str]] = {}
    for university, meta in schools.items():
        if not isinstance(meta, dict):
            continue
        province = _text(meta.get("province"))
        city = _text(meta.get("city"))
        if not province or not city:
            continue
        normalized = _normalize_university_name(university)
        if normalized:
            locations[normalized] = (province, city)
        raw = _text(university)
        if raw:
            locations[raw] = (province, city)
    return locations


def load_reference_locations(
    pdf_path: str | Path = LOCATION_REFERENCE_PDF,
    moe_xls_path: str | Path = EDUCATION_MINISTRY_LOCATION_XLS,
    verified_file: str | Path = VERIFIED_LOCATION_FILE,
) -> dict[str, tuple[str, str]]:
    from pypdf import PdfReader

    locations: dict[str, tuple[str, str]] = {}
    path = Path(pdf_path)
    if path.exists():
        reader = PdfReader(str(path))
        combined = "\n".join((page.extract_text() or "") for page in reader.pages)
        locations.update(extract_locations_from_reference_text(combined))
    locations.update(load_moe_locations(moe_xls_path))
    locations.update(load_verified_locations(verified_file))
    return locations


def infer_school_location(
    university: str,
    location_map: dict[str, tuple[str, str]] | None = None,
) -> tuple[str, str]:
    normalized = _normalize_university_name(university)
    if location_map:
        if normalized and normalized in location_map:
            return location_map[normalized]
        raw = _text(university)
        if raw in location_map:
            return location_map[raw]
    return UNKNOWN_REVIEW, UNKNOWN_REVIEW


def infer_major_category(major: str) -> tuple[str, str]:
    return infer_major_category_from_taxonomy(major, MAJOR_TAXONOMY)


def parse_zhejiang_admission_rows(
    rows: Iterable[Iterable[Any]],
    *,
    source_key: str,
    source_url: str,
    source_title: str,
    source_file: str,
    batch: str,
    year: int,
    location_map: dict[str, tuple[str, str]] | None = None,
) -> list[dict[str, Any]]:
    iterator = iter(rows)
    header = next(iterator, None)
    if header is None:
        return []
    columns = _header_map(header)
    programs: list[dict[str, Any]] = []
    for row in iterator:
        values = list(row)
        university = _text(values[columns["university"]])
        major = _text(values[columns["major"]])
        min_score = _int_value(values[columns["min_score"]])
        min_rank = _int_value(values[columns["min_rank"]])
        plan_count = _int_value(values[columns["plan_count"]])
        if not university or not major or min_score is None or min_rank is None:
            continue
        province, city = infer_school_location(university, location_map=location_map)
        major_category, major_tags = infer_major_category(major)
        source_excerpt = "来自浙江省教育考试院官方投档分数线表；院校所在地按官方招生资料核验，其他字段仍需回到高校官网/选考要求表复核。"
        cooperation = infer_cooperation(major)
        programs.append(
            {
                "university": university,
                "major": major,
                "city": city,
                "province": province,
                "school_province": province,
                "required_subjects": UNKNOWN_REVIEW,
                "subject": UNKNOWN_REVIEW,
                "major_category": major_category,
                "major_tags": major_tags,
                "school_type": UNKNOWN_REVIEW,
                "cooperation": cooperation,
                "min_score": min_score,
                "min_rank": min_rank,
                "year": year,
                "source": source_title,
                "source_key": source_key,
                "source_url": source_url,
                "source_title": source_title,
                "source_file": source_file,
                "source_status": "official_exam_parsed",
                "source_excerpt": source_excerpt,
                "verify_required": 1,
                "source_type": ZHEJIANG_EXAM_SOURCE_TYPE,
                "school_code": _text(values[columns["school_code"]]),
                "major_code": _text(values[columns["major_code"]]),
                "batch": batch,
                "plan_count": plan_count or 0,
                "tuition": "",
                "program_note": build_program_note(major),
            }
        )
    return programs


def parse_zhejiang_admission_workbook(
    path: str | Path,
    *,
    source_key: str,
    source_url: str,
    source_title: str,
    batch: str,
    year: int,
    location_map: dict[str, tuple[str, str]] | None = None,
) -> list[dict[str, Any]]:
    import xlrd

    file_path = Path(path)
    book = xlrd.open_workbook(str(file_path))
    programs: list[dict[str, Any]] = []
    for sheet in book.sheets():
        sheet_rows = ([sheet.cell_value(row, col) for col in range(sheet.ncols)] for row in range(sheet.nrows))
        programs.extend(
            parse_zhejiang_admission_rows(
                sheet_rows,
                source_key=source_key,
                source_url=source_url,
                source_title=source_title,
                source_file=str(file_path),
                batch=batch,
                year=year,
                location_map=location_map,
            )
        )
    return programs


def detect_zhejiang_source_from_workbook(path: str | Path) -> dict[str, Any] | None:
    import xlrd

    file_path = Path(path)
    book = xlrd.open_workbook(str(file_path), on_demand=True)
    sheet_names = " ".join(book.sheet_names())
    book.release_resources()
    if "第二段" in sheet_names:
        key = "zj-2025-second-line"
        batch = "第二段"
    elif "普通类" in sheet_names or "tdx2025" in sheet_names:
        key = "zj-2025-first-line"
        batch = "第一段"
    else:
        return None
    source = next(item for item in OFFICIAL_SOURCES if item["source_key"] == key)
    return {**source, "batch": batch}


def import_zhejiang_exam_excels(
    store: DataStore,
    files: Iterable[str | Path] | None = None,
    source_dir: str | Path = "data/official_sources",
    location_reference_pdf: str | Path = LOCATION_REFERENCE_PDF,
) -> list[dict[str, Any]]:
    paths = [Path(item) for item in files] if files is not None else list(Path(source_dir).glob("*.xls"))
    location_map = load_reference_locations(location_reference_pdf)
    imported: list[dict[str, Any]] = []
    for path in paths:
        source = detect_zhejiang_source_from_workbook(path)
        if not source:
            continue
        programs = parse_zhejiang_admission_workbook(
            path,
            source_key=source["source_key"],
            source_url=source["source_url"],
            source_title=source["source_title"],
            batch=source["batch"],
            year=source["year"],
            location_map=location_map,
        )
        store.import_official_programs(source, programs)
        imported.append(
            {
                "sourceKey": source["source_key"],
                "sourceTitle": source["source_title"],
                "sourceFile": str(path),
                "batch": source["batch"],
                "parsedCount": len(programs),
            }
        )
    return imported
