"""모든 화면(Page)이 함께 쓰는 Appium 동작 모음.

요소를 가리키는 방법(locator)은 '종류:값' 문자열로 적는다.
  id:btn_record              앱의 TestId(안드로이드 resource-id)
  desc:저장                   화면에 보이는 글자와 정확히 같은 요소(content-desc)
  descContains:무료 50명      글자를 포함하는 요소
  descStarts:보낸 마음        글자로 시작하는 요소
  text:김철수                 입력칸에 들어 있는 글자를 포함하는 요소
  xpath://...                XPath
"""
import os
import time

import allure
from allure_commons.types import AttachmentType
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, WebDriverException

import config.config as config
import utilities.CustomLogger as cl

logger = cl.custom_logger(name=__name__)


def _ui(selector):
    return AppiumBy.ANDROID_UIAUTOMATOR, f"new UiSelector().{selector}"


def _quote(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def to_by(locator):
    """'종류:값' 문자열을 Appium 검색 방법으로 바꾼다"""
    kind, _, value = locator.partition(":")
    if kind == "id":
        return AppiumBy.ID, value
    if kind == "desc":
        return AppiumBy.ACCESSIBILITY_ID, value
    if kind == "descContains":
        return _ui(f'descriptionContains("{_quote(value)}")')
    if kind == "descStarts":
        return _ui(f'descriptionStartsWith("{_quote(value)}")')
    if kind == "text":
        return _ui(f'textContains("{_quote(value)}")')
    if kind == "xpath":
        return AppiumBy.XPATH, value
    raise ValueError(f"알 수 없는 locator: {locator}")


class BasePage:

    def __init__(self, driver, context):
        self.driver = driver
        self.context = context

    # ---------- 찾기 ----------
    def finds(self, locator):
        try:
            return self.driver.find_elements(*to_by(locator))
        except WebDriverException:
            return []

    def wait_for(self, locator, timeout=None):
        """요소가 나타날 때까지 기다렸다가 돌려준다. 없으면 실패(스크린샷 첨부)"""
        timeout = config.WAIT_TIME if timeout is None else timeout
        end = time.time() + timeout
        while True:
            found = self.finds(locator)
            if found:
                return found[0]
            if time.time() > end:
                self.fail(f"'{locator}' 요소를 {timeout}초 동안 찾지 못했어요")
            time.sleep(0.3)

    def is_present(self, locator, timeout=None):
        timeout = config.SHORT_WAIT if timeout is None else timeout
        end = time.time() + timeout
        while True:
            if self.finds(locator):
                return True
            if time.time() > end:
                return False
            time.sleep(0.3)

    def wait_gone(self, locator, timeout=None):
        timeout = config.WAIT_TIME if timeout is None else timeout
        end = time.time() + timeout
        while self.finds(locator):
            if time.time() > end:
                self.fail(f"'{locator}' 요소가 {timeout}초가 지나도 사라지지 않았어요")
            time.sleep(0.3)

    # ---------- 화면 넘기기 ----------
    def _screen(self):
        if not hasattr(self.context, "screen_size"):
            self.context.screen_size = self.driver.get_window_size()
        return self.context.screen_size

    def swipe(self, direction="up", percent=0.6):
        """화면을 넘긴다. up = 아래 내용을 보기(손가락을 위로)"""
        s = self._screen()
        self.driver.execute_script("mobile: swipeGesture", {
            "left": int(s["width"] * 0.1), "top": int(s["height"] * 0.22),
            "width": int(s["width"] * 0.8), "height": int(s["height"] * 0.55),
            "direction": direction, "percent": percent, "speed": 2500,
        })
        time.sleep(0.6)

    @staticmethod
    def _rect(el):
        try:
            return el.rect
        except (StaleElementReferenceException, WebDriverException):
            return None

    def _in_view(self, r):
        s = self._screen()
        cy = r["y"] + r["height"] / 2
        return s["height"] * 0.06 < cy < s["height"] * 0.88

    def scroll_to(self, locator, direction="up", max_swipes=None):
        """요소가 화면 가운데쯤 보일 때까지 넘긴다.
        화면 아래에 고정된 버튼(탭 · 하단 버튼)은 넘겨도 자리가 같으므로 그대로 돌려준다"""
        max_swipes = config.MAX_SCROLL if max_swipes is None else max_swipes
        previous = None
        for i in range(max_swipes + 1):
            found = self.finds(locator)
            if found:
                r = self._rect(found[0])
                if r and self._in_view(r):
                    return self._settled(locator, found[0], r) if i > 0 else found[0]
                if r and previous and abs(r["y"] - previous["y"]) < 5:
                    return found[0]
                previous = r
            elif i == 0:
                # 막 열린 화면이면 잠깐 기다려 본다
                if self.is_present(locator, timeout=1.5):
                    continue
            self.swipe(direction, percent=0.45 if found else 0.6)
        found = self.finds(locator)
        if found:
            return found[0]
        self.fail(f"'{locator}' 요소를 화면을 넘겨도 찾지 못했어요")

    def _settled(self, locator, el, rect):
        """넘긴 뒤 화면이 아직 미끄러지는 중이면 멈출 때까지 기다린 뒤 요소를 돌려준다"""
        for _ in range(5):
            time.sleep(0.35)
            found = self.finds(locator)
            if not found:
                return el
            r = self._rect(found[0])
            if r and abs(r["y"] - rect["y"]) < 3:
                return found[0]
            el, rect = found[0], r or rect
        return el

    # ---------- 동작 ----------
    def dismiss_coach(self):
        """화면별 도움말이 떠 있으면 '알겠어요'로 닫는다 (@coach 시나리오에서는 하지 않음)"""
        if getattr(self.context, "auto_coach", True):
            for _ in range(3):
                ok = self.finds("id:coach_ok")
                if not ok:
                    return
                ok[0].click()
                time.sleep(0.7)

    def click(self, locator, scroll=True):
        self.dismiss_coach()
        el = self.scroll_to(locator) if scroll else self.wait_for(locator)
        el.click()
        time.sleep(0.6)
        logger.info(f"누름: {locator}")

    def input_text(self, locator, value, scroll=True):
        self.dismiss_coach()
        el = self.scroll_to(locator) if scroll else self.wait_for(locator)
        el.click()
        el.clear()
        el.send_keys(value)
        time.sleep(0.4)
        logger.info(f"입력: {locator} = {value}")

    def go_tab(self, tab_locator, ready_locator=None):
        """상세 화면 위에 있으면 뒤로 가기로 하단 탭이 보일 때까지 나온 뒤 탭을 누른다"""
        for _ in range(4):
            if self.finds(tab_locator):
                break
            self.driver.back()
            time.sleep(0.8)
        self.click(tab_locator, scroll=False)
        if ready_locator:
            # 도움말을 직접 확인하는 시나리오(@coach)에서는 도움말이 화면을 덮으므로 그것도 '열림'으로 본다
            end = time.time() + config.WAIT_TIME
            while time.time() < end:
                if self.finds(ready_locator):
                    return
                if not getattr(self.context, "auto_coach", True) and self.finds("id:coach_ok"):
                    return
                self.dismiss_coach()
                time.sleep(0.3)
            self.wait_for(ready_locator)

    def back(self):
        self.driver.back()
        time.sleep(0.8)

    def label(self, locator, scroll=True):
        """요소에 보이는 글자(content-desc)와 입력칸 글자(text)를 합쳐 돌려준다"""
        el = self.scroll_to(locator) if scroll else self.wait_for(locator)
        return self._label_of(el)

    @staticmethod
    def _label_of(el):
        parts = [el.get_attribute("content-desc") or "", el.get_attribute("text") or ""]
        parts = [p for p in parts if p != "null"]
        # TestId로 감싼 요소는 글자가 안쪽 요소에 있다
        for child in el.find_elements(AppiumBy.XPATH, ".//*[@content-desc!='' or @text!='']"):
            parts += [v for v in (child.get_attribute("content-desc"), child.get_attribute("text"))
                      if v and v != "null"]
        return " ".join(p for p in parts if p).strip()

    def attr(self, locator, name):
        return self.wait_for(locator).get_attribute(name)

    def is_selected(self, locator):
        return self.attr(locator, "selected") == "true"

    def is_enabled_button(self, locator):
        """TestId로 감싼 버튼: 안쪽 버튼이 눌리는지"""
        el = self.scroll_to(locator)
        inner = el.find_elements(AppiumBy.XPATH, ".//*[@enabled='false']")
        return el.get_attribute("enabled") == "true" and not inner

    def wait_label(self, locator, text, timeout=None):
        """요소 글자에 text가 들어올 때까지 기다린다 (화면 정보가 늦게 바뀌는 경우)"""
        end = time.time() + (timeout or config.WAIT_TIME)
        tries = 0
        while time.time() < end:
            found = self.finds(locator)
            if found and text in self._label_of(found[0]):
                return found[0]
            tries += 1
            if tries % 3 == 0:
                # Flutter 화면 정보가 스크롤 전까지 옛 자리로 남는 경우가 있어 살짝 넘겨 새로 읽게 한다
                self.swipe("up", percent=0.08)
            time.sleep(0.4)
        self.fail(f"'{locator}'에 '{text}' 글자가 나타나지 않았어요")

    def wait_until_selected(self, locator, timeout=None):
        """누른 뒤 선택 상태가 될 때까지 기다리고, 안 되면 한 번 더 누른다"""
        end = time.time() + (timeout or config.SHORT_WAIT)
        while time.time() < end:
            if self.is_selected(locator):
                return
            time.sleep(0.3)
        self.click(locator)
        if not self.is_selected(locator):
            self.fail(f"'{locator}'를 눌러도 선택되지 않았어요")

    # ---------- 확인 ----------
    def should_see(self, locator, timeout=None, scroll=False):
        if scroll:
            return self.scroll_to(locator)
        return self.wait_for(locator, timeout)

    def should_not_see(self, locator, timeout=None):
        if self.is_present(locator, timeout=timeout if timeout is not None else 1.5):
            self.fail(f"'{locator}' 요소가 보이면 안 되는데 보여요")

    def should_contain(self, locator, expected, scroll=True):
        actual = self.label(locator, scroll=scroll)
        end = time.time() + config.SHORT_WAIT       # 숫자가 바뀌는 데 잠깐 걸릴 수 있어 몇 초 다시 읽는다
        while expected not in actual and time.time() < end:
            time.sleep(0.4)
            actual = self.label(locator, scroll=False)
        if expected not in actual:
            self.fail(f"'{locator}'에 '{expected}'가 있어야 하는데 실제는 '{actual}'")
        return actual

    # ---------- 기록 ----------
    def attach_screenshot(self, name="화면"):
        try:
            allure.attach(self.driver.get_screenshot_as_png(), name=name,
                          attachment_type=AttachmentType.PNG)
        except WebDriverException:
            pass

    def save_screenshot_to_file(self, name):
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
        path = os.path.join(config.SCREENSHOT_DIR, f"{name}_{time.strftime('%Y%m%d_%H%M%S')}.png")
        try:
            self.driver.save_screenshot(path)
        except WebDriverException:
            return None
        return path

    def fail(self, message):
        logger.error(message)
        self.attach_screenshot("실패 화면")
        raise AssertionError(message)
