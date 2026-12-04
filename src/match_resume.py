#!/usr/bin/env python3
"""按 JD 关键词选简历版本 + 双向过滤岗位。

用法: python3 match_resume.py "<岗位标题>" [--jd "完整JD摘要"]
输出 JSON: {"ok":true, "version":"...", "file":"..."} 或 {"ok":false,"reason":"..."}
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import config as CFG
except ImportError:
    import config_example as CFG


def job_allowed(title, jd=""):
    text = title + " " + jd
    for pat in CFG.JOB_EXCLUDE:
        if re.search(pat, text):
            return False, "命中排除规则: " + pat
    for pat in CFG.JOB_TARGET:
        if re.search(pat, text):
            return True, ""
    return False, "未命中目标岗位关键词"


def choose_version(title, jd=""):
    text = title + " " + jd
    for pat, version in CFG.RESUME_RULES:
        if re.search(pat, text):
            return version
    return CFG.DEFAULT_VERSION


def find_file(version):
    candidates = list(CFG.RESUME_DIR.glob(CFG.resume_pattern(version)))
    return candidates[0] if candidates else None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("title")
    ap.add_argument("--jd", default="")
    a = ap.parse_args()
    ok, reason = job_allowed(a.title, a.jd)
    if not ok:
        print(json.dumps({"ok": False, "reason": reason}, ensure_ascii=False))
        sys.exit(0)
    v = choose_version(a.title, a.jd)
    f = find_file(v)
    print(json.dumps({"ok": True, "version": v, "file": str(f) if f else None},
                     ensure_ascii=False, indent=1))
