import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage
from pages.RecordPage import RecordPage


class SchedulePage(BasePage):
    """일정 추가(남의 행사) · 일정 상세"""

    def open_form(self):
        RecordPage(self.driver, self.context).open_menu()
        self.click(pe.menu_schedule, scroll=False)
        self.wait_for(pe.input_name)

    def add_schedule(self, name, relation=None, event_type=None, place=None, reminder=None):
        self.open_form()
        self.input_text(pe.input_name, name)
        if relation:
            self.click(pe.select_relation.format(rel=relation))
        if event_type:
            self.click(pe.select_event_type.format(type=event_type))
        if place:
            self.input_text(pe.input_place, place)
        if reminder is not None:
            self.click(pe.reminder_option.format(d=reminder))
        self.click(pe.btn_save)
        self.wait_for(pe.tab_home)
        cl.allure_logs(f"일정 추가: {name}")
