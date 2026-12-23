"""화면 요소 모음.

대부분 앱 코드의 TestId(안드로이드 resource-id)를 쓴다. 앱에서 TestId 이름을 바꾸면 여기도 고친다.
NAMES 는 시나리오(.feature)에서 [이름]으로 부르는 요소다. 예) When [연필 버튼]을 누른다
NAMES 에 없는 이름은 화면에 보이는 글자로 찾는다. 예) When [새로 시작]을 누른다
"""

# ---------- 공통 ----------
tab_home = "id:tab_home"
tab_people = "id:tab_people"
tab_events = "id:tab_events"
tab_stats = "id:tab_stats"
btn_record = "id:btn_record"
btn_settings = "id:btn_settings"
btn_save = "id:btn_save"
coach_ok = "id:coach_ok"

# ---------- 첫 실행 ----------
guide_skip = "id:guide_skip"
guide_next = "id:guide_next"
guide_start = "id:guide_start"
guide_page = "id:guide_page_{n}"
restore_title = "desc:이전 백업을 불러올까요?"
restore_new = "desc:새로 시작"
restore_pick = "desc:백업 파일 고르기"

# ---------- 홈 ----------
home_title = "desc:경조사 장부"
home_period = "id:home_period"
home_sent_total = "id:home_sent_total"
home_received_total = "id:home_received_total"
home_calendar_mode = "id:home_calendar_mode"
home_week_label = "id:home_week_label"
cal_month_title = "id:cal_month_title"
cal_prev = "id:cal_prev"
cal_next = "id:cal_next"
cal_today = "id:cal_today"
cal_day = "id:cal_day_{ymd}"
cal_day_list = "id:cal_day_list"
home_no_schedule = "id:home_no_schedule"
upcoming_item = "id:upcoming_item_{title}"
btn_all_schedules = "id:btn_all_schedules"
btn_all_records = "id:btn_all_records"
home_recent_months = "id:home_recent_months"
btn_home_stats = "id:btn_home_stats"
home_notification_off = "id:home_notification_off"
btn_share = "id:btn_share"
btn_download = "id:btn_download"
section_title = "id:home_{section}_title"
section_toggle = "id:home_{section}_toggle"
period_close = "id:period_close"

# 월 이동 창
month_jump_year = "id:month_jump_year"
month_jump_prev_year = "id:month_jump_prev_year"
month_jump_next_year = "id:month_jump_next_year"
month_jump_month = "id:month_jump_m{m}"
month_jump_error = "id:month_jump_error"
btn_month_jump = "id:btn_month_jump"
month_jump_close = "id:month_jump_close"

# ---------- 기록하기 메뉴 ----------
menu_sent = "id:menu_sent"
menu_schedule = "id:menu_schedule"
menu_received = "id:menu_received"
menu_help = "id:menu_help"
menu_close = "id:menu_close"

# 사람 고르기 · 사람 추가 · 내역
picker_search = "id:picker_search"
btn_new_person = "id:btn_new_person"
input_name = "id:input_name"
input_phone = "id:input_phone"
input_memo = "id:input_memo"
select_relation = "id:select_relation_{rel}"
select_event_type = "id:select_event_type_{type}"
select_method = "id:select_method_{method}"
input_amount = "id:input_amount"
input_date = "id:input_date"
btn_delete_record = "id:btn_delete_record"

# ---------- 사람 ----------
people_search = "id:people_search"
people_filter = "id:people_filter_{rel}"
people_count = "id:people_count"
people_item = "id:people_item_{name}"
people_limit_bar = "id:people_limit_bar"
people_free_remaining = "id:people_free_remaining"
btn_people_free_pro = "id:btn_people_free_pro"
btn_add_person = "id:btn_add_person"
person_menu = "id:person_menu"
person_sent_total = "id:person_sent_total"
person_received_total = "id:person_received_total"
btn_add_record = "id:btn_add_record"
free_remaining = "id:free_remaining"
btn_free_pro = "id:btn_free_pro"

# ---------- 일정(남의 행사) ----------
reminder_option = "id:reminder_{d}"
reminder_hour = "id:reminder_hour"
reminder_hour_item = "id:reminder_hour_{h}"
reminder_preview = "id:reminder_preview"
input_place = "id:input_place"

# ---------- 행사 ----------
events_empty = "id:events_empty"
btn_add_my_event = "id:btn_add_my_event"
btn_add_other_event = "id:btn_add_other_event"
event_item = "id:event_item_{title}"
reception_item = "id:reception_item_{title}"
whose_mine = "id:whose_mine"
whose_other = "id:whose_other"
input_event_title = "id:input_event_title"
input_side = "id:input_side"
side_groom = "id:side_groom"
side_bride = "id:side_bride"
input_operator = "id:input_operator"
meal_on = "id:meal_on"
meal_off = "id:meal_off"
method_cash_only = "id:method_cash_only"
method_split = "id:method_split"
btn_start_reception = "id:btn_start_reception"
btn_event_delete = "id:btn_event_delete"
my_event_free_notice = "id:my_event_free_notice"
btn_event_edit = "id:btn_event_edit"
btn_event_receive = "id:btn_event_receive"
event_menu = "id:event_menu"
pick_event = "id:pick_event_{title}"
btn_pick_new_event = "id:btn_pick_new_event"

# ---------- 행사 장부 작성 ----------
input_guest_name = "id:input_guest_name"
input_amount_pad = "id:input_amount_pad"
amount_button = "id:amount_{amount}"
recent_item = "id:recent_item_{i}"
recent_undo = "id:recent_undo"
recent_warning = "id:recent_warning"
entry_item = "id:entry_item_{i}"
entry_search = "id:entry_search"
entry_search_input = "id:entry_search_input"
entry_edit_name = "id:entry_edit_name"
entry_edit_amount = "id:entry_edit_amount"
entry_edit_save = "id:entry_edit_save"
entry_edit_delete = "id:entry_edit_delete"
reception_status = "id:reception_status"
receive_place = "id:receive_place"
toggle_meal = "id:toggle_meal"
chip_account = "id:chip_account"
chip_meal = "id:chip_meal_{n}"
btn_finish = "id:btn_finish"
btn_done = "id:btn_done"
summary_total = "id:summary_total"
summary_meal_total = "id:summary_meal_total"
btn_continue_receive = "id:btn_continue_receive"
btn_send = "id:btn_send"
btn_move_to_mine = "id:btn_move_to_mine"

# ---------- 공유 ----------
export_excel = "id:export_excel"
export_text = "id:export_text"
export_close = "id:export_close"
export_range = "id:export_range"
send_preview = "id:send_preview"
send_copy = "id:send_copy"
send_go = "id:send_go"
text_share_preview = "id:text_share_preview"
text_share_copy = "id:text_share_copy"

# ---------- 통계 ----------
stats_summary = "id:stats_summary"
stats_monthly_chart = "id:stats_monthly_chart"
stats_detail_relation = "id:stats_detail_relation"
stats_detail_yearly = "id:stats_detail_yearly"

# ---------- 결제 ----------
paywall_close = "id:paywall_close"
paywall_buy = "id:paywall_buy"
paywall_later = "id:paywall_later"
btn_restore_purchase = "id:btn_restore_purchase"
paywall_title = "desc:경조사 장부 프로"

# ---------- 설정 ----------
btn_backup_file = "id:btn_backup_file"
btn_restore_file = "id:btn_restore_file"
switch_auto_backup = "id:switch_auto_backup"
settings_notification = "id:settings_notification"
btn_notification_settings = "id:btn_notification_settings"
btn_help_menu = "id:btn_help_menu"
btn_reset_coach = "id:btn_reset_coach"
help_guide = "id:help_guide"
btn_privacy = "id:btn_privacy"
btn_contact = "id:btn_contact"
btn_licenses = "id:btn_licenses"
settings_version = "id:settings_version"
test_ispro = "id:test_ispro"
test_dummy_data = "id:test_dummy_data"
test_sample_data = "id:test_sample_data"
test_limit_status = "id:test_limit_status"
test_auto_backup_now = "id:test_auto_backup_now"

# 시나리오에서 [이름]으로 부르는 요소
NAMES = {
    # 공통
    "연필 버튼": btn_record, "기록하기 버튼": btn_record,
    "홈 탭": tab_home, "사람 탭": tab_people, "행사 탭": tab_events, "통계 탭": tab_stats,
    "설정 버튼": btn_settings, "저장": btn_save, "알겠어요": coach_ok,
    # 첫 실행
    "건너뛰기": guide_skip, "다음": guide_next, "시작하기": guide_start,
    "guide_page_1": "id:guide_page_1", "guide_page_2": "id:guide_page_2",
    "upcoming_item_박민수 결혼식": "id:upcoming_item_박민수 결혼식",
    "삭제": "desc:삭제",
    # 홈
    "기간 선택": home_period, "보낸 마음": home_sent_total, "받은 마음": home_received_total,
    "달력 보기 전환": home_calendar_mode, "주간 제목": home_week_label, "월 달력 제목": cal_month_title,
    "이전 달": cal_prev, "다음 달": cal_next, "오늘": cal_today, "날짜별 내역": cal_day_list,
    "다가오는 일정 없음": home_no_schedule, "일정 전체 보기": btn_all_schedules,
    "최근 기록 전체 보기": btn_all_records, "최근 6개월 그래프": home_recent_months,
    "통계 바로가기": btn_home_stats, "알림 꺼짐 안내": home_notification_off,
    "공유 버튼": btn_share, "다운로드 버튼": btn_download, "기간 선택창 닫기": period_close,
    "일정 섹션 접기": "id:home_schedules_toggle", "최근 6개월 섹션 접기": "id:home_months_toggle",
    "최근 기록 섹션 접기": "id:home_records_toggle", "일정 섹션 제목": "id:home_schedules_title",
    "연도 입력칸": month_jump_year, "이전 해": month_jump_prev_year, "다음 해": month_jump_next_year,
    "연도 오류 문구": month_jump_error, "월 이동 버튼": btn_month_jump, "월 이동 닫기": month_jump_close,
    # 기록하기
    "보냈어요": menu_sent, "일정 추가": menu_schedule, "행사 장부 작성": menu_received,
    "도움말 카드": menu_help, "메뉴 닫기": menu_close,
    "사람 검색칸": picker_search, "새 사람 추가": btn_new_person,
    "이름 입력칸": input_name, "전화번호 입력칸": input_phone, "메모 입력칸": input_memo,
    "금액 입력칸": input_amount, "이 내역 삭제": btn_delete_record, "장소 입력칸": input_place,
    # 사람
    "사람 검색": people_search, "사람 수": people_count, "사람 추가": btn_add_person,
    "남은 무료 인원 안내": free_remaining, "안내 프로 보기": btn_free_pro,
    "인원 막대": people_limit_bar, "무료 인원 안내": people_free_remaining,
    "사람 메뉴": person_menu, "사람 보낸 합계": person_sent_total, "사람 받은 합계": person_received_total,
    "사람 기록하기": btn_add_record, "프로 보기": btn_people_free_pro,
    # 일정
    "알림 시간": reminder_hour, "알림 안내 문구": reminder_preview,
    # 행사
    "행사 없음 안내": events_empty, "내 행사 추가": btn_add_my_event, "다른 사람 행사 추가": btn_add_other_event,
    "내 행사": whose_mine, "다른 사람 행사": whose_other, "행사 이름 입력칸": input_event_title,
    "받는 사람 입력칸": input_operator, "구분 입력칸": input_side, "신랑측": side_groom, "신부측": side_bride,
    "식권도 기록": meal_on, "식권 기록 안 함": meal_off, "계좌이체도 구분": method_split, "현금만": method_cash_only,
    "받기 시작": btn_start_reception, "행사 삭제": btn_event_delete, "무료 내 행사 안내": my_event_free_notice,
    "행사 수정": btn_event_edit, "장부 작성": btn_event_receive, "행사 메뉴": event_menu,
    # 장부 작성
    "손님 이름칸": input_guest_name, "장부 금액칸": input_amount_pad, "되돌리기": recent_undo,
    "같은 이름 경고": recent_warning, "이름 검색": entry_search, "이름 검색칸": entry_search_input,
    "항목 이름칸": entry_edit_name, "항목 금액칸": entry_edit_amount, "항목 저장": entry_edit_save,
    "항목 삭제": entry_edit_delete, "접수 현황": reception_status, "받는 곳": receive_place,
    "식권 켜고 끄기": toggle_meal, "계좌": chip_account, "받기 끝내기": btn_finish, "완료": btn_done,
    "요약 합계": summary_total, "식권 합계": summary_meal_total, "이어서 작성": btn_continue_receive,
    "장부 공유하기": btn_send, "내 행사로 바꾸기": btn_move_to_mine,
    # 공유
    "엑셀 파일": export_excel, "텍스트": export_text, "공유 닫기": export_close, "공유 범위": export_range,
    "보낼 글": send_preview, "복사": send_copy, "보내기": send_go,
    "글 미리보기": text_share_preview, "글 복사": text_share_copy,
    # 통계
    "통계 요약": stats_summary, "월별 그래프": stats_monthly_chart,
    "관계별 통계": stats_detail_relation, "연도별 통계": stats_detail_yearly,
    # 결제
    "결제 닫기": paywall_close, "프로 시작하기": paywall_buy, "나중에 할게요": paywall_later,
    "구매 복원": btn_restore_purchase, "결제 화면 제목": paywall_title,
    # 설정
    "백업 파일 만들기": btn_backup_file, "백업에서 복원": btn_restore_file, "자동 백업": switch_auto_backup,
    "알림 상태": settings_notification, "알림 설정 열기": btn_notification_settings,
    "사용 방법": btn_help_menu, "도움말 처음부터 다시 보기": btn_reset_coach, "처음 가이드 다시 보기": help_guide,
    "개인정보처리방침": btn_privacy, "문의하기": btn_contact, "오픈소스 라이선스": btn_licenses,
    "앱 버전": settings_version, "isPro 테스트 스위치": test_ispro, "더미데이터 추가": test_dummy_data,
    "샘플 데이터 넣기": test_sample_data, "무료 한도 상태": test_limit_status,
}


# [people_item_김철수] 처럼 TestId 이름을 그대로 적어도 된다
ID_PREFIXES = ("people_item_", "people_filter_", "select_relation_", "select_event_type_",
               "select_method_", "upcoming_item_", "event_item_", "reception_item_",
               "guide_page_", "amount_", "entry_item_", "recent_item_", "month_jump_m",
               "reminder_", "pick_event_", "cal_day_", "chip_meal_", "export_", "send_",
               "text_share_")


def resolve(name):
    """[이름] → locator. NAMES 에 없으면 화면 글자와 정확히 같은 요소"""
    if name in NAMES:
        return NAMES[name]
    if any(name.startswith(prefix) for prefix in ID_PREFIXES):
        return "id:" + name
    if ":" in name and name.split(":", 1)[0] in ("id", "desc", "descContains", "descStarts", "text", "xpath"):
        return name
    return "desc:" + name
