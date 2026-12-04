#!/usr/bin/env python3
"""对一个岗位发起沟通（只打招呼，不长篇大论）。

用法: python3 apply_job.py "<岗位链接>" [--msg "自定义话术"]
默认话术来自 config.GREETING。
"""
import argparse
import json
import sys
import time
from pathlib import Path

from platform import get_page, pointer_click, work_hours_ok
try:
    import config as CFG
except ImportError:
    import config_example as CFG


def main(url, msg):
    if not work_hours_ok():
        return {"ok": False, "err": "非工作时间，拒绝操作"}
    pg = get_page("job")
    pg.cmd("Page.navigate", {"url": url})
    time.sleep(12)
    clicked = pg.eval("""(() => {
      const btn = [...document.querySelectorAll('button,a')]
        .find(e => /立即沟通|马上沟通|聊一聊/.test((e.innerText||'').trim()));
      if (!btn) return false; btn.click(); return true;
    })()""")
    if not clicked:
        return {"ok": False, "err": "找不到沟通按钮"}
    time.sleep(4)
    ed = pg.eval("""(() => {const e=document.querySelector('.chat-input');
      if(!e) return null; const b=e.getBoundingClientRect();
      return {x:Math.round(b.x+b.width/2),y:Math.round(b.y+b.height/2)};})()""")
    if not ed:
        return {"ok": False, "err": "找不到输入框"}
    pg.click(ed["x"], ed["y"])
    time.sleep(1)
    pg.cmd("Input.insertText", {"text": msg})
    time.sleep(1)
    sent = pg.eval("""(() => {const b=[...document.querySelectorAll('button')]
      .find(x=>(x.className||'').includes('btn-send'));
      if(!b) return false; b.click(); return true;})()""")
    time.sleep(4)
    continued = pg.eval("""(() => (document.body.innerText||'').includes('继续沟通'))()""")
    return {"ok": bool(sent and continued), "msg": msg}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--msg", default=CFG.GREETING)
    a = ap.parse_args()
    print(json.dumps(main(a.url, a.msg), ensure_ascii=False, indent=1))
