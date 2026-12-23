import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage
from pages.RecordPage import RecordPage


class PeoplePage(BasePage):
    """사람 탭 · 사람 상세"""

    def open(self):
        self.go_tab(pe.tab_people, pe.people_count)

    def add_person(self, name, relation=None, phone=None, memo=None):
        self.open()
        self.click(pe.btn_add_person, scroll=False)
        RecordPage(self.driver, self.context).add_person_in_form(name, relation, phone, memo)
        self.wait_for(pe.person_menu)          # 저장하면 그 사람 상세로 간다
        cl.allure_logs(f"사람 추가: {name}")

    def search(self, text):
        self.input_text(pe.people_search, text, scroll=False)

    def open_person(self, name):
        self.click(pe.people_item.format(name=name))
        self.wait_for(pe.person_menu)

    def person_menu(self, item):
        self.click(pe.person_menu, scroll=False)
        self.click(f"desc:{item}", scroll=False)
