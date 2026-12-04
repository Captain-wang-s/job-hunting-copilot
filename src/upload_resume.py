#!/usr/bin/env python3
"""上传附件简历（2026-11 新版平台修复方案）。

旧方法（拦截文件选择器 + DOM.setFileInputFiles）已失效。
新方法：
  1. 刷新简历页，清掉残留的全屏 dialog-layer（挡点击的元凶）；
  2. 点「+」→ 用 PointerEvent 点「上传简历」（Vue3 监听 pointerdown）；
  3. 在可见的 .upload-resume__old 上派发【真实字节】的 DataTransfer drop；
     注意：不能用 CDP 合成拖拽（文件没字节，会卡在「正在预览中」）；
  4. 出现「附件确认」后 PointerEvent 点「确定添加」。

用法: python3 upload_resume.py "<pdf绝对路径>"
"""
import base64
import json
import sys
import time
from pathlib import Path

from platform import get_page, pointer_click, RESUME_URL

PDF = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None


def main(pdf):
    pg = get_page("resume")
    pg.cmd("Page.setInterceptFileChooserDialog", {"enabled": False})
    pg.cmd("Page.navigate", {"url": RESUME_URL})
    time.sleep(15)
    pg.eval("""(() => {document.querySelectorAll('.dialog-layer').forEach(d => {
      const b = d.getBoundingClientRect();
      if (b.width > 800 && b.height > 600 && !d.closest('.upload-resume-dialog')) d.remove();
    }); return true;})()""")
    time.sleep(1)
    pg.click(1178, 91)
    time.sleep(2)
    pointer_click(pg, "[...document.querySelectorAll('*')].find(e=>"
                      "e.getBoundingClientRect().width>0&&(e.innerText||'').trim()==='上传简历')")
    time.sleep(4)

    b64 = base64.b64encode(Path(pdf).read_bytes()).decode()
    r = pg.eval("""(async () => {
      const zone = [...document.querySelectorAll('.upload-resume__old')]
        .find(z => z.offsetParent !== null);
      if (!zone) return {err:'无可见拖拽区'};
      const bin = Uint8Array.from(atob('%s'), c => c.charCodeAt(0));
      const file = new File([bin], %s, {type:'application/pdf'});
      const dt = new DataTransfer(); dt.items.add(file);
      const o = {bubbles:true, cancelable:true, view:window, dataTransfer:dt};
      zone.dispatchEvent(new DragEvent('dragenter', o));
      zone.dispatchEvent(new DragEvent('dragover', o));
      zone.dispatchEvent(new DragEvent('drop', o));
      await new Promise(r => setTimeout(r, 2500));
      return {ok:true};
    })()""" % (b64, json.dumps(Path(pdf).name)))
    if isinstance(r, dict) and r.get("err"):
        return {"ok": False, "err": r["err"]}

    for _ in range(10):
        time.sleep(2)
        t = pg.eval("document.body.innerText || ''") or ""
        if "附件确认" in t:
            pointer_click(pg, "[...document.querySelectorAll('*')].find(e=>"
                              "e.getBoundingClientRect().width>0&&(e.innerText||'').trim()==='确定添加')")
            time.sleep(8)
            t2 = pg.eval("document.body.innerText || ''") or ""
            i = t2.find("附件管理")
            seg = t2[i:i+120].replace("\n", " | ")
            return {"ok": Path(pdf).name in seg, "附件区": seg}
    return {"ok": False, "err": "未出现附件确认"}


if __name__ == "__main__":
    if not PDF:
        print(__doc__)
        sys.exit(1)
    print(json.dumps(main(PDF), ensure_ascii=False, indent=1))
