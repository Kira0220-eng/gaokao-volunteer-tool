#!/bin/zsh
set -euo pipefail

cd "$(dirname "$0")"

PORT="${GAOKAO_PORT:-5001}"
PID_FILE="server.mac.pid"
PIDS=("${(@f)$(lsof -tiTCP:"${PORT}" -sTCP:LISTEN 2>/dev/null || true)}")

if [ -f "${PID_FILE}" ]; then
  PID="$(cat "${PID_FILE}" 2>/dev/null || true)"
  if [ -n "${PID}" ] && kill -0 "${PID}" >/dev/null 2>&1; then
    COMMAND_LINE="$(ps -p "${PID}" -o command= 2>/dev/null || true)"
    case "${COMMAND_LINE}" in
      *"backend.app"*|*".venv-mac/bin/python"*)
        echo "正在停止进程 ${PID}：${COMMAND_LINE}"
        kill "${PID}"
        rm -f "${PID_FILE}"
        echo "已发送停止信号。"
        exit 0
        ;;
    esac
  fi
  rm -f "${PID_FILE}"
fi

if [ ${#PIDS[@]} -eq 0 ]; then
  echo "没有发现 ${PORT} 端口上的高考工具服务。"
  exit 0
fi

STOPPED=0
for PID in "${PIDS[@]}"; do
  COMMAND_LINE="$(ps -p "${PID}" -o command= 2>/dev/null || true)"
  case "${COMMAND_LINE}" in
    *"backend.app"*|*".venv-mac/bin/python"*)
      echo "正在停止进程 ${PID}：${COMMAND_LINE}"
      kill "${PID}"
      STOPPED=1
      ;;
    *)
      echo "发现 ${PORT} 端口被其他程序占用，未停止：${COMMAND_LINE}"
      ;;
  esac
done

if [ "${STOPPED}" -eq 1 ]; then
  rm -f "${PID_FILE}"
  echo "已发送停止信号。"
else
  echo "没有停止任何进程，避免误关其他程序。"
fi
