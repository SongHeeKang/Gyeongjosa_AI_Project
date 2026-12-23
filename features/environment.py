"""behave 실행 훅: Appium 연결 · 시나리오마다 앱 초기화 · 실패 화면 첨부 · 결과 저장"""
import json
import os
import signal
import time

from appium import webdriver
from appium.options.android import UiAutomator2Options

import config.config as config
import utilities.CustomLogger as cl
import utilities.adb as adb
from base.BasePage import BasePage

logger = cl.custom_logger(name=__name__)

# 테스트 중에는 화면 키보드를 숨긴다(입력은 Appium이 직접 넣음). 끝나면 원래 키보드로 되돌린다.
EMPTY_IME = "io.appium.settings/.EmptyIME"

results = []
run_started = None


def _stop_on_term(signum, frame):
    # 실행 스크립트 · Jenkins 중단(TERM)을 Ctrl + C 처럼 처리해 after_all(키보드 되돌리기 · 정리)이 돌게 한다
    raise KeyboardInterrupt


signal.signal(signal.SIGTERM, _stop_on_term)


def _options():
    o = UiAutomator2Options()
    o.platform_name = "Android"
    o.device_name = config.DEVICE_NAME
    o.udid = config.DEVICE_NAME
    o.automation_name = "UiAutomator2"
    o.no_reset = True                      # 앱 초기화는 시나리오마다 직접 한다
    o.new_command_timeout = 600
    o.set_capability("appium:disableIdLocatorAutocompletion", True)  # TestId 그대로 찾기
    o.set_capability("appium:disableWindowAnimation", True)
    o.set_capability("appium:settings[waitForIdleTimeout]", 0)
    return o


def before_all(context):
    global run_started
    run_started = time.time()
    if os.path.exists(config.RESULT_JSON):
        os.remove(config.RESULT_JSON)
    if os.environ.get("REINSTALL_APP") or not adb.is_installed():
        # REINSTALL_APP=1: 새로 빌드한 APK로 다시 설치 (Jenkins 'BUILD_APP' 옵션)
        logger.info("앱을 설치합니다: " + config.APK_PATH)
        adb.install()
    context.driver = webdriver.Remote(config.APPIUM_URL, options=_options())
    context.driver.implicitly_wait(0)
    context.original_ime = adb.shell("settings", "get", "secure", "default_input_method")
    adb.shell("ime", "enable", EMPTY_IME)
    adb.shell("ime", "set", EMPTY_IME)


def before_scenario(context, scenario):
    tags = set(scenario.effective_tags)
    # @coach: 화면별 도움말 자체를 확인하는 시나리오는 도움말을 자동으로 닫지 않는다
    context.auto_coach = "coach" not in tags
    context.data = {}
    adb.clear_app()
    if "no_notification" not in tags:
        adb.grant_notification()
    context.page = BasePage(context.driver, context)
    scenario.started_at = time.time()


def after_step(context, step):
    if step.status == "failed":
        page = BasePage(context.driver, context)
        page.attach_screenshot(f"실패: {step.name}")
        page.save_screenshot_to_file(step.name.replace("/", "_")[:40])


def after_scenario(context, scenario):
    tc_ids = sorted(t for t in scenario.effective_tags if t.startswith("TC-"))
    failed_step = next((s for s in scenario.all_steps if s.status.name in ("failed", "error")), None)
    error = ""
    if failed_step is not None:
        error = str(failed_step.error_message or "").strip().splitlines()
        error = error[-1] if error else ""
    results.append({
        "tc_ids": tc_ids,
        "feature": scenario.feature.name,
        "scenario": scenario.name,
        "status": scenario.status.name,     # passed / failed / skipped
        "seconds": round(time.time() - getattr(scenario, "started_at", time.time()), 1),
        "finished_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "failed_step": f"{failed_step.keyword} {failed_step.name}" if failed_step is not None else "",
        "error": error[:300],
    })
    with open(config.RESULT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    try:
        context.driver.terminate_app(config.APP_PACKAGE)
    except Exception:
        pass


def after_all(context):
    try:
        if getattr(context, "original_ime", ""):
            adb.shell("ime", "set", context.original_ime)
        adb.cleanup_device()
    finally:
        driver = getattr(context, "driver", None)
        if driver:
            driver.quit()
    passed = sum(r["status"] == "passed" for r in results)
    failed = sum(r["status"] == "failed" for r in results)
    minutes, seconds = divmod(int(time.time() - run_started), 60)
    print(f"\n자동화 결과: 성공 {passed} · 실패 {failed} · 전체 {len(results)} (소요 {minutes}분 {seconds}초)")
