from __future__ import annotations

import argparse
import html
import json
import re
import sqlite3
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable
from urllib.parse import quote, urlparse

import requests
import urllib3

from backend.official_admissions import LOCATION_REFERENCE_PDF, load_reference_locations


urllib3.disable_warnings()

DB_PATH = Path("data/admissions.db")
OUTPUT_PATH = Path("data/verified_school_locations.json")
SEARCH_DELAY_SECONDS = 1.2
SEARCH_TIMEOUT = 20
PAGE_TIMEOUT = 20
BLOCKED_HOST_SUFFIXES = (
    "sogou.com",
    "sogoucdn.com",
    "gaokao.cn",
    "chsi.com.cn",
    "cahe.edu.cn",
    "eduip.cn",
    "creditsailing.com",
    "dxsbb.com",
    "qq.com",
    "weixin.qq.com",
    "mp.weixin.qq.com",
    "ymzy.cn",
    "html5.qq.com",
    "bilibili.com",
    "7139.com",
    "eol.cn",
    "xdf.cn",
    "xiaohongshu.com",
    "zhijiao.cn",
    "zhihu.com",
    "weibo.com",
    "sohu.com",
    "baidu.com",
)
DIRECT_QUERY_SUFFIXES = (" 官网", " 招生网", " 学校简介", " 联系方式")
ALIAS_RULES = (
    ("职业技术大学", "职业技术学院"),
    ("职业大学", "职业学院"),
    ("医科大学", "医学院"),
    ("师范大学", "师范学院"),
)
PROVINCE_ALIASES = {
    "北京": ("北京",),
    "天津": ("天津",),
    "河北": ("河北省", "河北"),
    "山西": ("山西省", "山西"),
    "内蒙古": ("内蒙古自治区", "内蒙古"),
    "辽宁": ("辽宁省", "辽宁"),
    "吉林": ("吉林省", "吉林"),
    "黑龙江": ("黑龙江省", "黑龙江"),
    "上海": ("上海",),
    "江苏": ("江苏省", "江苏"),
    "浙江": ("浙江省", "浙江"),
    "安徽": ("安徽省", "安徽"),
    "福建": ("福建省", "福建"),
    "江西": ("江西省", "江西"),
    "山东": ("山东省", "山东"),
    "河南": ("河南省", "河南"),
    "湖北": ("湖北省", "湖北"),
    "湖南": ("湖南省", "湖南"),
    "广东": ("广东省", "广东"),
    "广西": ("广西壮族自治区", "广西"),
    "海南": ("海南省", "海南"),
    "重庆": ("重庆",),
    "四川": ("四川省", "四川"),
    "贵州": ("贵州省", "贵州"),
    "云南": ("云南省", "云南"),
    "西藏": ("西藏自治区", "西藏"),
    "陕西": ("陕西省", "陕西"),
    "甘肃": ("甘肃省", "甘肃"),
    "青海": ("青海省", "青海"),
    "宁夏": ("宁夏回族自治区", "宁夏"),
    "新疆": ("新疆维吾尔自治区", "新疆"),
    "香港": ("香港特别行政区", "香港"),
    "澳门": ("澳门特别行政区", "澳门"),
    "台湾": ("台湾省", "台湾"),
}
MUNICIPALITIES = {"北京", "天津", "上海", "重庆", "香港", "澳门", "台湾"}
ADDRESS_PATTERNS = (
    r"(?:学校地址|通讯地址|联系地址|地址)[:：]\s*([^。；;]{4,100})",
    r"(?:学校位于|学校坐落于|坐落于|位于|地处)\s*([^。；;]{4,100})",
)


@dataclass
class VerifiedLocation:
    province: str
    city: str
    source_url: str
    source_title: str
    source_excerpt: str
    matched_query: str
    matched_school_name: str


def decode_response(response: requests.Response) -> str:
    encodings: list[str] = []
    if response.encoding and response.encoding.lower() not in {"iso-8859-1", "latin-1"}:
        encodings.append(response.encoding)
    apparent = getattr(response, "apparent_encoding", None)
    if apparent:
        encodings.append(apparent)
    encodings.extend(["utf-8", "gb18030", "gbk", "gb2312"])

    for encoding in dict.fromkeys(item for item in encodings if item):
        try:
            return response.content.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
    return response.content.decode("utf-8", errors="ignore")


def clean_html_text(html_text: str) -> str:
    content = re.sub(r"<script.*?</script>", " ", html_text, flags=re.I | re.S)
    content = re.sub(r"<style.*?</style>", " ", content, flags=re.I | re.S)
    content = re.sub(r"<[^>]+>", " ", content)
    content = html.unescape(content)
    return re.sub(r"\s+", " ", content).strip()


def blocked_host(host: str) -> bool:
    host = host.lower()
    return any(host.endswith(item) for item in BLOCKED_HOST_SUFFIXES)


def base_host(host: str) -> str:
    parts = host.lower().split(".")
    if len(parts) >= 3 and parts[-2:] == ["edu", "cn"]:
        return ".".join(parts[-3:])
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host.lower()


def school_aliases(university: str) -> list[str]:
    aliases: list[str] = []
    for old, new in ALIAS_RULES:
        if old in university:
            aliases.append(university.replace(old, new))
    return list(dict.fromkeys(item for item in aliases if item and item != university))


def unresolved_schools(db_path: Path = DB_PATH) -> list[str]:
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            """
            SELECT DISTINCT university
            FROM programs
            WHERE school_province = '待核验' OR city = '待核验' OR school_province = '' OR city = ''
            ORDER BY university
            """
        ).fetchall()
    finally:
        conn.close()
    return [row[0] for row in rows if row[0]]


def _extract_sogou_urls(html_text: str) -> list[str]:
    urls: list[str] = []
    for raw in re.findall(r'data-url="(https?://[^"]+)"', html_text):
        url = html.unescape(raw).replace("&amp;", "&").strip()
        host = urlparse(url).netloc.lower()
        if not host or blocked_host(host):
            continue
        if any(token in url.lower() for token in [".jpg", ".png", ".gif", ".svg", ".mp4"]):
            continue
        urls.append(url)
    return list(dict.fromkeys(urls))


def _extract_bing_urls(html_text: str) -> list[str]:
    urls: list[str] = []
    for raw, _title in re.findall(r'<h2[^>]*>\s*<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>', html_text, re.I | re.S):
        url = html.unescape(raw).replace("&amp;", "&").strip()
        host = urlparse(url).netloc.lower()
        if not host or blocked_host(host):
            continue
        if any(token in url.lower() for token in [".jpg", ".png", ".gif", ".svg", ".mp4"]):
            continue
        urls.append(url)
    return list(dict.fromkeys(urls))


def search_candidate_urls(_search_session: requests.Session, query: str) -> list[str]:
    headers = {"User-Agent": "Mozilla/5.0"}

    # 搜狗对中文高校名命中更好，但连续复用同一个会话更容易触发反爬，所以每次单独建会话。
    sogou_session = requests.Session()
    try:
        response = sogou_session.get(
            "https://www.sogou.com/web?query=" + quote(query),
            headers=headers,
            timeout=SEARCH_TIMEOUT,
        )
        html_text = response.text
        if "antispider" not in response.url and "anti.min.css" not in html_text:
            urls = _extract_sogou_urls(html_text)
            if urls:
                return urls
    except Exception:
        pass

    response = requests.get(
        "https://www.bing.com/search?cc=cn&mkt=zh-CN&setlang=zh-Hans&ensearch=0&q=" + quote(query),
        headers=headers,
        timeout=SEARCH_TIMEOUT,
    )
    return _extract_bing_urls(response.text)


def fetch_page(page_session: requests.Session, url: str) -> tuple[str, str, str]:
    response = page_session.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=PAGE_TIMEOUT,
        allow_redirects=True,
        verify=False,
    )
    html_text = decode_response(response)
    title_match = re.search(r"<title>(.*?)</title>", html_text, flags=re.I | re.S)
    title = ""
    if title_match:
        title = re.sub(r"\s+", " ", re.sub(r"<.*?>", "", html.unescape(title_match.group(1)))).strip()
    return response.url, title, clean_html_text(html_text)


def officialish_page(host: str, text: str, title: str, school: str) -> bool:
    content = f"{title} {text}"
    if school not in content:
        return False
    school_host = base_host(host)
    footer_markers = ("版权所有", "ICP备", "备案号")
    has_footer = any(marker in content for marker in footer_markers)
    has_email = f"@{school_host}" in content
    near_school_footer = any(
        re.search(rf"{re.escape(school)}.{{0,40}}{marker}|{marker}.{{0,40}}{re.escape(school)}", content)
        for marker in footer_markers
    )
    if host.endswith(".edu.cn"):
        return has_email or near_school_footer or (has_footer and school_host in content)
    return has_email or near_school_footer


def extract_location_snippets(text: str) -> list[str]:
    snippets: list[str] = []
    for pattern in ADDRESS_PATTERNS:
        for match in re.finditer(pattern, text):
            snippets.append(match.group(0))
    for match in re.finditer(r"(?:招生办公室|招生办|联系邮箱|邮编)[:：]?\s*[^。；;]{0,120}", text):
        snippets.append(match.group(0))
    for marker in ["联系我们", "学校简介"]:
        index = text.find(marker)
        if index >= 0:
            snippets.append(text[max(0, index - 40) : index + 220])
    return list(dict.fromkeys(snippets))


def build_city_catalog(reference_locations: dict[str, tuple[str, str]]) -> list[str]:
    cities = {city for province, city in reference_locations.values() if city}
    return sorted(cities, key=len, reverse=True)


def parse_province_city(snippets: Iterable[str], known_cities: list[str]) -> tuple[str, str, str] | None:
    def parse_one(text: str) -> tuple[str, str] | None:
        province = ""
        for canonical, aliases in PROVINCE_ALIASES.items():
            if any(alias in text for alias in aliases):
                province = canonical
                break

        city = ""
        if province in MUNICIPALITIES:
            city = province
        if not city:
            for known_city in known_cities:
                if known_city in text:
                    city = known_city
                    break
        if not city:
            city_match = re.search(r"([\u4e00-\u9fa5]{2,10})(?:市|州|地区|盟)", text)
            if city_match:
                city = city_match.group(1)

        if province and city:
            return province, city
        return None

    material = [item for item in snippets if item]
    for snippet in material:
        parsed = parse_one(snippet)
        if parsed:
            province, city = parsed
            return province, city, snippet

    combined = " ".join(material)
    if combined:
        parsed = parse_one(combined)
        if parsed:
            province, city = parsed
            return province, city, combined
    return None


def inspect_candidate(
    page_session: requests.Session,
    school: str,
    query: str,
    candidate_url: str,
    known_cities: list[str],
) -> VerifiedLocation | None:
    final_url, title, text = fetch_page(page_session, candidate_url)
    host = urlparse(final_url).netloc.lower()
    if blocked_host(host):
        return None
    if not officialish_page(host, text, title, school):
        return None
    snippets = extract_location_snippets(text)
    parsed = parse_province_city(snippets, known_cities)
    if not parsed:
        return None
    province, city, excerpt = parsed
    return VerifiedLocation(
        province=province,
        city=city,
        source_url=final_url,
        source_title=title or school,
        source_excerpt=excerpt[:220],
        matched_query=query,
        matched_school_name=school,
    )


def resolve_school_location(
    school: str,
    search_session: requests.Session,
    page_session: requests.Session,
    known_cities: list[str],
) -> VerifiedLocation | None:
    queries = [f"{school}{suffix}" for suffix in DIRECT_QUERY_SUFFIXES]
    for alias in school_aliases(school):
        queries.extend([f"{school} {alias} 官网", f"{alias} 官网", f"{alias} 学校简介"])

    seen_queries: set[str] = set()
    seen_candidates: set[str] = set()
    for query in queries:
        if query in seen_queries:
            continue
        seen_queries.add(query)
        candidate_urls = search_candidate_urls(search_session, query)
        time.sleep(SEARCH_DELAY_SECONDS)
        for candidate_url in candidate_urls[:6]:
            if candidate_url in seen_candidates:
                continue
            seen_candidates.add(candidate_url)
            try:
                verified = inspect_candidate(page_session, school, query, candidate_url, known_cities)
            except Exception:
                continue
            if verified:
                return verified
    return None


def load_existing_overrides(path: Path = OUTPUT_PATH) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    schools = payload.get("schools") if isinstance(payload, dict) else None
    if not isinstance(schools, dict):
        return {}
    cleaned: dict[str, dict[str, str]] = {}
    for school, meta in schools.items():
        if not isinstance(meta, dict):
            continue
        host = urlparse(str(meta.get("source_url") or "")).netloc.lower()
        if host and blocked_host(host):
            continue
        if not meta.get("province") or not meta.get("city"):
            continue
        cleaned[school] = meta
    return cleaned


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="从学校官网批量核验待补录院校的省市信息。")
    parser.add_argument("--limit", type=int, default=0, help="只处理前 N 所待核验学校，0 表示全部。")
    parser.add_argument("--only", action="append", default=[], help="只处理指定学校名，可重复传入。")
    parser.add_argument("--refresh", action="store_true", help="忽略已有补录结果，强制重新核验本次范围内的学校。")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    reference_locations = load_reference_locations(
        pdf_path=LOCATION_REFERENCE_PDF,
        verified_file=OUTPUT_PATH,
    )
    known_cities = build_city_catalog(reference_locations)
    existing = {} if args.refresh else load_existing_overrides()
    unresolved = unresolved_schools()
    if args.only:
        unresolved = [school for school in unresolved if school in set(args.only)]
    if args.limit > 0:
        unresolved = unresolved[: args.limit]

    search_session = requests.Session()
    page_session = requests.Session()
    page_session.trust_env = False

    verified_rows: dict[str, dict[str, str]] = {**existing}
    failures: list[str] = []

    for index, school in enumerate(unresolved, start=1):
        if school in verified_rows:
            continue
        print(f"[{index}/{len(unresolved)}] {school}")
        try:
            result = resolve_school_location(school, search_session, page_session, known_cities)
        except Exception as exc:
            failures.append(f"{school}\t{exc}")
            print(f"  ! 搜索失败：{exc}")
            continue
        if not result:
            failures.append(school)
            print("  - 未找到可直接核验的官网省市")
            continue
        verified_rows[school] = asdict(result)
        print(f"  + {result.province}-{result.city} {result.source_url}")

    payload = {
        "generatedAt": datetime.now().isoformat(timespec="seconds"),
        "schools": verified_rows,
        "unresolved": failures,
    }
    OUTPUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n已写入 {OUTPUT_PATH}，共核验 {len(verified_rows)} 所，未解决 {len(failures)} 所。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
