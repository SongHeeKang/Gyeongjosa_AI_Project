"""화면 흐름도(docs/flow)에 쓸 앱 화면을 에뮬레이터에서 자동으로 찍는다.

자동화와 같은 Page Object로 예시 데이터를 만들고, 화면을 차례로 열며 PNG로 저장한다.
사용법 (에뮬레이터 · Appium이 켜져 있어야 함):
    python tools/capture_flow.py            # 전부
    python tools/capture_flow.py home stats # 이름에 이 글자가 들어간 단계만 (데이터 만들기는 늘 함)
저장 위치: docs/flow/screens/<이름>.png
"""
import os
import sys
import time
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from appium import webdriver  # noqa: E402

import config.config as config  # noqa: E402
import pages.PageElements as pe  # noqa: E402
import utilities.adb as adb  # noqa: E402
from base.BasePage import BasePage  # noqa: E402
from features.environment import EMPTY_IME, _options  # noqa: E402
from pages.EventPage import EventPage  # noqa: E402
from pages.LedgerPage import LedgerPage  # noqa: E402
from pages.PeoplePage import PeoplePage  # noqa: E402
from pages.RecordPage import RecordPage  # noqa: E402
from pages.SchedulePage import SchedulePage  # noqa: E402
from pages.StartPage import StartPage  # noqa: E402

OUT = os.path.join(config.BASE_DIR, "docs", "flow", "screens")
ONLY = sys.argv[1:]


def demo_status_bar(on=True):
    """상태 표시줄을 깔끔하게 (시계 9:00 · 배터리 가득 · 알림 아이콘 없음)"""
    b = ["am", "broadcast", "-a", "com.android.systemui.demo", "-e", "command"]
    if not on:
        adb.shell(*b, "exit")
        return
    adb.shell("settings", "put", "global", "sysui_demo_allowed", "1")
    adb.shell(*b, "enter")
    adb.shell(*b, "clock", "-e", "hhmm", "0900")
    adb.shell(*b, "battery", "-e", "level", "100", "-e", "plugged", "false")
    adb.shell(*b, "network", "-e", "wifi", "show", "-e", "level", "4", "-e", "mobile", "hide")
    adb.shell(*b, "notifications", "-e", "visible", "false")


class Shooter:
    def __init__(self, driver):
        self.ctx = SimpleNamespace(auto_coach=True, data={})
        self.d = driver
        self.p = BasePage(driver, self.ctx)
        self.done = []
        self.failed = []

    def shot(self, name, settle=0.8):
        time.sleep(settle)
        os.makedirs(OUT, exist_ok=True)
        self.d.get_screenshot_as_file(os.path.join(OUT, f"{name}.png"))
        self.done.append(name)
        print("  찍음:", name)

    def step(self, name, fn):
        if ONLY and not any(o in name for o in ONLY):
            return
        print("단계:", name)
        try:
            fn()
        except Exception as e:  # 한 단계가 실패해도 나머지는 계속 찍는다
            self.failed.append(f"{name}: {str(e).splitlines()[0][:150]}")
            print("  실패:", self.failed[-1])
            self.p.save_screenshot_to_file("capture_fail_" + name)
        finally:
            self.home()

    def home(self):
        """열린 창 · 상세 화면을 닫고 홈 탭으로"""
        for _ in range(5):
            if self.p.finds(pe.tab_home):
                break
            self.d.back()
            time.sleep(0.7)
        # 나가기 확인창이 뜨면 [나가기]
        leave = self.p.finds("desc:나가기")
        if leave:
            leave[0].click()
            time.sleep(0.7)
        if self.p.finds(pe.tab_home):
            self.p.click(pe.tab_home, scroll=False)


def main():
    driver = webdriver.Remote(config.APPIUM_URL, options=_options())
    driver.implicitly_wait(0)
    original_ime = adb.shell("settings", "get", "secure", "default_input_method")
    adb.shell("ime", "enable", EMPTY_IME)
    adb.shell("ime", "set", EMPTY_IME)
    demo_status_bar(True)
    s = Shooter(driver)
    p = s.p
    start = StartPage(driver, s.ctx)
    rec = RecordPage(driver, s.ctx)
    try:
        # ---------- 1. 처음 실행: 가이드 → 이전 백업 묻기 → 알림 권한 → 홈 도움말 ----------
        if not ONLY or any(o in "onboarding" for o in ONLY):
            print("단계: onboarding")
            adb.clear_app()
            adb.reset_runtime_permissions()
            start.launch_fresh()
            p.wait_for("id:guide_page_1", timeout=40)
            n = 1
            while True:
                s.shot(f"01_guide_{n}")
                if p.finds(pe.guide_start):
                    p.click(pe.guide_start, scroll=False)
                    break
                p.click(pe.guide_next, scroll=False)
                n += 1
            p.wait_for(pe.restore_title)
            s.shot("02_restore_prompt")
            p.click(pe.restore_new, scroll=False)
            # 앱의 안내 창 → [허용하기] → 안드로이드 권한 창 → [허용]
            if p.is_present("desc:허용하기", timeout=8):
                s.shot("03_notification_ask")
                p.click("desc:허용하기", scroll=False)
                sys_allow = "id:com.android.permissioncontroller:id/permission_allow_button"
                if p.is_present(sys_allow, timeout=5):   # 안드로이드 권한 창 (기기 언어로 나옴)
                    p.click(sys_allow, scroll=False)
            p.wait_for(pe.coach_ok, timeout=20)
            s.shot("04_home_coach")

        # ---------- 예시 데이터 만들기 ----------
        print("단계: 예시 데이터")
        adb.clear_app()
        adb.grant_notification()
        start.open_home()
        rec.add_sent_record("김민준", 100000, relation="친구")
        rec.add_sent_record("이서연", 50000, relation="회사")
        rec.add_sent_record("박지훈", 100000, relation="가족", received=True)
        rec.add_sent_record("최유진", 50000, relation="지인")
        SchedulePage(driver, s.ctx).add_schedule("정하늘", relation="친구", event_type="결혼",
                                                 place="서울 웨딩홀", reminder=1)
        ev = EventPage(driver, s.ctx)
        ledger = LedgerPage(driver, s.ctx)
        ev.create_event(mine=True, title="우리 아이 돌잔치")
        for name, amount in [("김민준", 100000), ("한소희", 50000), ("오세훈", 100000)]:
            ledger.add_guest(name, amount)
        s.shot("44_receive_money_mine")
        p.click(pe.btn_done, scroll=False)          # 내 행사는 [완료]
        p.wait_for(pe.tab_home)
        ev.create_event(mine=False, title="동생 결혼식", sides="신랑측,신부측", meal=True, split=True)
        for name, amount in [("윤도현", 50000), ("강민지", 100000), ("서준호", 100000)]:
            ledger.add_guest(name, amount)
        s.shot("45_receive_money_other")
        ledger.finish()                              # 다른 사람 행사는 [받기 끝내기] → 요약
        s.shot("46_receive_summary")
        p.click(pe.btn_send)
        s.shot("47_ledger_send")
        s.home()

        # ---------- 2. 홈 ----------
        def home():
            p.dismiss_coach()
            p.wait_for(pe.home_sent_total)
            s.shot("10_home")
            p.click(pe.home_period, scroll=False)
            s.shot("11_home_period_sheet")
            p.back()
            p.click(pe.home_calendar_mode)
            s.shot("12_home_month_calendar")
            p.click(pe.home_calendar_mode)
            p.click(pe.btn_all_schedules)
            s.shot("13_all_schedules")
            p.back()
            p.click(pe.btn_all_records)
            s.shot("14_all_records")
            p.back()
            p.scroll_to(pe.home_recent_months)
            s.shot("15_home_scrolled")
        s.step("home", home)

        def share():
            p.click(pe.btn_share, scroll=False)
            s.shot("16_share_sheet")
        s.step("share", share)

        # ---------- 3. 기록하기 메뉴 ----------
        def record():
            rec.open_menu()
            s.shot("20_record_menu")
            p.click(pe.menu_sent, scroll=False)
            p.wait_for(pe.picker_search)
            s.shot("21_person_picker")
            p.click(pe.btn_new_person, scroll=False)
            p.wait_for(pe.input_name)
            s.shot("22_person_form")
            s.home()
            rec.open_menu()
            p.click(pe.menu_sent, scroll=False)
            p.click("descStarts:김민준")
            p.wait_for(pe.input_amount)
            s.shot("23_record_form")
        s.step("record", record)

        def schedule():
            SchedulePage(driver, s.ctx).open_form()
            s.shot("30_schedule_form")
        s.step("schedule", schedule)

        def pick_event():
            rec.open_menu()
            p.click(pe.menu_received, scroll=False)
            p.wait_for(pe.btn_pick_new_event)
            s.shot("42_pick_event")
            p.click(pe.btn_pick_new_event)
            p.wait_for(pe.whose_mine)
            s.shot("43_event_create_form")
        s.step("pick_event", pick_event)

        # ---------- 4. 사람 탭 ----------
        def people():
            PeoplePage(driver, s.ctx).open()
            s.shot("50_people")
            PeoplePage(driver, s.ctx).open_person("김민준")
            s.shot("51_person_detail")
        s.step("people", people)

        # ---------- 5. 행사 탭 ----------
        def events():
            ev.open_tab()
            p.wait_for("id:event_item_우리 아이 돌잔치")
            s.shot("60_events")
            p.click("id:event_item_우리 아이 돌잔치")
            p.wait_for(pe.btn_event_receive)
            s.shot("61_my_event_detail")
            p.back()
            p.click("id:reception_item_동생 결혼식")
            p.wait_for(pe.btn_continue_receive)
            s.shot("62_other_event_detail")
        s.step("events", events)

        # ---------- 6. 통계 · 결제 ----------
        def stats():
            rec.go_tab(pe.tab_stats, pe.stats_summary)
            s.shot("70_stats")
            p.click(pe.stats_detail_relation)
            p.wait_for(pe.paywall_title)
            s.shot("71_paywall")
        s.step("stats", stats)

        # ---------- 7. 설정 ----------
        def settings():
            p.click(pe.btn_settings, scroll=False)
            p.wait_for(pe.btn_backup_file)
            s.shot("80_settings")
            p.click(pe.btn_help_menu)
            s.shot("81_help")
        s.step("settings", settings)
    finally:
        demo_status_bar(False)
        if original_ime:
            adb.shell("ime", "set", original_ime)
        driver.quit()
    print(f"\n찍은 화면 {len(s.done)}장 → {OUT}")
    for f in s.failed:
        print("실패:", f)


if __name__ == "__main__":
    main()
