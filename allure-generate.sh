#!/bin/bash
# 명령 하나로: 1) 에뮬레이터 · Appium 켜기 → 자동화 실행 → Appium 끄기 → 2) Allure 리포트 생성
#             → 3) 테스트케이스 엑셀에 결과 반영 → 4) 리포트 열기
cd "$(dirname "$0")"
PY=.venv/bin/python
[ -x "$PY" ] || PY=python3

./allure-behave-run.sh "$@"
rc=$?
# 0: 모두 성공, 1: 실패한 시나리오 있음 → 리포트 만들기. 그 밖(준비 실패 · Ctrl + C 중단)은 여기서 멈춘다
if [ "$rc" -ne 0 ] && [ "$rc" -ne 1 ]; then
  echo "자동화가 끝까지 수행되지 않아 리포트를 만들지 않아요 (종료 코드 $rc)"
  exit "$rc"
fi

echo "Allure 리포트 생성 중..."
allure generate reports/allure-results -o allure-report --clean

echo "테스트케이스 엑셀에 결과 반영 중..."
"$PY" tools/update_tc_result.py

echo "생성된 Allure 리포트 보기 (검토 후 Ctrl + C 로 종료)"
allure open allure-report
