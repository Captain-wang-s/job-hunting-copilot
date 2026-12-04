#!/usr/bin/env python3
"""招聘平台通用操作层。

设计目标：换一家招聘网站时，只改本文件的选择器和 URL，业务脚本不动。
当前实现针对 BOSS 直聘 Web 版，但所有敏感字符串都来自 config，
不在代码里硬编码任何姓名、手机号或路径。
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
try:
    import config as CFG
except ImportError:
    import config_example as CFG

from cdp_mouse import CDP, Page

USER_NAME = CFG.USER_NAME
CDP_PORT = CFG.CDP_PORT

CHAT_URL = "https://www.zhipin.com/web/geek/chat"
RESUME_URL = "https://www.zhipin.com/web/geek/resume"
JOBS_URL = "https://www.zhipin.com/web/geek/job"


def get_page(prefer="chat"):
    """从调试浏览器取一个标签页。"""
    cdp = CDP(CDP_PORT)
    tabs = [t for t in cdp.targets() if t.get("type") == "page"]
    if not tabs:
        raise RuntimeError("调试浏览器没开，先运行 bash start_debug_chrome.sh")
    tab = next((t for t in tabs if prefer in (t.get("url") or "")), tabs[0])
    return Page(tab["webSocketDebuggerUrl"])


def is_logged_in(pg):
    """通过页面是否出现用户名判断登录态。"""
    t = pg.eval("document.body.innerText || ''") or ""
    return USER_NAME in t and "登录" not in t[:200]


def open_conversation(pg, contact_keyword):
    """按会话列表里的关键词打开一个会话。"""
    expr = """
    (() => {
      const items = [...document.querySelectorAll('[class*="friend-content-warp"]')];
      const t = items.find(e => (e.innerText||'').includes(%s));
      if (!t) return {ok:false, err:'未找到会话'};
      const cl = [...t.querySelectorAll('*')].filter(e => e.getBoundingClientRect().width > 50);
      (cl[cl.length-1] || t).click(); t.click();
      return {ok:true};
    })()
    """ % json.dumps(contact_keyword, ensure_ascii=False)
    return pg.eval(expr)


def pointer_click(pg, selector_js):
    """Vue3/部分自研组件只认 PointerEvent，普通 click 无效。"""
    return pg.eval("""(() => {
      const el = %s;
      if (!el) return {ok:false};
      const b = el.getBoundingClientRect();
      const o = {bubbles:true, cancelable:true, view:window,
                 clientX:b.x+b.width/2, clientY:b.y+b.height/2,
                 button:0, pointerId:1, pointerType:'mouse', isPrimary:true};
      el.dispatchEvent(new PointerEvent('pointerdown', o));
      el.dispatchEvent(new PointerEvent('pointerup', o));
      el.dispatchEvent(new MouseEvent('click', o));
      return {ok:true};
    })()""" % selector_js)


def work_hours_ok(now=None):
    """只在工作日工作时间返回 True。"""
    from datetime import datetime
    now = now or datetime.now()
    if now.weekday() not in CFG.WORK_DAYS:
        return False
    hm = now.strftime("%H:%M")
    return CFG.WORK_START <= hm <= CFG.WORK_END
