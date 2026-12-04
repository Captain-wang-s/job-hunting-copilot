#!/usr/bin/env python3
"""监控会话列表 + 未读消息，输出简报。

用法: python3 monitor.py
输出: 未读数、新会话、对方发言摘要。
不发送任何消息；只读。
"""
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from platform import get_page, CHAT_URL, USER_NAME

LOG = Path(__file__).parent.parent / "logs" / "monitor.txt"


def snapshot(pg):
    pg.cmd("Page.navigate", {"url": CHAT_URL})
    time.sleep(12)
    data = pg.eval(r"""
    (() => {
      const t = document.body.innerText || '';
      if (!t.includes(%s)) return {logged:false};
      const m = t.match(/消息\s*(\d+)/);
      const unread = m ? parseInt(m[1]) : 0;
      const items = [...document.querySelectorAll('[class*="friend-content-warp"]')]
        .map(e => (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,90))
        .filter(Boolean);
      const seen = new Set(); const convs = [];
      items.forEach(tx => { const k=tx.slice(0,20); if(seen.has(k)) return; seen.add(k); convs.push(tx); });
      return {logged:true, unread, convs:convs.slice(0,20)};
    })()
    """ % json.dumps(USER_NAME, ensure_ascii=False))
    return data


def brief(data):
    if not data or not data.get("logged"):
        return "未登录或登录已过期"
    out = [f"未读消息: {data['unread']}", f"新会话 {len(data.get('convs',[]))} 个:"]
    for c in data.get("convs", [])[:20]:
        out.append("  · " + c)
    return "\n".join(out)


if __name__ == "__main__":
    try:
        d = snapshot(get_page("chat"))
    except Exception as e:
        d = {"logged": False, "err": str(e)}
    text = f"【监控 {datetime.now():%Y-%m-%d %H:%M}】\n{brief(d)}\n"
    print(text)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text + "\n")
