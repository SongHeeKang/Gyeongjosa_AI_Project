"""기록을 만들어 두는 단계(사람 · 보냄/받음 · 일정 · 행사 · 손님)와 화면 이동 단계"""
import time

from behave import step, use_step_matcher

import utilities.adb as adb
import utilities.CustomLogger as cl
from base.BasePage import BasePage

import pages.PageElements as pe
from pages.EventPage import EventPage
from pages.HomePage import HomePage
from pages.LedgerPage import LedgerPage
from pages.PeoplePage import PeoplePage
from pages.RecordPage import RecordPage
from pages.SchedulePage import SchedulePage
from pages.SettingsPage import SettingsPage

use_step_matcher("re")


def won(text):
    return int(text.replace(",", ""))


# ---------- 사람 · 보냄/받음 ----------
@step(r'사람 "(?P<name>[^"]+)"(?:을|를) "(?P<rel>[^"]+)" 관계로 추가한다')
def step_add_person(context, name, rel):
    PeoplePage(context.driver, context).add_person(name, rel)


@step(r'"(?P<name>[^"]+)"에게 (?P<amount>[\d,]+)원을 보낸 기록을 남긴다')
def step_sent(context, name, amount):
    RecordPage(context.driver, context).add_sent_record(name, won(amount))


@step(r'"(?P<name>[^"]+)"에게서 (?P<amount>[\d,]+)원을 받은 기록을 남긴다')
def step_received(context, name, amount):
    RecordPage(context.driver, context).add_sent_record(name, won(amount), received=True)


@step(r'이미 등록된 "(?P<name>[^"]+)"에게 (?P<amount>[\d,]+)원을 보낸 기록을 남긴다')
def step_sent_existing(context, name, amount):
    RecordPage(context.driver, context).add_sent_record(name, won(amount), new_person=False)


@step(r'사람 탭에서 "(?P<name>[^"]+)"(?:을|를) 연다')
def step_open_person(context, name):
    p = PeoplePage(context.driver, context)
    p.open()
    p.open_person(name)


@step(r'사람 메뉴에서 \[(?P<item>[^\]]+)\](?:을|를) 고른다')
def step_person_menu(context, item):
    PeoplePage(context.driver, context).person_menu(item)


# ---------- 일정 ----------
@step(r'일정 "(?P<name>[^"]+)"(?:을|를) 추가한다')
def step_add_schedule(context, name):
    SchedulePage(context.driver, context).add_schedule(name)


@step(r"일정 추가 화면을 연다")
def step_open_schedule_form(context):
    SchedulePage(context.driver, context).open_form()


# ---------- 행사 · 장부 ----------
@step(r'다른 사람 행사 "(?P<title>[^"]+)"(?:을|를) 만들고 받기를 시작한다')
def step_other_event(context, title):
    EventPage(context.driver, context).create_event(mine=False, title=title)


@step(r'구분 "(?P<sides>[^"]+)" · 식권 · 계좌이체 구분이 있는 다른 사람 행사 "(?P<title>[^"]+)"(?:을|를) 만들고 받기를 시작한다')
def step_other_event_full(context, sides, title):
    EventPage(context.driver, context).create_event(
        mine=False, title=title, sides=sides, meal=True, split=True)


@step(r'식권 · 계좌이체 구분이 있는 다른 사람 행사 "(?P<title>[^"]+)"(?:을|를) 만들고 받기를 시작한다')
def step_other_event_meal(context, title):
    EventPage(context.driver, context).create_event(mine=False, title=title, meal=True, split=True)


@step(r'내 행사 "(?P<title>[^"]+)"(?:을|를) 만들고 받기를 시작한다')
def step_my_event(context, title):
    EventPage(context.driver, context).create_event(mine=True, title=title)


@step(r"행사 만들기 화면을 연다")
def step_open_event_form(context):
    EventPage(context.driver, context).open_create_form()


@step(r'손님 "(?P<name>[^"]+)" (?P<amount>[\d,]+)원을 저장한다')
def step_add_guest(context, name, amount):
    LedgerPage(context.driver, context).add_guest(name, won(amount))


@step(r"받기를 끝낸다")
def step_finish(context):
    LedgerPage(context.driver, context).finish()


# ---------- 화면 이동 ----------
@step(r"홈 탭으로 간다")
def step_go_home(context):
    HomePage(context.driver, context).open()


@step(r"사람 탭으로 간다")
def step_go_people(context):
    PeoplePage(context.driver, context).open()


@step(r"행사 탭으로 간다")
def step_go_events(context):
    EventPage(context.driver, context).open_tab()


@step(r"통계 탭으로 간다")
def step_go_stats(context):
    RecordPage(context.driver, context).go_tab(pe.tab_stats, pe.stats_summary)


@step(r"설정 화면을 연다")
def step_open_settings(context):
    SettingsPage(context.driver, context).open()


@step(r"연필 버튼 메뉴를 연다")
def step_open_menu(context):
    RecordPage(context.driver, context).open_menu()


# ---------- 테스트 데이터 ----------
@step(r"테스트 메뉴에서 샘플 데이터를 넣는다")
def step_sample(context):
    SettingsPage(context.driver, context).put_sample_data()


@step(r"테스트 메뉴에서 더미데이터를 넣는다")
def step_dummy(context):
    SettingsPage(context.driver, context).put_dummy_data()


use_step_matcher("parse")


# ---------- 자동 백업 (Download/경조사장부) ----------
use_step_matcher("re")
BACKUP_DIR = "/sdcard/Download/경조사장부"


@step(r"자동 백업 폴더의 파일 목록을 기억해 둔다")
def step_remember_backups(context):
    context.backup_before = set(adb.list_files(BACKUP_DIR))


@step(r"(?P<sec>\d+)초 안에 자동 백업 폴더에 새 백업 파일이 생긴다")
def step_new_backup(context, sec):
    end = time.time() + int(sec)
    while time.time() < end:
        new = set(adb.list_files(BACKUP_DIR)) - context.backup_before
        if new:
            cl.allure_logs(f"새 자동 백업 파일: {', '.join(sorted(new))}")
            return
        time.sleep(1)
    BasePage(context.driver, context).fail(f"{sec}초 안에 {BACKUP_DIR}에 새 백업 파일이 생기지 않았어요")


use_step_matcher("parse")
