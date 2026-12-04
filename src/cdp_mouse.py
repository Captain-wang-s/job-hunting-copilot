#!/usr/bin/env python3
"""最小 CDP 封装：用真实输入事件操作已登录的浏览器。

不依赖 Selenium/Playwright，直接走 WebSocket + DevTools Protocol。
只用标准库，零 pip 依赖。

为什么不用 Selenium：招聘平台的反自动化检测能识别常见 webdriver 指纹；
复用你自己手动登录的 Chrome 会话，风险更低。

本模块只提供原子操作（点击/输入/按键/求值/滚动），不含任何平台特定逻辑。
"""
import base64
import json
import random
import socket
import struct
from urllib.parse import urlparse


def _frame(payload_bytes):
    """构造 WebSocket 客户端帧（带掩码）。"""
    mask = random.randbytes(4)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload_bytes))
    n = len(payload_bytes)
    head = b"\x81"
    if n < 126:
        head += bytes([0x80 | n])
    elif n < 65536:
        head += bytes([0x80 | 126]) + struct.pack(">H", n)
    else:
        head += bytes([0x80 | 127]) + struct.pack(">Q", n)
    return head + mask + masked


def _recv(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return None
        buf += chunk
    return buf


class Page:
    """一个浏览器标签页的 CDP 连接。"""

    def __init__(self, ws_url, timeout=25):
        u = urlparse(ws_url)
        self.sock = socket.create_connection(
            (u.hostname, u.port or 80), timeout=timeout
        )
        key = base64.b64encode(random.randbytes(16)).decode()
        self.sock.sendall((
            f"GET {u.path} HTTP/1.1\r\n"
            f"Host: {u.hostname}:{u.port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._id = 0

    def cmd(self, method, params=None):
        """发一个 CDP 命令，返回 result（忽略事件消息）。"""
        self._id += 1
        mid = self._id
        self.sock.sendall(_frame(json.dumps({
            "id": mid, "method": method, "params": params or {}
        }).encode()))
        deadline_ticks = 0
        while deadline_ticks < 1000:
            deadline_ticks += 1
            hdr = _recv(self.sock, 2)
            if not hdr:
                return None
            ln = hdr[1] & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", _recv(self.sock, 2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", _recv(self.sock, 8))[0]
            body = _recv(self.sock, ln)
            if body is None:
                return None
            try:
                msg = json.loads(body.decode("utf-8", "replace"))
            except Exception:
                continue
            if msg.get("id") == mid:
                return msg.get("result")
        return None

    def click(self, x, y):
        """真实鼠标点击（mouseMoved/Pressed/Released）。"""
        for t in ("mouseMoved", "mousePressed", "mouseReleased"):
            p = {"type": t, "x": x, "y": y,
                 "button": "left" if t != "mouseMoved" else "none",
                 "clickCount": 1}
            self.cmd("Input.dispatchMouseEvent", p)

    def type(self, text):
        """逐字输入。"""
        for ch in text:
            self.cmd("Input.dispatchKeyEvent", {"type": "char", "text": ch})

    def key(self, key_name, code=None, vk=None):
        """按键（按下+抬起）。"""
        p = {"type": "keyDown", "key": key_name}
        if code:
            p["code"] = code
        if vk:
            p["windowsVirtualKeyCode"] = vk
        self.cmd("Input.dispatchKeyEvent", p)
        p["type"] = "keyUp"
        self.cmd("Input.dispatchKeyEvent", p)

    def eval(self, expr):
        """在页面执行 JS 表达式，返回值。"""
        r = self.cmd("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True,
        })
        if not r:
            return None
        return r.get("result", {}).get("value")

    def scroll(self, x, y, dy):
        self.cmd("Input.dispatchMouseEvent", {
            "type": "mouseWheel", "x": x, "y": y,
            "deltaX": 0, "deltaY": dy,
        })

    def screenshot(self, path):
        """截图保存到 path。"""
        import base64 as _b64
        r = self.cmd("Page.captureScreenshot", {"format": "png"})
        if r and "data" in r:
            with open(path, "wb") as f:
                f.write(_b64.b64decode(r["data"]))
            return True
        return False

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


class CDP:
    """调试端口客户端，用于列出标签页。"""

    def __init__(self, port=9222):
        import urllib.request
        self.base = f"http://127.0.0.1:{port}"
        self.port = port

    def version(self):
        import urllib.request
        with urllib.request.urlopen(self.base + "/json/version", timeout=8) as r:
            return json.load(r)

    def targets(self):
        import urllib.request
        with urllib.request.urlopen(self.base + "/json/list", timeout=8) as r:
            return json.load(r)

    def new_tab(self, url):
        import urllib.request
        req = urllib.request.Request(
            f"{self.base}/json/new?{urllib.parse.quote(url, safe=':/?=&')}",
            method="PUT",
        )
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.load(r)
