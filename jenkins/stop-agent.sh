#!/bin/bash
# 에이전트 연결을 끊는다. Jenkins 자체를 끄려면: cd jenkins && docker compose stop
cd "$(dirname "$0")"
source .env
PID_FILE="$AGENT_DIR/agent.pid"
if [ -f "$PID_FILE" ] && kill "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "에이전트 종료"
else
  echo "실행 중인 에이전트가 없어요"
fi
rm -f "$PID_FILE"
