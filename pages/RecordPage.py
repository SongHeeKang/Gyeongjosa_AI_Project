import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage


class RecordPage(BasePage):
    """연필 버튼 메뉴 · 보냈어요(사람 고르기 · 사람 추가 · 내역 추가/수정/삭제)"""

    def open_menu(self):
        self.click(pe.btn_record, scroll=False)
        self.wait_for(pe.menu_sent)

    def add_person_in_form(self, name, relation=None, phone=None, memo=None):
        """'사람 추가' 창을 채우고 저장한다"""
        self.input_text(pe.input_name, name)
        if relation:
            self.click(pe.select_relation.format(rel=relation))
        if phone:
            self.input_text(pe.input_phone, phone)
        if memo:
            self.input_text(pe.input_memo, memo)
        self.click(pe.btn_save)

    def fill_record(self, amount=None, received=False, event_type=None, method=None, memo=None):
        """'내역 추가/수정' 창을 채운다 (저장은 따로)"""
        self.wait_for(pe.input_amount)
        if received:
            self.click("desc:받음 (내가 받음)")
        if amount is not None:
            self.input_text(pe.input_amount, str(amount))
        if event_type:
            self.click(pe.select_event_type.format(type=event_type))
        if method:
            self.click(pe.select_method.format(method=method))
        if memo:
            self.input_text(pe.input_memo, memo)

    def save(self):
        self.click(pe.btn_save)

    def add_sent_record(self, name, amount, relation=None, new_person=True, received=False):
        """홈의 연필 버튼 > 보냈어요 > (새 사람 추가 또는 고르기) > 금액 저장"""
        self.open_menu()
        self.click(pe.menu_sent, scroll=False)
        if new_person:
            self.click(pe.btn_new_person, scroll=False)
            self.add_person_in_form(name, relation)
        else:
            self.click(f"descStarts:{name}")
        self.fill_record(amount=amount, received=received)
        self.save()
        self.wait_for(pe.tab_home)
        cl.allure_logs(f"{name} {'받음' if received else '보냄'} {amount:,}원 기록")
