import time

import pages.PageElements as pe
import utilities.CustomLogger as cl
from base.BasePage import BasePage


class SettingsPage(BasePage):
    """설정 · 테스트 전용 메뉴(debug 빌드)"""

    def open(self):
        self.click(pe.btn_settings, scroll=False)
        self.wait_for(pe.btn_backup_file)

    def put_sample_data(self):
        """테스트 메뉴 '샘플 데이터 넣기' (사람 5명, 내역 10개)"""
        self.open()
        self.click(pe.test_sample_data)
        self.wait_for("descContains:샘플 데이터를 넣었어요")
        self.back()
        cl.allure_logs("샘플 데이터 넣기 (사람 5명, 내역 10개)")

    def put_dummy_data(self):
        """테스트 메뉴 '더미데이터 추가' (사람 50명 등)"""
        self.open()
        self.click(pe.test_dummy_data)
        self.wait_for("descContains:더미 데이터를 넣었어요", timeout=60)
        self.back()
        time.sleep(1)
        cl.allure_logs("더미데이터 추가 (사람 50명)")
