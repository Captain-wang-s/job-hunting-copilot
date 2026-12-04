#!/usr/bin/env bash
# 启动独立用户目录的调试版 Chrome，供本工具连接。
# 首次使用在弹出的窗口里扫码登录，登录态会保存在独立 profile，不影响日常浏览器。
set -euo pipefail

PORT="${JOB_HUNTER_CDP_PORT:-9222}"
PROFILE="${JOB_HUNTER_CDP_PROFILE:-/tmp/job-hunter-cdp-profile}"
LOG="/tmp/job-hunter-chrome.log"

if command -v curl >/dev/null 2>&1 && curl -s --max-time 2 "http://127.0.0.1:${PORT}/json/version" >/dev/null 2>&1; then
  echo "✅ 调试 Chrome 已在运行（端口 ${PORT}）"
  exit 0
fi

if [[ "$(uname)" == "Darwin" ]]; then
  CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
elif command -v google-chrome >/dev/null 2>&1; then
  CHROME="$(command -v google-chrome)"
elif command -v chromium >/dev/null 2>&1; then
  CHROME="$(command -v chromium)"
else
  echo "❌ 找不到 Chrome/Chromium" >&2; exit 1
fi

[[ -x "$CHROME" ]] || { echo "❌ 不可执行: $CHROME" >&2; exit 1; }
mkdir -p "$PROFILE"

echo "启动调试 Chrome（端口 ${PORT}）…"
nohup "$CHROME" \
  --remote-debugging-port="${PORT}" \
  --user-data-dir="${PROFILE}" \
  --no-first-run --no-default-browser-check \
  --no-sandbox --disable-gpu-sandbox --disable-gpu \
  --disable-crashpad --disable-dev-shm-usage \
  "https://www.zhipin.com/web/user/?ka=header-login" \
  >"$LOG" 2>&1 &

for _ in $(seq 1 30); do
  if curl -s --max-time 2 "http://127.0.0.1:${PORT}/json/version" >/dev/null 2>&1; then
    echo "✅ 调试 Chrome 就绪。首次请在窗口内扫码登录。"
    exit 0
  fi
  sleep 1
done
echo "⚠️  端口未起来，看日志: $LOG" >&2; exit 1
