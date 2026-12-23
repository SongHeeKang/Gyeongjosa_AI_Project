import time

import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage


class LedgerPage(BasePage):
    """행사 장부 작성 · 받기 끝내기 요약 · 빠른 연속 입력"""

    def add_guest(self, name, amount):
        """손님 이름을 적고 금액 버튼(5만 · 10만 …)을 누르면 바로 저장된다.
        금액 버튼에 없는 금액은 금액칸에 적고 금액 버튼 자리 대신 저장한다"""
        self.input_text(pe.input_guest_name, name, scroll=False)
        button = pe.amount_button.format(amount=amount)
        if self.finds(button):
            self.click(button, scroll=False)
        else:
            self.input_text(pe.input_amount_pad, str(amount), scroll=False)
            self.driver.execute_script("mobile: performEditorAction", {"action": "done"})
        time.sleep(0.6)
        cl.allure_logs(f"손님 저장: {name} {amount:,}원")

    def finish(self):
        self.click(pe.btn_finish, scroll=False)
        self.wait_for(pe.summary_total)
