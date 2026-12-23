import time

import config.config as config
import pages.PageElements as pe
import utilities.CustomLogger as cl
import utilities.adb as adb
import utilities.app_state as app_state
from base.BasePage import BasePage


class StartPage(BasePage):
    """앱 켜기 · 첫 실행 가이드 · 이전 백업 묻기"""

    def launch_fresh(self):
        """새로 설치한 상태 그대로 앱을 켠다 (가이드부터 보인다)"""
        self.driver.activate_app(config.APP_PACKAGE)
        cl.allure_logs("앱 데이터 초기화 후 첫 실행")

    def open_home(self, pro=False, extra=None, coach_seen=True):
        """가이드 · 이전 백업 묻기 · (선택) 화면별 도움말을 본 상태로 홈을 연다"""
        prefs = app_state.seen_everything()
        if not coach_seen:
            prefs = {k: v for k, v in prefs.items() if not k.startswith("coach_seen_")}
        if pro:
            prefs["dev_pro_override"] = True
        prefs.update(extra or {})
        adb.force_stop()                       # 켜져 있으면 설정을 다시 읽지 않으므로 먼저 닫는다
        app_state.write_prefs(prefs)
        self.driver.activate_app(config.APP_PACKAGE)
        self.wait_home()
        cl.allure_logs("홈 화면 진입" + (" (프로 사용자)" if pro else ""))

    def wait_home(self):
        """홈 탭이 보일 때까지 기다린다. 알림 권한이 꺼져 있으면 앱이 묻는 창은 [허용 안 함]으로 닫는다"""
        end = time.time() + config.WAIT_TIME * 2     # 첫 화면(스플래시)이 늦게 넘어갈 때가 있다
        while time.time() < end:
            if self.finds(pe.tab_home) or self.finds("id:coach_ok"):   # 홈 도움말이 덮고 있어도 홈이 열린 것
                return
            deny = self.finds("desc:허용 안 함")
            if deny:
                deny[0].click()
                time.sleep(0.8)
            time.sleep(0.3)
        self.fail("홈 화면이 열리지 않았어요")

    def restart_app(self):
        """앱을 완전히 닫았다가 다시 켠다 (데이터는 그대로)"""
        self.driver.terminate_app(config.APP_PACKAGE)
        time.sleep(1)
        self.driver.activate_app(config.APP_PACKAGE)
        self.wait_home()
        cl.allure_logs("앱 재시작")

    def skip_guide(self):
        self.click(pe.guide_skip, scroll=False)

    def start_new(self):
        self.click(pe.restore_new, scroll=False)
