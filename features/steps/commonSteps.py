"""여러 화면에서 함께 쓰는 단계(step).

[이름] 은 pages/PageElements.py 의 NAMES 에 있는 요소, 없으면 화면에 보이는 글자다.
예) When [연필 버튼]을 누른다 / Then [보낸 마음]에 "50,000원"이 보인다 / Then "저장했어요" 문구가 보인다
"""
import time

from behave import step, use_step_matcher

import config.config as config
import pages.PageElements as pe
import utilities.CustomLogger as cl
import utilities.adb as adb
from base.BasePage import BasePage
from pages.StartPage import StartPage

use_step_matcher("re")


def page(context):
    return BasePage(context.driver, context)


def text_locators(text):
    return [f"descContains:{text}", f"text:{text}"]


def wait_text(context, text, timeout=None, scroll=True):
    p = page(context)
    p.dismiss_coach()
    end = time.time() + (config.WAIT_TIME if timeout is None else timeout)
    while time.time() < end:
        for loc in text_locators(text):
            if p.finds(loc):
                return True
        time.sleep(0.3)
    if scroll:
        for _ in range(config.MAX_SCROLL):
            p.swipe("up")
            for loc in text_locators(text):
                if p.finds(loc):
                    return True
    return False


# ---------- 앱 시작 ----------
@step(r"앱 데이터를 지우고 앱을 처음 실행한다")
def step_launch_fresh(context):
    StartPage(context.driver, context).launch_fresh()


@step(r"홈 화면을 연다")
def step_open_home(context):
    StartPage(context.driver, context).open_home()


@step(r"프로 사용자로 홈 화면을 연다")
def step_open_home_pro(context):
    StartPage(context.driver, context).open_home(pro=True)


@step(r"화면별 도움말을 보지 않은 상태로 홈 화면을 연다")
def step_open_home_with_coach(context):
    StartPage(context.driver, context).open_home(coach_seen=False)


@step(r"앱을 완전히 닫았다가 다시 켠다")
def step_restart(context):
    StartPage(context.driver, context).restart_app()


@step(r"알림 권한을 끈다")
def step_revoke_notification(context):
    adb.revoke_notification()
    cl.allure_logs("알림 권한 끄기")


# ---------- 누르기 · 입력 ----------
@step(r"\[(?P<name>[^\]]+)\](?:을|를) 누른다")
def step_click(context, name):
    page(context).click(pe.resolve(name))


@step(r"\[(?P<name>[^\]]+)\](?:을|를) 스크롤 없이 누른다")
def step_click_no_scroll(context, name):
    page(context).click(pe.resolve(name), scroll=False)


@step(r'"(?P<text>[^"]+)" 글자가 있는 곳을 누른다')
def step_click_text(context, text):
    page(context).click(f"descContains:{text}")


@step(r'\[(?P<name>[^\]]+)\]에 "(?P<value>[^"]*)"(?:을|를) 입력한다')
def step_input(context, name, value):
    page(context).input_text(pe.resolve(name), value)


@step(r"뒤로 가기를 누른다")
def step_back(context):
    page(context).back()


@step(r"화면을 아래로 넘긴다")
def step_swipe_up(context):
    page(context).swipe("up")


@step(r"화면을 위로 넘긴다")
def step_swipe_down(context):
    page(context).swipe("down")


@step(r"(?P<sec>\d+(?:\.\d+)?)초 기다린다")
def step_sleep(context, sec):
    time.sleep(float(sec))


# ---------- 확인 ----------
@step(r"\[(?P<name>[^\]]+)\](?:이|가) 보인다")
def step_see(context, name):
    page(context).should_see(pe.resolve(name), scroll=True)


@step(r"\[(?P<name>[^\]]+)\](?:이|가) 보이지 않는다")
def step_not_see(context, name):
    page(context).should_not_see(pe.resolve(name))


@step(r'\[(?P<name>[^\]]+)\]에 "(?P<text>[^"]+)"(?:이|가)? (?:보인다|있다)')
def step_contains(context, name, text):
    page(context).should_contain(pe.resolve(name), text)


@step(r'\[(?P<name>[^\]]+)\]에 "(?P<text>[^"]+)"(?:이|가)? 없다')
def step_not_contains(context, name, text):
    actual = page(context).label(pe.resolve(name))
    if text in actual:
        page(context).fail(f"[{name}]에 '{text}'가 없어야 하는데 있어요: '{actual}'")


@step(r'"(?P<text>[^"]+)" 문구가 보인다')
def step_see_text(context, text):
    if not wait_text(context, text):
        page(context).fail(f"'{text}' 문구를 찾지 못했어요")


@step(r'"(?P<text>[^"]+)" 문구가 바로 보인다')
def step_see_text_now(context, text):
    """잠깐 떴다 사라지는 안내(스낵바)는 넘기지 않고 바로 확인한다"""
    if not wait_text(context, text, timeout=6, scroll=False):
        page(context).fail(f"'{text}' 안내를 찾지 못했어요")


@step(r'"(?P<text>[^"]+)" 문구가 보이지 않는다')
def step_not_see_text(context, text):
    p = page(context)
    time.sleep(1)
    for loc in text_locators(text):
        if p.finds(loc):
            p.fail(f"'{text}' 문구가 보이면 안 되는데 보여요")


@step(r"\[(?P<name>[^\]]+)\](?:이|가) 선택되어 있다")
def step_selected(context, name):
    if not page(context).is_selected(pe.resolve(name)):
        page(context).fail(f"[{name}]이 선택되어 있지 않아요")


@step(r"\[(?P<name>[^\]]+)\](?:이|가) 선택되어 있지 않다")
def step_not_selected(context, name):
    if page(context).is_selected(pe.resolve(name)):
        page(context).fail(f"[{name}]이 선택되어 있어요")


@step(r"\[(?P<name>[^\]]+)\](?:이|가) 비활성화되어 있다")
def step_disabled(context, name):
    if page(context).is_enabled_button(pe.resolve(name)):
        page(context).fail(f"[{name}]이 눌리면 안 되는데 눌려요(활성)")


@step(r"\[(?P<name>[^\]]+)\](?:이|가) 활성화되어 있다")
def step_enabled(context, name):
    if not page(context).is_enabled_button(pe.resolve(name)):
        page(context).fail(f"[{name}]이 눌려야 하는데 비활성이에요")


@step(r"결제 화면이 열린다")
def step_paywall(context):
    p = page(context)
    p.should_see(pe.paywall_title)
    p.should_see(pe.paywall_buy)
    cl.allure_logs("결제 화면 표시 확인")


@step(r"안드로이드 공유창이 열린다")
def step_share_sheet(context):
    end = time.time() + config.WAIT_TIME
    while time.time() < end:
        pkg = adb.current_package()
        if pkg and pkg != config.APP_PACKAGE and ("intentresolver" in pkg or pkg == "android"):
            cl.allure_logs(f"공유창 열림: {pkg}")
            page(context).attach_screenshot("공유창")
            return
        time.sleep(0.5)
    page(context).fail("안드로이드 공유창이 열리지 않았어요")


@step(r'다른 앱 "(?P<package>[^"]+)"(?:이|가) 열린다')
def step_other_app(context, package):
    end = time.time() + config.WAIT_TIME
    while time.time() < end:
        pkg = adb.current_package()
        if pkg.startswith(package):
            page(context).attach_screenshot(package)
            return
        time.sleep(0.5)
    page(context).fail(f"{package} 앱이 열리지 않았어요 (지금: {adb.current_package()})")


@step(r"경조사 장부 앱으로 돌아온다")
def step_back_to_app(context):
    for _ in range(3):
        if adb.current_package() == config.APP_PACKAGE:
            return
        context.driver.back()
        time.sleep(1)
    other = adb.current_package()
    if other and other != config.APP_PACKAGE and "intentresolver" not in other:
        adb.force_stop(other)          # 메일 · 브라우저처럼 뒤로 가기로 안 닫히는 앱은 닫는다
    context.driver.activate_app(config.APP_PACKAGE)
    time.sleep(1)
    if adb.current_package() != config.APP_PACKAGE:
        page(context).fail("경조사 장부 앱으로 돌아오지 못했어요")


@step(r"앱이 종료된다")
def step_app_closed(context):
    time.sleep(1.5)
    state = context.driver.query_app_state(config.APP_PACKAGE)
    # 4 = 앞에서 실행 중. 그 밖(뒤로 감 · 종료)이면 종료로 본다
    if state == 4 and adb.current_package() == config.APP_PACKAGE:
        page(context).fail("앱이 아직 화면에 떠 있어요")


use_step_matcher("parse")
