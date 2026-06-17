from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin
import re

import requests

from backend.official_sync import _decode_html_response

SUBJECT_REQUIREMENTS_SOURCE = {
    "source_key": "zj-2024-subject-requirements",
    "source_title": "浙江省2024年普通高校招生专业选考科目要求",
    "source_url": "https://www.zjzs.net/col/col173/index.html",
    "source_file": "data/official_sources/col173_index.html",
    "year": 2024,
    "status": "downloaded",
    "counts_as_parse_completion": True,
}

SUBJECT_REQUIREMENTS_INDEX_URL = "https://www.zjzs.net/col/xk2024/allcollege.html"


def normalize_subject_requirement(text: str) -> str:
    value = str(text or "").strip()
    if not value or "不提科目要求" in value:
        return "不限"
    value = re.sub(r"\(\d+门科目考生.*?\)", "", value)
    value = value.replace("、", ",")
    value = value.replace(" ", "")
    return value.strip(",")


class _SubjectRequirementParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.in_code = False
        self.current_row: list[str] = []
        self.current_cell: list[str] = []
        self.rows: list[list[str]] = []
        self.headers: list[str] = []
        self.title = ""
        self.school_code = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "span":
            attrs_map = dict(attrs)
            cls = attrs_map.get("class", "")
            if "renmin" in cls:
                self.in_title = True
            if "lcode" in cls:
                self.in_code = True
        elif tag in {"td", "th"}:
            self.current_cell = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "span":
            self.in_title = False
            self.in_code = False
        elif tag in {"td", "th"}:
            self.current_row.append("".join(self.current_cell).strip())
        elif tag == "tr":
            if self.current_row:
                self.rows.append(self.current_row)
            self.current_row = []
        elif tag == "table" and not self.headers and self.rows:
            self.headers = self.rows[0]

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if not text:
            return
        if self.in_title:
            self.title += text
        elif self.in_code:
            match = re.search(r"院校国标码：(\d+)", text)
            if match:
                self.school_code = match.group(1)
        elif self.current_cell is not None:
            self.current_cell.append(text)


def parse_school_requirement_page(html: str, page_url: str) -> list[dict[str, Any]]:
    parser = _SubjectRequirementParser()
    parser.feed(html)
    university = parser.title.replace("2024年普通高校招生专业选考科目要求", "").strip() or parser.title.strip()
    school_code = parser.school_code
    rows = []
    for row in parser.rows[1:]:
        if len(row) < 3:
            continue
        level, major, requirement = row[:3]
        included = row[3] if len(row) > 3 else ""
        rows.append(
            {
                "university": university,
                "school_code": school_code,
                "level": level,
                "major": major,
                "required_subjects": normalize_subject_requirement(requirement),
                "included_majors": included,
                "source_url": page_url,
                "source_title": parser.title,
            }
        )
    return rows


def school_requirement_page_urls() -> list[tuple[str, str]]:
    base = "https://www.zjzs.net/col/xk2024/"
    html = requests.get(SUBJECT_REQUIREMENTS_INDEX_URL, timeout=20).text
    urls = re.findall(r'href="([0-9]+\.html)"[^>]*>([^<]+)</a>', html)
    return [(title.strip(), urljoin(base, href)) for href, title in urls]


def download_subject_requirement_pages(
    school_codes: list[str] | None = None,
    school_names: list[str] | None = None,
    dest_dir: str | Path = "data/official_sources/xk2024",
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    destination = Path(dest_dir)
    destination.mkdir(parents=True, exist_ok=True)
    source_path = destination.parent / "col173_index.html"
    index_path = destination / "allcollege.html"
    try:
        source_html = _decode_html_response(requests.get(SUBJECT_REQUIREMENTS_SOURCE["source_url"], timeout=20))
    except requests.RequestException:
        source_html = source_path.read_text(encoding="utf-8") if source_path.exists() else ""
    source_path.write_text(source_html, encoding="utf-8")
    try:
        index_html = _decode_html_response(requests.get(SUBJECT_REQUIREMENTS_INDEX_URL, timeout=20))
    except requests.RequestException:
        index_html = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
    index_path.write_text(index_html, encoding="utf-8")
    available_codes = set(re.findall(r'href="([0-9]+)\.html"', index_html))
    school_index = _parse_school_index(index_html)
    wanted_codes = set(school_codes or [])
    if school_names:
        for name in school_names:
            code = school_index.get(name) or school_index.get(_normalize_school_name(name))
            if code:
                wanted_codes.add(code)
    if not wanted_codes:
        wanted_codes = available_codes
    rows: list[dict[str, Any]] = []
    failed = 0
    saved_files = [str(source_path), str(index_path)]
    for code in wanted_codes:
        if code not in available_codes and (school_codes is not None or school_names is not None):
            continue
        url = f"https://www.zjzs.net/col/xk2024/{code}.html"
        page_path = destination / f"{code}.html"
        try:
            try:
                html = _decode_html_response(requests.get(url, timeout=20))
            except requests.RequestException:
                html = page_path.read_text(encoding="utf-8") if page_path.exists() else ""
                if not html:
                    raise
            rows.extend(parse_school_requirement_page(html, url))
            page_path.write_text(html, encoding="utf-8")
            saved_files.append(str(page_path))
        except Exception:
            failed += 1
    result = {
        "url": SUBJECT_REQUIREMENTS_SOURCE["source_url"],
        "sourceKey": SUBJECT_REQUIREMENTS_SOURCE["source_key"],
        "title": SUBJECT_REQUIREMENTS_SOURCE["source_title"],
        "year": SUBJECT_REQUIREMENTS_SOURCE["year"],
        "status": "parsed" if rows else "error",
        "savedFiles": saved_files,
        "parsedCount": len(rows),
        "failedCount": failed,
        "message": f"已解析选考科目要求 {len(rows)} 条。",
    }
    return rows, result


def _normalize_school_name(name: str) -> str:
    return str(name or "").replace("（", "(").replace("）", ")").replace(" ", "").strip()


def _parse_school_index(html: str) -> dict[str, str]:
    rows = re.findall(
        r"<tr[^>]*>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(\d+)</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*><a href=\"(\d+)\.html\"",
        html,
        re.S,
    )
    school_index: dict[str, str] = {}
    for _, code, name_html, href_code in rows:
        name = re.sub(r"<.*?>", "", name_html).strip()
        school_index[name] = href_code or code
        school_index[_normalize_school_name(name)] = href_code or code
    return school_index
