#!/usr/bin/env python3
"""Polite HTTP fetcher with rate limiting, retries, disk caching, domain allowlist.

Design choices:
- Block luatvietnam.vn (and all subdomains) at the URL-parse level, not just string match.
- Disk cache under data/eval_expanded/raw_cache/ (gitignored) keyed by URL hash.
- Rate limit: 1.5s between requests to same domain to avoid hammering.
- Retries: 3 attempts with exponential backoff for 5xx / timeout.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "data" / "eval_expanded" / "raw_cache"

# Domain allowlist — only these are permitted; everything else rejected.
ALLOWED_DOMAINS = frozenset({
    "thuvienphapluat.vn",
    "luatminhkhue.vn",
    "luatduonggia.vn",
    "baohiemxahoi.gov.vn",
    "molisa.gov.vn",
    "dichvucong.gov.vn",
})

# Hard block — even if somehow in allowlist, never fetch.
BLOCKED_DOMAINS = frozenset({"luatvietnam.vn"})

RATE_LIMIT_SECONDS = 1.5
MAX_RETRIES = 3
BACKOFF_BASE = 2.0


def _extract_domain(url: str) -> str:
    """Extract bare domain (no www prefix) from URL."""
    host = urlparse(url).hostname or ""
    return host.removeprefix("www.").lower()


def is_allowed_url(url: str) -> bool:
    """Check URL is from an allowed domain and not blocked."""
    domain = _extract_domain(url)
    if any(domain.endswith(bd) or domain == bd for bd in BLOCKED_DOMAINS):
        return False
    return any(domain == d or domain.endswith("." + d) for d in ALLOWED_DOMAINS)


def _cache_path(url: str) -> Path:
    """Deterministic cache path from URL hash."""
    h = hashlib.sha256(url.encode()).hexdigest()[:16]
    domain = _extract_domain(url)
    return CACHE_DIR / domain / f"{h}.json"


def fetch_url(url: str, *, use_cache: bool = True) -> dict[str, Any] | None:
    """Fetch URL with caching and rate limiting.

    Returns dict with 'url', 'html', 'status', 'cached' keys, or None on failure.
    In offline/test mode, returns cached result only.
    """
    if not is_allowed_url(url):
        return None

    cache_file = _cache_path(url)
    if use_cache and cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    # Live fetch with retries (skipped if requests not available or offline)
    try:
        import requests
    except ImportError:
        return None

    domain = _extract_domain(url)
    for attempt in range(MAX_RETRIES):
        try:
            time.sleep(RATE_LIMIT_SECONDS)
            resp = requests.get(url, timeout=15, headers={
                "User-Agent": "EvalExpansionBot/1.0 (academic research)"
            })
            if resp.status_code < 500:
                result = {
                    "url": url,
                    "html": resp.text,
                    "status": resp.status_code,
                    "cached": False,
                    "domain": domain,
                }
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(
                    json.dumps(result, ensure_ascii=False),
                    encoding="utf-8",
                )
                return result
        except Exception:
            pass
        if attempt < MAX_RETRIES - 1:
            time.sleep(BACKOFF_BASE ** attempt)
    return None


def fetch_batch(urls: list[str]) -> list[dict[str, Any]]:
    """Fetch multiple URLs, filtering blocked domains."""
    results = []
    for url in urls:
        if not is_allowed_url(url):
            continue
        r = fetch_url(url)
        if r:
            results.append(r)
    return results
