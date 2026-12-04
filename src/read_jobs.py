#!/usr/bin/env python3
"""岗位只读采集器。

原则（不可改）：
  * 只读：只渲染搜索列表页、提取文本，不点击岗位、不打招呼、不改账号状态；
  * 不绕过登录：复用你自己已登录的浏览器会话；
  * 低频：每次搜索后等 3-6 秒，模拟人工浏览节奏。

用法:
  python3 read_jobs.py --query "数据分析师" --city 101280600 --pages 2 --out output/
"""
import argparse
import json
import random
import re
import time
import urllib.parse
from datetime import date
from pathlib import Path

from platform import get_page, JOBS_URL

CITIES = {
    "101010100": "北京", "101020100": "上海",
    "101280100": "广州", "101280600": "深圳",
    "101210100": "杭州", "101270100": "成都",
}
TODAY = date.today().isoformat()

SAL_PAT = re.compile(r"(\d{1,3})\s*[-–~]\s*(\d{1,3})\s*[kK]")


def build_url(query, city, page):
    return JOBS_URL + "?query=" + urllib.parse.quote(query) + f"&city={city}&page={page}"


def parse_salary_lo(text):
    m = SAL_PAT.search(text or "")
    return int(m.group(1)) if m else None


def safe_name(s, n=40):
    s = re.sub(r'[\\/:*?"<>|\s]+', "_", s).strip("_")
    return (s or "未命名")[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", action="append", required=True)
    ap.add_argument("--city", default="101280600")
    ap.add_argument("--pages", type=int, default=2)
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--out", default="output")
    ap.add_argument("--min-salary", type=int, default=0)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seen = set(out.glob("*.md"))
    pg = get_page("job")

    for kw in args.query:
        for page in range(1, args.pages + 1):
            pg.cmd("Page.navigate", {"url": build_url(kw, args.city, page)})
            time.sleep(11 + random.random() * 3)
            for _ in range(2):
                pg.eval("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)

            jobs = pg.eval("""
            (() => [...document.querySelectorAll('li.job-card-box')].map(c => {
              const a = c.querySelector('a.job-name');
              const sal = c.querySelector('.job-salary');
              return {
                name: a ? a.innerText.trim() : '',
                href: a ? a.href : '',
                salary: sal ? (sal.textContent||'').trim() : '',
                company: (c.querySelector('.boss-name')||{}).innerText || '',
                area: (c.querySelector('.company-location')||{}).innerText || ''
              };
            }))()""") or []

            fresh = 0
            for j in jobs:
                lo = parse_salary_lo(j.get("salary"))
                if args.min_salary and (lo is None or lo < args.min_salary):
                    continue
                fn = out / (safe_name(j["company"]) + "_" + safe_name(j["name"]) + ".md")
                if fn in seen:
                    continue
                body = (f"# {j['name']}\n\n"
                        f"- 公司：{j['company']}\n- 地点：{j['area']}\n"
                        f"- 薪资：{j['salary']}\n- 链接：{j['href']}\n"
                        f"- 来源关键词：{kw}\n\n"
                        f"## 备注\n\n> 列表页摘要，不含完整 JD。\n")
                fn.write_text(body, encoding="utf-8")
                seen.add(fn)
                fresh += 1
            print(f"[{kw}] 第 {page} 页: 取到 {len(jobs)} 个，新增 {fresh}")
            time.sleep(3 + random.random() * 3)


if __name__ == "__main__":
    main()
