import pages.PageElements as pe
from base.BasePage import BasePage


class HomePage(BasePage):
    def open(self):
        self.go_tab(pe.tab_home)
        self.wait_for(pe.home_sent_total)
