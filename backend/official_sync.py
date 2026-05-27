from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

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

    def as_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "status": self.status,
            "savedFiles": self.saved_files,
            "message": self.message,
        }


def _safe_filename(url: str, fallback: str) -> str:
    name = url.rstrip("/").split("/")[-1] or fallback
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name or fallback


def _extract_links(html: str, base_url: str) -> list[str]:
    links = re.findall(r'href=["\']([^"\']+)["\']', html, flags=re.IGNORECASE)
    targets = []
    for link in links:
        absolute = urljoin(base_url, link)
        lower = absolute.lower()
        if any(lower.endswith(ext) for ext in [".xls", ".xlsx", ".csv", ".pdf"]):
            targets.append(absolute)
    return list(dict.fromkeys(targets))


def download_official_sources(
    output_dir: str | Path = "data/official_sources",
    pages: list[str] | None = None,
) -> list[dict[str, Any]]:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": "Mozilla/5.0 ZhejiangAdmissionHelper/1.0",
            "Accept": "text/html,application/pdf,application/vnd.ms-excel,*/*",
        }
    )
    results: list[dict[str, Any]] = []

    for url in pages or OFFICIAL_PAGES:
        saved: list[str] = []
        try:
            response = session.get(url, timeout=20)
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "").lower()
            if "pdf" in content_type or url.lower().endswith(".pdf"):
                path = target_dir / _safe_filename(url, "official.pdf")
                path.write_bytes(response.content)
                saved.append(str(path))
            else:
                html_path = target_dir / _safe_filename(url, "official.html")
                html_path.write_bytes(response.content)
                saved.append(str(html_path))
                html = response.content.decode(response.encoding or "utf-8", errors="ignore")
                for attachment in _extract_links(html, url):
                    attachment_response = session.get(attachment, timeout=30)
                    attachment_response.raise_for_status()
                    file_path = target_dir / _safe_filename(attachment, "attachment.bin")
                    file_path.write_bytes(attachment_response.content)
                    saved.append(str(file_path))
            results.append(SyncResult(url, "ok", saved, "已下载官方页面或附件，解析入库需继续核验格式。").as_dict())
        except Exception as exc:
            results.append(SyncResult(url, "error", saved, str(exc)).as_dict())

    return results
