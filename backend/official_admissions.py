from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from backend.data_store import MAJOR_TAXONOMY, OFFICIAL_SOURCES, DataStore


UNKNOWN_REVIEW = "待核验"
ZHEJIANG_EXAM_SOURCE_TYPE = "zhejiang_exam"


CITY_PROVINCE_HINTS = {
    "北京": "北京",
    "上海": "上海",
    "天津": "天津",
    "重庆": "重庆",
    "杭州": "浙江",
    "宁波": "浙江",
    "温州": "浙江",
    "嘉兴": "浙江",
    "湖州": "浙江",
    "绍兴": "浙江",
    "金华": "浙江",
    "衢州": "浙江",
    "舟山": "浙江",
    "台州": "浙江",
    "丽水": "浙江",
    "南京": "江苏",
    "苏州": "江苏",
    "无锡": "江苏",
    "常州": "江苏",
    "南通": "江苏",
    "扬州": "江苏",
    "镇江": "江苏",
    "徐州": "江苏",
    "盐城": "江苏",
    "淮阴": "江苏",
    "淮安": "江苏",
    "连云港": "江苏",
    "武汉": "湖北",
    "襄阳": "湖北",
    "宜昌": "湖北",
    "黄冈": "湖北",
    "荆州": "湖北",
    "广州": "广东",
    "深圳": "广东",
    "珠海": "广东",
    "佛山": "广东",
    "东莞": "广东",
    "合肥": "安徽",
    "芜湖": "安徽",
    "福州": "福建",
    "厦门": "福建",
    "泉州": "福建",
    "南昌": "江西",
    "济南": "山东",
    "青岛": "山东",
    "烟台": "山东",
    "郑州": "河南",
    "洛阳": "河南",
    "长沙": "湖南",
    "湘潭": "湖南",
    "成都": "四川",
    "绵阳": "四川",
    "西安": "陕西",
    "兰州": "甘肃",
    "西宁": "青海",
    "银川": "宁夏",
    "乌鲁木齐": "新疆",
    "呼和浩特": "内蒙古",
    "包头": "内蒙古",
    "沈阳": "辽宁",
    "大连": "辽宁",
    "长春": "吉林",
    "哈尔滨": "黑龙江",
    "石家庄": "河北",
    "保定": "河北",
    "秦皇岛": "河北",
    "太原": "山西",
    "南宁": "广西",
    "桂林": "广西",
    "海口": "海南",
    "贵阳": "贵州",
    "昆明": "云南",
    "拉萨": "西藏",
    "香港": "香港",
    "澳门": "澳门",
    "台湾": "台湾",
}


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


def infer_school_location(university: str) -> tuple[str, str]:
    for hint, province in CITY_PROVINCE_HINTS.items():
        if hint in university:
            return province, hint
    for province in set(CITY_PROVINCE_HINTS.values()):
        if province in university:
            return province, province
    return UNKNOWN_REVIEW, UNKNOWN_REVIEW


def infer_major_category(major: str) -> tuple[str, str]:
    clean_major = _text(major)
    for category, majors in MAJOR_TAXONOMY.items():
        if category in clean_major:
            return category, f"{clean_major},{category}"
        for known_major in majors:
            if known_major and known_major in clean_major:
                return category, f"{clean_major},{known_major},{category}"
    keyword_categories = [
        ("计算机类", ["计算机", "软件", "人工智能", "网络空间", "数据科学", "信息安全", "物联网"]),
        ("工科类", ["工科", "电子", "自动化", "机械", "电气", "通信", "工程"]),
        ("医学类", ["医学", "临床", "口腔", "药学", "护理"]),
        ("经济类", ["经济", "金融", "贸易"]),
        ("管理类", ["管理", "会计", "财务"]),
        ("语言类", ["英语", "翻译", "语言", "外国语", "日语", "法语", "德语"]),
        ("文史法类", ["法学", "新闻", "传播", "历史", "社会"]),
        ("理学类", ["数学", "物理", "化学", "生物", "地理", "理科"]),
        ("农学类", ["农学", "园林", "动物", "食品"]),
        ("艺术体育类", ["艺术", "体育", "音乐", "美术"]),
        ("师范教育类", ["师范", "教育", "心理"]),
    ]
    for category, keywords in keyword_categories:
        if any(keyword in clean_major for keyword in keywords):
            return category, f"{clean_major},{category}"
    return "未分类", clean_major


def parse_zhejiang_admission_rows(
    rows: Iterable[Iterable[Any]],
    *,
    source_key: str,
    source_url: str,
    source_title: str,
    source_file: str,
    batch: str,
    year: int,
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
        province, city = infer_school_location(university)
        major_category, major_tags = infer_major_category(major)
        source_excerpt = "来自浙江省教育考试院官方投档分数线表；选科要求和院校省份仍需用高校官网/选考要求表继续核验。"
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
                "cooperation": "否",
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
) -> list[dict[str, Any]]:
    paths = [Path(item) for item in files] if files is not None else list(Path(source_dir).glob("*.xls"))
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
