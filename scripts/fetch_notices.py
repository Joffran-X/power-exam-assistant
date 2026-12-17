#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抓取中国人事考试网「通知公告」列表，生成 data/notices.json
用法：python scripts/fetch_notices.py
依赖：requests, beautifulsoup4
"""
import json
import re
import sys
import datetime
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("缺少依赖，请先执行：pip install requests beautifulsoup4", file=sys.stderr)
    sys.exit(1)

URL = "http://www.cpta.com.cn/notice.html"
BASE = "http://www.cpta.com.cn"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
OUT = Path(__file__).resolve().parent.parent / "data" / "notices.json"


def fetch(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=20)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    return r.text


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    items, seen = [], set()
    for li in soup.select("ul.list_14 li"):
        a = li.find("a")
        if not a:
            continue
        href = a.get("href") or ""
        title = (a.get("title") or a.get_text(strip=True)).strip()
        m = re.search(r"(\d{4}-\d{2}-\d{2})", li.get_text())
        date = m.group(1) if m else ""
        url = href if href.startswith("http") else BASE + href
        if url in seen:
            continue
        seen.add(url)
        items.append({"title": title, "url": url, "date": date})
    return items


def main():
    try:
        html = fetch(URL)
    except Exception as e:
        print("抓取失败：", e, file=sys.stderr)
        sys.exit(1)
    items = parse(html)
    items.sort(key=lambda x: x["date"] or "", reverse=True)
    if not items:
        print("未解析到条目，页面结构可能已变化，请检查 ul.list_14", file=sys.stderr)
        sys.exit(1)
    data = {
        "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source": URL,
        "count": len(items),
        "items": items,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已写入 {OUT}：{len(items)} 条")


if __name__ == "__main__":
    main()
