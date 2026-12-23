import time

import config.config as config
import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage
from pages.RecordPage import RecordPage


class EventPage(BasePage):
    """행사 만들기(내 행사 · 다른 사람 행사) · 행사 탭 · 행사 상세"""

    def open_tab(self):
        self.go_tab(pe.tab_events)

    def open_create_form(self):
        RecordPage(self.driver, self.context).open_menu()
        self.click(pe.menu_received, scroll=False)
        # 행사가 이미 있으면 '어느 행사에 적을까요?'가 먼저 나온다 → [새 행사 만들기]
        end = time.time() + config.WAIT_TIME
        while time.time() < end:
            if self.finds(pe.whose_mine):
                return
            if self.finds("id:btn_pick_new_event"):
                self.click("id:btn_pick_new_event")
            time.sleep(0.4)
        self.wait_for(pe.whose_mine)

    def fill_form(self, mine, title, operator=None, sides=None, meal=False, split=False):
        self.click(pe.whose_mine if mine else pe.whose_other, scroll=False)
        self.input_text(pe.input_event_title, title)
        if sides:
            self.input_text(pe.input_side, sides)
        if not mine:
            self.input_text(pe.input_operator, operator or "홍길동")
        self.click(pe.meal_on if meal else pe.meal_off)
        # 식권을 켜면 '기본 매수' 줄이 생겨 아래 버튼 자리가 바뀐다.
        # 화면 정보가 늦게 바뀌므로 버튼 글자가 맞을 때까지 기다렸다 누른다
        target, text = (pe.method_split, "계좌이체도 구분") if split else (pe.method_cash_only, "현금만")
        self.wait_label(target, text)
        self.click(target)
        self.wait_until_selected(target)

    def create_event(self, mine, title, operator=None, sides=None, meal=False, split=False):
        """연필 버튼 > 행사 장부 작성 > 행사 만들기 > [받기 시작] → 장부 작성 화면"""
        self.open_create_form()
        self.fill_form(mine, title, operator, sides, meal, split)
        self.click(pe.btn_start_reception)
        self.wait_for(pe.input_guest_name)
        cl.allure_logs(f"{'내 행사' if mine else '다른 사람 행사'} 만들기: {title}")
