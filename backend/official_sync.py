from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urljoin, urlparse

import requests


OFFICIAL_PAGES = [
    "https://www.zjzs.net/art/2025/7/21/art_155_11451.html",
    "https://www.zjzs.net/art/2025/7/30/art_155_11489.html",
    "https://www.zjzs.net/art/2025/6/25/art_45_11370.html",
    "https://www.zjzs.net/attach/0/a9189771c9514010accbac9b2699af95.pdf",
]


@dataclass
class SyncResult:
    url: str
    status: str
    saved_files: list[str]
    message: str
    title: str = ""
    year: int = 2025
    parsed_count: int = 0
    failed_count: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "title": self.title or self.url,
            "year": self.year,
            "status": self.status,
            "savedFiles": self.saved_files,
            "message": self.message,
            "parsedCount": self.parsed_count,
            "failedCount": self.failed_count,
        }


def _safe_filename(url: str, fallback: str) -> str:
    parsed = urlparse(url)
    query = parse_qs(parsed.query)
    name = ""
    for key in ["filename", "showname"]:
        if query.get(key):
            name = unquote(query[key][0])
            break
    if not name:
        name = parsed.path.rstrip("/").split("/")[-1] or fallback
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name or fallback


def _extract_links(html: str, base_url: str) -> list[str]:
    links = re.findall(r'href=["\']([^"\']+)["\']', html, flags=re.IGNORECASE)
    targets = []
    for link in links:
        absolute = urljoin(base_url, link)
        lower = absolute.lower()
        if any(ext in lower for ext in [".xls", ".xlsx", ".csv", ".pdf"]):
            targets.append(absolute)
    return list(dict.fromkeys(targets))


def _extract_title(html: str, fallback: str) -> str:
    article_title = re.search(r'<meta\s+name=["\']ArticleTitle["\']\s+content=["\']([^"\']+)["\']', html, re.I)
    if article_title:
        return article_title.group(1)
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        return re.sub(r"\s+", " ", title.group(1)).strip()
    return fallback


def _decode_html_response(response: requests.Response) -> str:
    head = response.content[:4096].decode("ascii", errors="ignore")
    charset = re.search(r"charset=['\"]?([A-Za-z0-9._-]+)", head, re.I)
    candidates: list[str] = []
    if charset:
        candidates.append(charset.group(1))
    if response.encoding and response.encoding.lower() not in {"iso-8859-1", "latin-1"}:
        candidates.append(response.encoding)
    candidates.extend(["utf-8", "gb18030", response.apparent_encoding or ""])

    for encoding in dict.fromkeys(item for item in candidates if item):
        try:
            return response.content.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
    return response.content.decode("utf-8", errors="replace")


def download_official_sources(
    output_dir: str | Path = "data/official_sources",
    pages: list[str] | None = None,
) -> list[dict[str, Any]]:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": "Mozilla/5.0 ZhejiangAdmissionHelper/2.0",
            "Accept": "text/html,application/pdf,application/vnd.ms-excel,*/*",
        }
    )
    results: list[dict[str, Any]] = []

    for url in pages or OFFICIAL_PAGES:
        saved: list[str] = []
        title = url
        try:
            response = session.get(url, timeout=20)
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "").lower()
            if "pdf" in content_type or url.lower().endswith(".pdf"):
                path = target_dir / _safe_filename(url, "official.pdf")
                path.write_bytes(response.content)
                saved.append(str(path))
                title = path.name
            else:
                html_path = target_dir / _safe_filename(url, "official.html")
                html_path.write_bytes(response.content)
                saved.append(str(html_path))
                html = _decode_html_response(response)
                title = _extract_title(html, url)
                for attachment in _extract_links(html, url):
                    attachment_response = session.get(attachment, timeout=30)
                    attachment_response.raise_for_status()
                    file_path = target_dir / _safe_filename(attachment, "attachment.bin")
                    file_path.write_bytes(attachment_response.content)
                    saved.append(str(file_path))
            results.append(
                SyncResult(
                    url,
                    "ok",
                    saved,
                    "已下载官方页面或附件；解析入库需要继续核验字段格式。",
                    title=title,
                ).as_dict()
            )
        except Exception as exc:
            results.append(SyncResult(url, "error", saved, str(exc), title=title, failed_count=1).as_dict())

    return results
