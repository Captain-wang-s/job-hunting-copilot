#!/usr/bin/env python3
"""发一条消息（极简话术），并自动记账。

用法: python3 send_message.py "<联系人关键词>" "<消息内容>"
"""
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from platform import get_page, open_conversation, CHAT_URL, work_hours_ok

LOG = Path(__file__).parent.parent / "logs" / "messages.csv"


def log_send(contact, msg, ok, err=""):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["时间", "对象", "内容", "结果"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"),
                    contact, msg, "成功" if ok else "失败:" + err])


def main(contact, msg, enforce_hours=True):
    if enforce_hours and not work_hours_ok():
        return {"ok": False, "err": "非工作时间，拒绝发送"}
    pg = get_page("chat")
    pg.cmd("Page.navigate", {"url": CHAT_URL})
    time.sleep(12)

    r = open_conversation(pg, contact)
    if not r or not r.get("ok"):
        return {"ok": False, "err": "会话打不开"}
    time.sleep(5)

    ed = pg.eval("""(() => { const e=document.querySelector('.chat-input');
      if(!e) return null; const b=e.getBoundingClientRect();
      return {x:Math.round(b.x+b.width/2), y:Math.round(b.y+b.height/2)}; })()""")
    if not ed:
        return {"ok": False, "err": "找不到输入框"}
    pg.click(ed["x"], ed["y"])
    time.sleep(1.5)

    # 编辑器里 Ctrl+A 经常失效，直接清空 DOM 更可靠
    pg.eval("""(() => { const e=document.querySelector('.chat-input');
      if(!e) return false; e.innerHTML='';
      e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'deleteContentBackward',data:''}));
      return true; })()""")
    time.sleep(1)
    pg.cmd("Input.insertText", {"text": msg})
    time.sleep(1)

    # 发送按钮必须用 JS click，真实鼠标点击无效
    ok = pg.eval("""(() => { const b=[...document.querySelectorAll('button')]
      .find(x=>(x.className||'').includes('btn-send'));
      if(!b) return false; b.click(); return true; })()""")
    time.sleep(4)
    left = pg.eval("""(() => { const e=document.querySelector('.chat-input');
      return e?e.innerText.trim():''; })()""")
    return {"ok": bool(ok) and not left, "sent": msg, "残留": left}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    res = main(sys.argv[1], sys.argv[2])
    log_send(sys.argv[1], sys.argv[2], res.get("ok", False), res.get("err", ""))
    print(json.dumps(res, ensure_ascii=False, indent=1))
