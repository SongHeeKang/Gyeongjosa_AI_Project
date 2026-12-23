#!/bin/bash
# behave로 자동화 테스트를 실행하고 Allure 결과를 reports/allure-results 에 저장한다.
# 에뮬레이터 · Appium 서버가 꺼져 있으면 직접 켜고, 끝나거나(Ctrl + C 포함) 멈추면 직접 켠 것만 끈다.
# 사용: ./allure-behave-run.sh                         (전체)
#       ./allure-behave-run.sh features/home.feature   (파일 하나)
#       ./allure-behave-run.sh --tags=-slow            (오래 걸리는 시나리오 빼기)
cd "$(dirname "$0")"
PY=.venv/bin/python
[ -x "$PY" ] || PY=python3
export PYTHONUNBUFFERED=1   # 진행 로그를 바로바로 보이게 (Jenkins 콘솔에서 시나리오가 실시간으로 찍힘)

DEVICE="${DEVICE_NAME:-emulator-5554}"
APPIUM_HOST=127.0.0.1
APPIUM_PORT=4723
APPIUM_PID=""
EMULATOR_PID=""
BEHAVE_PID=""
PID_FILE=logs/run.pid        # Jenkins 중단(Abort) 때 이 PID에 TERM 을 보내 정리시킨다

appium_ready() {
  curl -s --max-time 2 "http://$APPIUM_HOST:$APPIUM_PORT/status" | grep -q '"ready":true'
}

device_ready() {
  [ "$(adb -s "$DEVICE" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = "1" ]
}

cleanup() {
  trap - EXIT INT TERM
  if [ -n "$BEHAVE_PID" ] && kill -0 "$BEHAVE_PID" 2>/dev/null; then
    echo "자동화 중단 중..."
    kill -TERM "$BEHAVE_PID" 2>/dev/null          # environment.py 가 Ctrl + C 처럼 처리(키보드 되돌리기 등)
    for _ in $(seq 1 20); do kill -0 "$BEHAVE_PID" 2>/dev/null || break; sleep 1; done
    kill -9 "$BEHAVE_PID" 2>/dev/null
  fi
  if [ -n "$APPIUM_PID" ] && kill -0 "$APPIUM_PID" 2>/dev/null; then
    echo "Appium 서버 종료"
    kill "$APPIUM_PID" 2>/dev/null
    wait "$APPIUM_PID" 2>/dev/null
  fi
  if [ -n "$EMULATOR_PID" ]; then
    echo "에뮬레이터 종료"
    adb -s "$DEVICE" emu kill >/dev/null 2>&1 || kill "$EMULATOR_PID" 2>/dev/null
    for _ in $(seq 1 30); do kill -0 "$EMULATOR_PID" 2>/dev/null || break; sleep 1; done
  fi
  clean_leftovers
  rm -f "$PID_FILE"
}

# 비정상 종료로 남을 수 있는 임시 파일 정리 (용량이 쌓이지 않게)
clean_leftovers() {
  # 읽기 전용 에뮬레이터의 임시 디스크(실행 중 수백 MB~GB). 정상 종료면 에뮬레이터가 지우지만 강제 종료되면 남는다
  if ! pgrep -f qemu-system >/dev/null; then
    rm -f /private/tmp/android-"$USER"/emulator-*.qcow2 2>/dev/null
  fi
  # Appium 이 세션마다 만드는 빈 임시 폴더 (예: 20261218-12345-abcd.efg)
  find "${TMPDIR:-/tmp}" -maxdepth 1 -type d -name '20[0-9][0-9][01][0-9][0-3][0-9]-*' -empty -delete 2>/dev/null
}
trap cleanup EXIT
trap 'echo; echo "중단됨"; exit 130' INT TERM

mkdir -p logs
echo $$ > "$PID_FILE"
# 지난 실행 결과 · 실패 스크린샷은 먼저 지운다 (중간에 멈춰도 옛 결과가 엑셀 · 리포트에 들어가지 않게)
rm -rf reports/allure-results reports/screenshots test_result.json
mkdir -p reports/allure-results

# 1) 에뮬레이터
if device_ready; then
  echo "기기 연결됨: $DEVICE"
elif [[ "$DEVICE" == emulator-* ]]; then
  echo "에뮬레이터 켜는 중... (로그: logs/emulator.log)"
  ./start_emulator.sh > logs/emulator.log 2>&1 &
  EMULATOR_PID=$!
  for _ in $(seq 1 100); do device_ready && break; sleep 3; done
  device_ready || { echo "에뮬레이터가 5분 안에 켜지지 않았어요. logs/emulator.log 를 확인하세요."; exit 3; }
  echo "에뮬레이터 준비 완료: $DEVICE"
else
  echo "기기 $DEVICE 가 연결되어 있지 않아요 (adb devices 로 확인)"; exit 3
fi

# 2) Appium 서버
if appium_ready; then
  echo "이미 켜져 있는 Appium 서버를 사용해요 (끝나도 끄지 않음)"
else
  echo "Appium $(appium --version 2>/dev/null) 서버 켜는 중... (로그: logs/appium.log)"
  appium --address "$APPIUM_HOST" --port "$APPIUM_PORT" --log-level warn > logs/appium.log 2>&1 &
  APPIUM_PID=$!
  for _ in $(seq 1 60); do appium_ready && break; kill -0 "$APPIUM_PID" 2>/dev/null || break; sleep 1; done
  appium_ready || { echo "Appium 서버를 켜지 못했어요. logs/appium.log 를 확인하세요."; exit 3; }
  echo "Appium 서버 준비 완료: http://$APPIUM_HOST:$APPIUM_PORT"
fi

# 3) 자동화 실행. 뒤에서 돌리고 기다려야 중단 신호(Ctrl + C · Jenkins Abort)를 바로 받아 정리할 수 있다
echo "Behave 자동화 테스트 수행 중..."
"$PY" -m behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results \
                -f plain "${@:-features}" &
BEHAVE_PID=$!
wait "$BEHAVE_PID"
rc=$?
BEHAVE_PID=""
exit "$rc"
