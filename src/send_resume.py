#!/usr/bin/env python3
"""同意对方的简历请求 / 主动发简历。

关键陷阱（实战沉淀）：
1. 简历选择弹窗是 Vue3 + PointerEvent，普通 click 与真实鼠标都无效；
2. 附件区超过 1 份时点「同意」会弹选择框，而选择框的确认按钮在新版平台上有校验；
   → 最稳的做法：先把附件区清理到只剩目标版本，再点「同意」直接发；
3. 绝不硬编码姓名，全部从 config.USER_NAME 读。

用法: python3 send_resume.py "<联系人关键词>"
"""
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from platform import (get_page, open_conversation, pointer_click,
                      CHAT_URL, work_hours_ok, USER_NAME)

LOG = Path(__file__).parent.parent / "logs" / "resumes.csv"


def log_send(contact, version, ok, way=""):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["时间", "对象", "简历版本", "方式", "结果"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"),
                    contact, version, way, "成功" if ok else "失败"])


def agree_request(pg):
    """点会话里的「同意」按钮。"""
    return pointer_click(
        pg,
        "[...document.querySelectorAll('*')].find(e=>"
        "(e.className||'').toString().includes('btn-agree')&&e.getBoundingClientRect().width>0)"
    )


def main(contact):
    if not work_hours_ok():
        return {"ok": False, "err": "非工作时间，拒绝发送"}
    pg = get_page("chat")
    pg.cmd("Page.navigate", {"url": CHAT_URL})
    time.sleep(13)
    r = open_conversation(pg, contact)
    if not r or not r.get("ok"):
        return {"ok": False, "err": "会话打不开"}
    time.sleep(5)

    # 优先走「同意对方简历请求」
    agree = agree_request(pg)
    if agree and agree.get("ok"):
        time.sleep(8)
        t = pg.eval("document.body.innerText || ''") or ""
        if "已发送给Boss" in t:
            m = __import__("re").search(USER_NAME + r"-[^\\s]+\\.pdf", t)
            return {"ok": True, "way": "同意对方的简历请求"}

    # 兜底：主动「发简历」→ 选择附件 → 发送
    f = pg.eval("""(() => { const el=[...document.querySelectorAll('*')]
      .find(e=>(e.innerText||'').trim()==='发简历'&&e.children.length<=1);
      if(!el) return false; el.click(); return true; })()""")
    if not f:
        return {"ok": False, "err": "找不到发简历按钮"}
    time.sleep(5)

    has = pg.eval("""(() => (document.body.innerText||'').includes('请选择要发送的简历'))()""")
    if not has:
        return {"ok": False, "err": "简历选择弹窗未出现"}

    sel = pointer_click(pg, f"[...document.querySelectorAll('li.list-item')]"
                           f".filter(e=>(e.innerText||'').includes('{USER_NAME}-'))[0]")
    time.sleep(3)
    st = pg.eval("""(() => { const li=[...document.querySelectorAll('li.list-item')]
      .filter(e=>(e.innerText||'').includes('.pdf'))[0];
      return {cls: li?li.className:null}; })()""")
    if not st or "selected" not in (st.get("cls") or ""):
        return {"ok": False, "err": "附件未选中"}

    pointer_click(pg, "[...document.querySelectorAll('button')]"
                      ".find(x=>(x.className||'').includes('btn-confirm'))")
    time.sleep(10)
    t = pg.eval("document.body.innerText || ''") or ""
    return {"ok": "已发送给Boss" in t, "way": "发简历→选附件→发送"}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    res = main(sys.argv[1])
    log_send(sys.argv[1], "(见台账)", res.get("ok", False), res.get("way", ""))
    print(json.dumps(res, ensure_ascii=False, indent=1))
