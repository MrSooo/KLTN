#!/usr/bin/env python3
"""Canonical crawler for luatvietnam.vn Lao dong-Tien luong QA pairs."""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data" / "raw" / "labor" / "luatvietnam_labor_qa_raw.jsonl"
BASE_URL = "https://luatvietnam.vn"
LISTING_URL = f"{BASE_URL}/luat-su-tu-van/lao-dong-tien-luong-7.html"

DELAY_MIN: float = 1.0
DELAY_MAX: float = 1.5
MAX_RETRIES: int = 3
BACKOFF_BASE: float = 2.0

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}

RE_DIEU = re.compile(r"\u0110i\u1ec7u\s+(\d+)", re.IGNORECASE)
RE_BLLD = re.compile(
    r"B\u1ed9\s+lu\u1eadt\s+Lao\s+\u0111\u1ed9ng\s*(?:2019)?|45/2019/QH14|BLL\u0110\s*(?:2019)?",
    re.IGNORECASE,
)
KB_ARTICLE_NUMBERS: frozenset[int] = frozenset({35, 36, 37, 39, 46, 169})


def fetch_with_retry(url: str, session: requests.Session, timeout: int = 30) -> str:
    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=timeout)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except (requests.RequestException, OSError) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                wait = BACKOFF_BASE ** attempt + random.uniform(0, 1)
                print(f"  [retry] {url} attempt {attempt}/{MAX_RETRIES} failed: {exc}; waiting {wait:.1f}s", file=sys.stderr)
                time.sleep(wait)
    raise RuntimeError(f"Failed after {MAX_RETRIES} attempts: {url} — {last_exc}")


def polite_delay() -> None:
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


def extract_detail_urls_from_listing(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    urls: list[str] = []
    for a in soup.find_all("a", href=True):
        href: str = a["href"]
        if "/luat-su-tu-van/" in href and href.endswith("-faqs.html"):
            canonical = href if href.startswith("http") else BASE_URL + href
            if canonical not in seen:
                seen.add(canonical)
                urls.append(canonical)
    return urls


def build_listing_urls(start_url: str, max_pages: int) -> list[str]:
    urls = [start_url]
    for p in range(2, max_pages + 1):
        urls.append(f"{start_url}?page={p}")
    return urls

def extract_json_ld(soup: BeautifulSoup) -> dict[str, Any]:
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            if isinstance(data, dict) and data.get("@type") == "NewsArticle":
                return data
        except (json.JSONDecodeError, TypeError):
            continue
    return {}


def extract_question_text(soup: BeautifulSoup) -> str | None:
    div = soup.find("div", class_="entry-hoidap-ls")
    if not div:
        return None
    text = div.get_text(separator="\n", strip=True)
    text = re.sub(r"^C\u00e2u\s+h\u1ecfi\s*:\s*", "", text, flags=re.IGNORECASE).strip()
    return text or None


def extract_lawyer_answer(soup: BeautifulSoup) -> str | None:
    body = soup.find("div", class_="the-article-body")
    if body:
        text = body.get_text(separator="\n", strip=True)
        text = re.sub(r"^Tr\u1ea3\s+l\u1edbi\s*:\s*", "", text, flags=re.IGNORECASE).strip()
        return text or None
    div = soup.find("div", class_="entry-hoi-dap")
    if div:
        text = div.get_text(separator="\n", strip=True)
        text = re.sub(r"^Tr\u1ea3\s+l\u1edbi\s*:\s*", "", text, flags=re.IGNORECASE).strip()
        return text or None
    return None


def extract_cited_statutes(soup: BeautifulSoup, text: str) -> list[str]:
    citations: set[str] = set()
    for m in RE_DIEU.finditer(text):
        citations.add(f"\u0110i\u1ec7u {m.group(1)}")
    for m in RE_BLLD.finditer(text):
        citations.add(m.group(0).strip())
    for h3 in soup.find_all("h3", class_="title-document"):
        doc_text = h3.get_text(strip=True)
        if "45/2019" in doc_text or "Lao \u0111\u1ed9ng" in doc_text:
            citations.add(doc_text)
    return sorted(citations)


def extract_published_date(soup: BeautifulSoup, json_ld: dict) -> str | None:
    dp = json_ld.get("datePublished", "")
    if dp:
        return dp[:10]
    meta = soup.find("meta", attrs={"property": "article:published_time"})
    if meta and meta.get("content"):
        return meta["content"][:10]
    for span in soup.find_all("span", class_="time-date"):
        txt = span.get_text(strip=True)
        if re.match(r"\d{1,2}/\d{1,2}/\d{4}", txt):
            parts = txt.split("/")
            if len(parts) == 3:
                return f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
    return None


def parse_detail_page(html: str, url: str) -> dict[str, Any]:
    soup = BeautifulSoup(html, "lxml")
    json_ld = extract_json_ld(soup)
    title = json_ld.get("headline") or ""
    if not title:
        h1 = soup.find("h1", class_="the-article-title")
        title = h1.get_text(strip=True) if h1 else ""
    slug_match = re.search(r"/luat-su-tu-van/(.+?)-(\d+)-faqs\.html", url)
    source_slug = slug_match.group(0).split("/luat-su-tu-van/")[1] if slug_match else url.split("/")[-1]
    question_raw = extract_question_text(soup)
    lawyer_answer_raw = extract_lawyer_answer(soup)
    combined_text = " ".join(filter(None, [question_raw, lawyer_answer_raw]))
    cited_statutes = extract_cited_statutes(soup, combined_text)
    published_date = extract_published_date(soup, json_ld)
    return {
        "source_url": url,
        "source_slug": source_slug,
        "title": title,
        "published_date": published_date,
        "question_raw": question_raw,
        "lawyer_answer_raw": lawyer_answer_raw,
        "cited_statutes": cited_statutes,
    }

def load_existing_urls(output_path: Path) -> set[str]:
    if not output_path.exists():
        return set()
    urls: set[str] = set()
    with open(output_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rec = json.loads(line)
                    urls.add(rec.get("source_url", ""))
                except json.JSONDecodeError:
                    continue
    return urls


def crawl(output_path: Path, max_pages: int = 9, target_count: int | None = None, force: bool = False) -> int:
    if output_path.exists() and force:
        output_path.unlink()
        print(f"Removed existing output: {output_path}", file=sys.stderr)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    already_crawled = load_existing_urls(output_path) if not force else set()
    new_count = 0
    total_detail = 0
    listing_urls = build_listing_urls(LISTING_URL, max_pages)
    all_detail_urls: list[str] = []
    seen_detail: set[str] = set()
    print(f"[Phase 1] Crawling {len(listing_urls)} listing pages...")
    for i, listing_url in enumerate(listing_urls, 1):
        print(f"  Listing page {i}/{len(listing_urls)}: {listing_url}")
        try:
            html = fetch_with_retry(listing_url, session)
        except RuntimeError as e:
            print(f"  [SKIP] {e}", file=sys.stderr)
            continue
        urls = extract_detail_urls_from_listing(html)
        for u in urls:
            if u not in seen_detail:
                seen_detail.add(u)
                all_detail_urls.append(u)
        print(f"    Found {len(urls)} detail URLs (total unique: {len(all_detail_urls)})")
        polite_delay()
    print(f"\n[Phase 2] Crawling {len(all_detail_urls)} detail pages...")
    for i, detail_url in enumerate(all_detail_urls, 1):
        if detail_url in already_crawled:
            print(f"  [{i}/{len(all_detail_urls)}] SKIP (already crawled): {detail_url}")
            total_detail += 1
            continue
        if target_count is not None and new_count >= target_count:
            print(f"  Target count {target_count} reached; stopping.")
            break
        print(f"  [{i}/{len(all_detail_urls)}] Fetching: {detail_url}")
        try:
            html = fetch_with_retry(detail_url, session)
        except RuntimeError as e:
            print(f"  [SKIP] {e}", file=sys.stderr)
            continue
        record = parse_detail_page(html, detail_url)
        total_detail += 1
        new_count += 1
        with open(output_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"    ✓ title={record['title'][:60]}... | statutes={record['cited_statutes'][:3]}")
        polite_delay()
    print(f"\n[DONE] {new_count} new records written, {total_detail} total processed.")
    print(f"Output: {output_path}")
    return new_count


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Crawl luatvietnam.vn QA pairs.", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help=f"Output JSONL path (default: {DEFAULT_OUTPUT})")
    ap.add_argument("--max-pages", type=int, default=9, help="Maximum number of listing pages to crawl (default: 9)")
    ap.add_argument("--target-count", type=int, default=None, help="Stop after crawling this many NEW detail pages")
    ap.add_argument("--force", action="store_true", help="Overwrite existing output file")
    args = ap.parse_args(argv)
    n = crawl(args.output, args.max_pages, args.target_count, args.force)
    return 0 if n >= 0 else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
