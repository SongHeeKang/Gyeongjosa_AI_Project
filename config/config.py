"""자동화 실행 설정. 환경 변수로 바꿀 수 있다 (예: DEVICE_NAME=R3CN... ./allure-generate.sh)"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Appium 서버
APPIUM_URL = os.environ.get("APPIUM_URL", "http://127.0.0.1:4723")

# 테스트할 안드로이드 기기 (adb devices 에 보이는 이름)
DEVICE_NAME = os.environ.get("DEVICE_NAME", "emulator-5554")

# 테스트 대상 앱: 경조사 장부 (debug 빌드 - 설정에 '테스트 전용' 메뉴가 있는 빌드)
APP_PACKAGE = "com.appmihk.gyeongjosa"
APP_ACTIVITY = ".MainActivity"
APP_PROJECT_DIR = os.environ.get(
    "APP_PROJECT_DIR", os.path.join(os.path.dirname(BASE_DIR), "gyeongjosa-book"))
APK_PATH = os.environ.get(
    "APK_PATH", os.path.join(APP_PROJECT_DIR, "build/app/outputs/flutter-apk/app-debug.apk"))

# 기다리는 시간(초)
WAIT_TIME = int(os.environ.get("WAIT_TIME", "15"))   # 요소가 나타날 때까지 최대
SHORT_WAIT = 3                                        # '없는지' 확인할 때
MAX_SCROLL = 8                                        # 요소를 찾으려고 화면을 넘기는 최대 횟수

# 결과 · 리포트
REPORT_DIR = os.path.join(BASE_DIR, "reports")
SCREENSHOT_DIR = os.path.join(REPORT_DIR, "screenshots")
RESULT_JSON = os.path.join(BASE_DIR, "test_result.json")
TESTCASE_XLSX = os.path.join(BASE_DIR, "testcases", "경조사장부_테스트케이스.xlsx")
