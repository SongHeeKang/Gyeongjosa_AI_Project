#!/bin/bash
# Appium 서버 실행 (Appium 2.x + uiautomator2 드라이버 3.10.0)
cd "$(dirname "$0")"
mkdir -p logs
if curl -s --max-time 2 http://127.0.0.1:4723/status | grep -q '"ready":true'; then
  echo "Appium 서버가 이미 켜져 있어요: http://127.0.0.1:4723"
  echo "그대로 ./allure-generate.sh 를 실행하면 됩니다."
  echo "(새로 켜고 싶으면: kill \$(lsof -t -iTCP:4723 -sTCP:LISTEN) 후 다시 실행)"
  exit 0
fi
echo "Appium 서버 실행: http://127.0.0.1:4723  (로그: logs/appium.log, 종료: Ctrl + C)"
appium --address 127.0.0.1 --port 4723 --log-level warn 2>&1 | tee logs/appium.log
