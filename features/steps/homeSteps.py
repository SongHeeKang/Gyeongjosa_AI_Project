"""홈 화면(달력 · 기간 · 섹션) 단계. 날짜는 실행하는 날 기준으로 계산한다."""
import datetime as dt

from behave import step, use_step_matcher

import pages.PageElements as pe
from base.BasePage import BasePage

use_step_matcher("re")


def today():
    return dt.date.today()


def add_months(d, n):
    m = d.month - 1 + n
    return d.replace(year=d.year + m // 12, month=m % 12 + 1, day=1)


@step(r"달력에서 오늘 날짜를 누른다")
def step_tap_today(context):
    BasePage(context.driver, context).click(pe.cal_day.format(ymd=today().strftime("%Y%m%d")))


@step(r"\[월 달력 제목\]에 (?P<which>이번|지난|다음) 달이 보인다")
def step_month_title(context, which):
    d = add_months(today(), {"이번": 0, "지난": -1, "다음": 1}[which])
    BasePage(context.driver, context).should_contain(pe.cal_month_title, f"{d.year}년 {d.month}월")


@step(r"\[기간 선택\]에 올해가 보인다")
def step_period_this_year(context):
    BasePage(context.driver, context).should_contain(pe.home_period, f"{today().year}년 나의 경조사")


@step(r"월 이동 창에서 (?P<year>\d+)년 (?P<month>\d+)월을 고른다")
def step_jump(context, year, month):
    p = BasePage(context.driver, context)
    p.input_text(pe.month_jump_year, year, scroll=False)
    p.click(pe.month_jump_month.format(m=month), scroll=False)


@step(r"\[(?P<section>일정|최근 6개월|최근 기록)\] 섹션이 접혀 있다")
def step_section_folded(context, section):
    sid = {"일정": "schedules", "최근 6개월": "months", "최근 기록": "records"}[section]
    p = BasePage(context.driver, context)
    p.scroll_to(pe.section_toggle.format(section=sid))
    if p.is_selected(pe.section_toggle.format(section=sid)):
        p.fail(f"{section} 섹션이 펼쳐져 있어요")


use_step_matcher("parse")
