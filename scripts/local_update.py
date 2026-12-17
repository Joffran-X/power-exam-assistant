#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地更新公告（适合国内网络环境）

为什么需要它：
  GitHub Actions 的运行机在海外，访问 www.cpta.com.cn 会被返回 405，
  所以自动抓取跑不通。你自己电脑的网络能正常访问，用这个脚本即可。

用法（三选一）：
  1) 设置环境变量后运行：
       set GITHUB_TOKEN=ghp_xxxx        (Windows cmd)
       export GITHUB_TOKEN=ghp_xxxx     (macOS / Linux)
       python scripts/local_update.py

  2) 直接传参数（不推荐长期使用，命令行会留痕）：
       python scripts/local_update.py --token ghp_xxxx

  3) 什么都不传，脚本会提示你粘贴 token（不会保存）

它会：
  - 抓取中国人事考试网「通知公告」
  - 通过 GitHub API 更新仓库里的 data/notices.json
  - 内容没变化时跳过
"""
import os
import sys
import json
import base64
import argparse
import datetime
import re
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("缺少依赖，请先执行：pip install requests beautifulsoup4")
    sys.exit(1)

URL = "http://www.cpta.com.cn/notice.html"
BASE = "http://www.cpta.com.cn"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

OWNER = os.environ.get("GH_OWNER", "Joffran-X")
REPO = os.environ.get("GH_REPO", "power-exam-assistant")
BRANCH = os.environ.get("GH_BRANCH", "main")
FILE_PATH = "data/notices.json"


def fetch_notices():
    r = requests.get(URL, headers={"User-Agent": UA}, timeout=20)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    soup = BeautifulSoup(r.text, "html.parser")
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
    items.sort(key=lambda x: x["date"] or "", reverse=True)
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=None)
    args = ap.parse_args()

    token = args.token or os.environ.get("GITHUB_TOKEN") or ""
    if not token:
        try:
            token = input("请粘贴 GitHub Token（不会保存）：").strip()
        except EOFError:
            token = ""
    if not token:
        print("没有 token，退出。可先设置环境变量 GITHUB_TOKEN。")
        sys.exit(1)

    items = fetch_notices()
    if not items:
        print("没解析到公告，页面结构可能变了")
        sys.exit(1)

    data = {
        "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source": URL,
        "count": len(items),
        "items": items,
    }
    text = json.dumps(data, ensure_ascii=False, indent=2)
    b64 = base64.b64encode(text.encode("utf-8")).decode()

    H = {"Authorization": f"Bearer {token}",
         "Accept": "application/vnd.github+json"}
    api = f"https://api.github.com/repos/{OWNER}/{REPO}/contents/{FILE_PATH}"

    r = requests.get(api, headers=H, params={"ref": BRANCH}, timeout=30)
    sha = r.json().get("sha") if r.status_code == 200 else None

    # 内容没变就跳过
    if r.status_code == 200:
        old = base64.b64decode(r.json().get("content", "")).decode("utf-8", "ignore")
        try:
            old_j = json.loads(old)
            if old_j.get("items") == items:
                print("公告没有变化，跳过提交。")
                return
        except Exception:
            pass

    payload = {"message": f"chore: update notices {data['updated']}",
               "content": b64, "branch": BRANCH}
    if sha:
        payload["sha"] = sha
    r = requests.put(api, headers=H, json=payload, timeout=30)
    if r.status_code in (200, 201):
        print(f"已更新 {FILE_PATH}：{len(items)} 条公告")
        print("GitHub Pages 会在 1-2 分钟内自动重新部署。")
    else:
        print("提交失败：", r.status_code, r.text[:300])
        sys.exit(1)


if __name__ == "__main__":
    main()
