#!/bin/zsh
set -euo pipefail

cd "$(dirname "$0")"

VENV_DIR="${GAOKAO_VENV_DIR:-.venv-mac}"
PYTHON_BIN="${GAOKAO_PYTHON:-python3}"
HOST="${GAOKAO_HOST:-127.0.0.1}"
PORT="${GAOKAO_PORT:-5001}"
LOCAL_URL="http://127.0.0.1:${PORT}"
HEALTH_URL="${LOCAL_URL}/api/health"
PID_FILE="server.mac.pid"
OUT_LOG="server.mac.out.log"
ERR_LOG="server.mac.err.log"

echo "浙江高考志愿辅助工具 - Mac 启动器"
echo "本机访问地址: ${LOCAL_URL}"
echo

if command -v curl >/dev/null 2>&1 && curl -fsS "${HEALTH_URL}" >/dev/null 2>&1; then
  echo "服务已经在运行，正在打开浏览器。"
  open "${LOCAL_URL}" >/dev/null 2>&1 || true
  exit 0
fi

if [ -f "${PID_FILE}" ]; then
  EXISTING_PID="$(cat "${PID_FILE}" 2>/dev/null || true)"
  if [ -n "${EXISTING_PID}" ] && kill -0 "${EXISTING_PID}" >/dev/null 2>&1; then
    echo "服务已经在后台运行，PID ${EXISTING_PID}。"
    open "${LOCAL_URL}" >/dev/null 2>&1 || true
    exit 0
  fi
  rm -f "${PID_FILE}"
fi

if lsof -tiTCP:"${PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "端口 ${PORT} 已被其他程序占用。"
  echo "如果你要换端口，可以这样运行：GAOKAO_PORT=5002 ./start_server_mac.command"
  exit 1
fi

if [ ! -x "${VENV_DIR}/bin/python" ]; then
  echo "正在创建 Mac 专用 Python 环境：${VENV_DIR}"
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi

echo "正在检查/安装依赖..."
"${VENV_DIR}/bin/python" -m pip install -r requirements.txt

echo "正在初始化本地数据..."
"${VENV_DIR}/bin/python" -m backend.seed_data

echo "正在后台启动服务..."
"${VENV_DIR}/bin/python" - <<PY
from pathlib import Path
import os
import subprocess

env = os.environ.copy()
env["GAOKAO_HOST"] = "${HOST}"
env["GAOKAO_PORT"] = "${PORT}"
out = open("${OUT_LOG}", "ab", buffering=0)
err = open("${ERR_LOG}", "ab", buffering=0)
process = subprocess.Popen(
    ["${VENV_DIR}/bin/python", "-m", "backend.app"],
    cwd=os.getcwd(),
    env=env,
    stdin=subprocess.DEVNULL,
    stdout=out,
    stderr=err,
    start_new_session=True,
)
Path("${PID_FILE}").write_text(str(process.pid), encoding="utf-8")
PY
SERVER_PID="$(cat "${PID_FILE}")"

cleanup() {
  if kill -0 "${SERVER_PID}" >/dev/null 2>&1; then
    kill "${SERVER_PID}" >/dev/null 2>&1 || true
  fi
}
trap cleanup INT TERM

for _ in {1..40}; do
  if curl -fsS "${HEALTH_URL}" >/dev/null 2>&1; then
    echo "服务已启动：${LOCAL_URL}"
    open "${LOCAL_URL}" >/dev/null 2>&1 || true
    exit 0
  fi
  if ! kill -0 "${SERVER_PID}" >/dev/null 2>&1; then
    echo "服务启动失败，请查看 ${ERR_LOG}"
    exit 1
  fi
  sleep 0.5
done

echo "服务启动超时，请查看上面的错误信息。"
cleanup
exit 1
