#!/usr/bin/env python3
"""매일 아침 대한민국 뉴스 5개 + 장애인 뉴스 5개를 수집하여 저장."""

import urllib.request
import xml.etree.ElementTree as ET
import os
import sys
from datetime import datetime
from html import unescape
import re


FEEDS = {
    "대한민국 뉴스": [
        "https://feeds.bbci.co.uk/korean/rss.xml",       # BBC 코리아
        "https://www.yonhapnews.co.kr/rss/newsflash.xml", # 연합뉴스
        "https://news.kbs.co.kr/rss/rss.do?dept_code=01", # KBS 뉴스
        "https://rss.donga.com/total.xml",                # 동아일보
        "http://rss.joins.com/joins_news_list.xml",        # 중앙일보
        "https://www.khan.co.kr/rss/rssdata/kh_news.xml", # 경향신문
        "https://www.hani.co.kr/rss/",                    # 한겨레
    ],
    "장애인 뉴스": [
        "http://www.ablenews.co.kr/rss/allnews.xml",      # 에이블뉴스
        "https://www.beminor.com/rss/allArticle.xml",     # 비마이너
        "http://www.welfarenews.net/rss/allArticle.xml",  # 웰페어뉴스
        "https://www.newsfs.com/rss/S1N35.xml",           # 뉴스FS 복지
    ],
}

SAVE_DIR = os.path.expanduser(
    "~/Library/Mobile Documents/com~apple~CloudDocs/cloude folder"
)
FALLBACK_DIR = os.path.expanduser("~/Documents/daily-news")


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", unescape(text or "")).strip()


def fetch_feed(url: str, count: int = 5) -> list[dict]:
    headers = {"User-Agent": "Mozilla/5.0 (daily-news-bot/1.0)"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read()
    except Exception as e:
        print(f"  ⚠️  피드 오류 ({url}): {e}", file=sys.stderr)
        return []

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        print(f"  ⚠️  XML 파싱 오류 ({url}): {e}", file=sys.stderr)
        return []

    ns = {"atom": "http://www.w3.org/2005/Atom"}
    items = root.findall(".//item") or root.findall(".//atom:entry", ns)
    results = []
    for item in items[:count]:
        title_el = item.find("title") or item.find("atom:title", ns)
        link_el = item.find("link") or item.find("atom:link", ns)
        desc_el = item.find("description") or item.find("atom:summary", ns)
        pub_el = item.find("pubDate") or item.find("atom:published", ns)

        title = strip_tags(title_el.text if title_el is not None else "")
        link = (
            (link_el.get("href") or link_el.text)
            if link_el is not None
            else ""
        )
        desc = strip_tags(desc_el.text if desc_el is not None else "")
        pub = strip_tags(pub_el.text if pub_el is not None else "")

        if title:
            results.append(
                {"title": title, "link": link, "desc": desc[:120], "pub": pub}
            )
        if len(results) >= count:
            break
    return results


def collect(category: str, urls: list[str], need: int = 5) -> list[dict]:
    items: list[dict] = []
    for url in urls:
        if len(items) >= need:
            break
        fetched = fetch_feed(url, need - len(items))
        items.extend(fetched)
    return items[:need]


def build_markdown(date_str: str, news: dict[str, list[dict]]) -> str:
    lines = [
        f"# 📰 오늘의 뉴스 — {date_str}",
        "",
    ]
    for category, items in news.items():
        emoji = "🇰🇷" if "대한민국" in category else "♿"
        lines.append(f"## {emoji} {category} (상위 {len(items)}개)")
        lines.append("")
        if not items:
            lines.append("- 뉴스를 불러오지 못했습니다.")
        for i, it in enumerate(items, 1):
            lines.append(f"### {i}. {it['title']}")
            if it["pub"]:
                lines.append(f"> {it['pub']}")
            if it["desc"]:
                lines.append(f"\n{it['desc']}...")
            if it["link"]:
                lines.append(f"\n🔗 {it['link']}")
            lines.append("")
        lines.append("---")
        lines.append("")
    lines.append(f"*생성: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    return "\n".join(lines)


def main():
    today = datetime.now().strftime("%Y%m%d")
    date_str = datetime.now().strftime("%Y년 %m월 %d일")

    print(f"📰 오늘의 뉴스 수집 중 ({date_str})...")

    news: dict[str, list[dict]] = {}
    for category, urls in FEEDS.items():
        print(f"  [{category}] 수집 중...")
        items = collect(category, urls)
        news[category] = items
        print(f"  [{category}] {len(items)}개 수집 완료")

    md = build_markdown(date_str, news)

    # 저장 디렉토리 결정 (iCloud 우선, 없으면 ~/Documents/daily-news)
    save_dir = SAVE_DIR if os.path.isdir(os.path.dirname(SAVE_DIR)) else FALLBACK_DIR
    os.makedirs(save_dir, exist_ok=True)

    filename = f"news-{today}.md"
    filepath = os.path.join(save_dir, filename)

    # 같은 날 중복 방지 (번호 suffix)
    if os.path.exists(filepath):
        n = 2
        while os.path.exists(os.path.join(save_dir, f"news-{today}-{n}.md")):
            n += 1
        filepath = os.path.join(save_dir, f"news-{today}-{n}.md")
        filename = os.path.basename(filepath)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"\n✅ 저장 완료: {filepath}")
    print()
    print(md)


if __name__ == "__main__":
    main()
