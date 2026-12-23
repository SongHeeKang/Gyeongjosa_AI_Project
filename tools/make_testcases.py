"""경조사 장부 테스트케이스 엑셀 만들기

features/*.feature 의 시나리오(@TC-xxx)를 읽어 '자동화 가능' 케이스로 넣고,
자동화로 확인할 수 없는 케이스(MANUAL_CASES)는 '불가'와 사유를 넣어 함께 만든다.

    .venv/bin/python tools/make_testcases.py

이미 엑셀이 있으면 사람이 적어 둔 '실제 결과' · '비고'는 그대로 옮겨 온다.
자동화 결과(test_result.json)는 tools/update_tc_result.py 가 채운다.
"""
import glob
import os
import re
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
import config.config as config  # noqa: E402

FONT = "맑은 고딕"
TC_SHEET = "테스트케이스"
REQ_SHEET = "요구사항"
DASH_SHEET = "대시보드"
RESULTS = ["Pass", "Fail", "Block", "N/T"]
QUALITY = ["기능적합성", "성능효율성", "호환성", "사용성", "신뢰성", "보안성", "유지보수성", "이식성"]

# ---------------------------------------------------------------------------
# 요구사항 (영역) — 요구사항ID, 영역, 요구사항 설명, feature 파일
# ---------------------------------------------------------------------------
REQUIREMENTS = [
    ("REQ-ONB", "첫 실행", "첫 실행 가이드(4장) · 건너뛰기 · 이전 백업 불러오기 묻기", "onboarding"),
    ("REQ-HOME", "홈", "요약 카드(기간 선택) · 일정 달력(주간/월) · 다가오는 일정 · 최근 6개월 · 최근 기록 · 섹션 접기", "home"),
    ("REQ-REC", "기록하기", "연필 버튼 메뉴 · 보낸/받은 돈 기록 입력 · 수정 · 삭제", "record"),
    ("REQ-PPL", "사람", "사람 목록 · 검색 · 관계 필터 · 추가 · 수정 · 삭제 · 무료 인원 안내", "people"),
    ("REQ-SCH", "일정", "남의 행사 일정 추가 · 알림 설정 · 일정 상세 · 수정 · 삭제 · 빠른 연속 입력", "schedule"),
    ("REQ-EVT", "행사", "행사 만들기(내 행사/다른 사람 행사) · 행사 탭 · 내 행사 한도 · 행사 수정 · 삭제", "event"),
    ("REQ-LED", "행사 장부", "행사 장부 작성(손님 · 금액 · 식권 · 계좌) · 되돌리기 · 항목 수정/삭제 · 받기 끝내기 · 내 행사로 바꾸기", "ledger"),
    ("REQ-SHR", "공유·다운로드", "홈 · 행사 상세의 엑셀/텍스트 공유 · 폰에 저장 · 장부 보내기(복사/보내기)", "share"),
    ("REQ-STAT", "통계", "요약 · 월별 그래프 · 관계별/연도별 통계(프로)", "stats"),
    ("REQ-PRO", "프로·결제", "결제 화면 · 무료 한도(사람 50명 · 내 행사 1개) · 구매/복원", "pro"),
    ("REQ-SET", "설정·백업", "백업 파일 · 복원 · 자동 백업 · 알림 상태 · 사용 방법 · 문의 · 개인정보처리방침 · 라이선스 · 버전", "settings"),
    ("REQ-NAV", "화면 이동", "하단 탭 · 뒤로 가기 · 종료 확인 · 작성 중 나가기 확인", "navigation"),
    ("REQ-HELP", "도움말", "화면별 도움말 자동 표시(한 번) · 연필 버튼 > 도움말 · 처음부터 다시 보기", "help"),
    ("REQ-NOTI", "알림", "일정 알림 예약 · 알림 권한 안내", None),
    ("REQ-UPD", "앱 업데이트", "앱 실행 시 Play 새 버전 확인 · 업데이트 묻기", None),
    ("REQ-NFR", "비기능", "데이터 유지(신뢰성) · 사용성 · 성능 · 호환성", "reliability"),
]
FEATURE_TO_REQ = {f: r for r, _, _, f in REQUIREMENTS if f}

# ---------------------------------------------------------------------------
# 자동화 케이스별 품질지표 · 중요도 · 비고 (없으면 영역 기본값)
# ---------------------------------------------------------------------------
AREA_DEFAULT = {
    "REQ-NAV": ("사용성", "중"), "REQ-HELP": ("사용성", "하"), "REQ-NFR": ("신뢰성", "상"),
}
OVERRIDES = {
    # 상: 돈 · 사람 데이터가 만들어지고 바뀌는 핵심 흐름, 무료 한도
    "TC-REC-003": ("기능적합성", "상"), "TC-REC-004": ("기능적합성", "상"), "TC-REC-008": ("기능적합성", "상"),
    "TC-REC-009": ("기능적합성", "상"), "TC-REC-010": ("기능적합성", "상"),
    "TC-PPL-002": ("기능적합성", "상"), "TC-PPL-009": ("기능적합성", "상"),
    "TC-SCH-001": ("기능적합성", "상"), "TC-SCH-008": ("기능적합성", "상"),
    "TC-EVT-006": ("기능적합성", "상"), "TC-EVT-007": ("기능적합성", "상"), "TC-EVT-011": ("신뢰성", "상"),
    "TC-EVT-012": ("기능적합성", "상"),
    "TC-LED-001": ("기능적합성", "상"), "TC-LED-009": ("기능적합성", "상"), "TC-LED-011": ("기능적합성", "상"),
    "TC-PRO-005": ("기능적합성", "상"), "TC-SET-005": ("신뢰성", "상"), "TC-SET-011": ("신뢰성", "상"),
    "TC-HOME-001": ("기능적합성", "상"),
    # 입력 확인 안내 (사용성)
    "TC-REC-006": ("사용성", "중"), "TC-PPL-003": ("사용성", "중"), "TC-SCH-002": ("사용성", "중"),
    "TC-EVT-002": ("사용성", "중"), "TC-EVT-003": ("사용성", "중"), "TC-LED-004": ("사용성", "중"),
    # 다른 앱과 주고받기 (호환성 - 상호운용성)
    "TC-SHR-005": ("호환성", "중"), "TC-SHR-006": ("호환성", "중"), "TC-SHR-007": ("호환성", "중"),
    "TC-SHR-008": ("호환성", "중"), "TC-SHR-010": ("호환성", "중"), "TC-SHR-011": ("호환성", "중"),
    "TC-SET-007": ("호환성", "하"), "TC-SET-008": ("호환성", "하"),
    # 낮은 중요도
    "TC-SET-002": ("기능적합성", "하"), "TC-SET-006": ("기능적합성", "하"), "TC-SET-009": ("사용성", "하"),
    "TC-SET-010": ("사용성", "하"), "TC-NAV-001": ("사용성", "상"),
}
NOTES = {
    "TC-REC-006": "[결함] 내역 추가 창(아래에서 올라오는 창)이 안내 메시지를 가려 화면에 보이지 않음. 저장은 막힘",
    "TC-PPL-003": "[결함] 사람 추가 창이 안내 메시지를 가려 화면에 보이지 않음. 저장은 막힘",
    "TC-SET-005": "공유창이 열리는 것까지 자동화. 실제 보관(카톡 등)은 수동",
    "TC-SHR-007": "파일 저장 화면이 열리는 것까지 자동화. 저장한 파일 내용은 TC-SHR-101(수동)",
    "TC-SHR-008": "파일 저장 화면이 열리는 것까지 자동화",
    "TC-SET-007": "에뮬레이터 Chrome 기준",
    "TC-SET-008": "에뮬레이터 Gmail 기준",
    "TC-SET-011": "Android 10 이상에서만 동작(앱 사양)",
    "TC-PRO-005": "테스트 메뉴(debug 빌드) '더미데이터 추가'로 50명을 만든다",
    "TC-PRO-006": "테스트 메뉴(debug 빌드) '더미데이터 추가'로 50명을 만든다",
    "TC-PRO-004": "테스트 메뉴(debug 빌드) 전용",
}

# ---------------------------------------------------------------------------
# 자동화 불가 케이스 (수동)
# ---------------------------------------------------------------------------
MANUAL_CASES = [
    # (요구사항, TC, 품질지표, 중요도, 사전조건, 절차, 예상 결과, 불가 사유)
    ("REQ-PPL", "TC-PPL-101", "기능적합성", "중", "사람 탭",
     ["사람 추가 화면에서 연락처 불러오기를 누른다", "연락처 앱에서 사람을 고른다"],
     ["이름 · 전화번호가 입력칸에 채워진다"],
     "안드로이드 연락처 선택 화면(시스템 앱)과 기기 연락처 데이터가 필요"),
    ("REQ-SHR", "TC-SHR-101", "기능적합성", "상", "주고받은 내역 또는 행사 장부가 있다",
     ["홈 [다운로드] > 엑셀 파일 > 저장 위치 선택 > 저장", "파일 앱 · 엑셀 앱에서 저장한 파일을 연다"],
     ["[명단] 시트에 이름 · 금액 · 날짜가 앱과 같게 들어 있다", "숨긴 [정보] 시트에 파일 종류 · 형식 버전(1)이 있다"],
     "시스템 파일 저장 화면에서 위치 선택 · 외부 앱(엑셀)으로 내용 확인 필요"),
    ("REQ-SHR", "TC-SHR-102", "호환성", "중", "다른 사람 행사 장부",
     ["행사 요약 > 공유하기 > 텍스트 > 보내기 > 카카오톡 선택 > 전송"],
     ["카카오톡 대화방에 장부 글이 줄바꿈 그대로 전송된다", "마지막 줄에 '경조사 장부 앱으로 정리했어요' + Play 링크"],
     "카카오톡 설치 · 로그인과 실제 대화방 필요"),
    ("REQ-SHR", "TC-SHR-103", "기능적합성", "중", "손님 101명 이상인 다른 사람 행사 장부",
     ["행사 요약 > 공유하기 > 텍스트"],
     ["보낼 글이 100명씩 나뉘어 [1/2] [2/2] 보내기 버튼이 생긴다"],
     "손님 100명 넘는 장부를 만드는 테스트 데이터 기능이 없음(입력에 시간 과다)"),
    ("REQ-PRO", "TC-PRO-101", "기능적합성", "상", "무료 사용자, Play 테스트 계정 로그인, Play에서 설치한 앱",
     ["결제 화면 > ₩4,900에 프로 시작하기 > Play 결제창에서 테스트 카드로 결제"],
     ["결제 후 프로로 바뀌고 사람 무제한 · 내 행사 여러 개 · 상세 통계가 열린다"],
     "Google Play 결제창(외부 화면) · 라이선스 테스트 계정 필요, debug 빌드에서는 결제 불가"),
    ("REQ-PRO", "TC-PRO-102", "기능적합성", "상", "같은 Google 계정으로 이미 프로를 산 기록이 있다, 앱 새로 설치",
     ["설정 > 구매 복원"],
     ["프로 사용 중으로 바뀐다"],
     "실제 구매 이력이 있는 Play 계정 필요"),
    ("REQ-PRO", "TC-PRO-103", "기능적합성", "중", "구매 이력 없음",
     ["설정 > 구매 복원 > 5초 기다림"],
     ["'복원할 구매가 없어요' 안내"],
     "Play 결제 서비스 연결이 필요(debug 빌드 · 에뮬레이터에서 결과가 달라짐)"),
    ("REQ-PRO", "TC-PRO-104", "신뢰성", "중", "결제 대기(pending) 결제 수단 사용",
     ["결제 화면에서 '결제 대기' 테스트 카드로 결제"],
     ["프로로 켜지지 않고, 결제가 끝나면 켜진다"],
     "Play 테스트 결제 수단(대기) 필요"),
    ("REQ-PRO", "TC-PRO-105", "사용성", "중", "무료 사용자, 사람 40~49명",
     ["사람 추가 · 보냈어요 화면을 연다"],
     ["'무료로 n명 더 적을 수 있어요' 주황 안내 + [프로 보기]"],
     "사람 40명 이상(50명 미만) 데이터를 만드는 테스트 기능이 없음(더미데이터는 50명)"),
    ("REQ-SET", "TC-SET-101", "신뢰성", "상", "다른 기기 또는 이전에 만든 백업 파일(.db)이 폰에 있다",
     ["설정 > 백업에서 복원 > 파일 선택 화면에서 백업 파일 고르기 > 확인"],
     ["백업 당시의 사람 · 기록 · 행사가 그대로 돌아온다"],
     "시스템 파일 선택 화면에서 파일을 고르는 동작이 기기 · OS마다 달라 자동화 대상에서 제외"),
    ("REQ-SET", "TC-SET-102", "신뢰성", "중", "자동 백업 파일 7개가 이미 있다",
     ["기록을 바꿔 자동 백업을 8번째로 만든다"],
     ["최근 7개만 남고 가장 오래된 파일이 지워진다"],
     "에뮬레이터에 사용자 파일이 섞여 있어 자동으로 지우는 검증은 수동으로 진행"),
    ("REQ-ONB", "TC-ONB-101", "신뢰성", "상", "앱을 지우기 전 자동 백업 파일이 Download/경조사장부에 있다",
     ["앱 삭제 후 다시 설치", "첫 실행 > 이전 백업을 불러올까요? > 백업 파일 고르기 > 파일 선택"],
     ["이전 데이터가 복원된다"],
     "앱 재설치 · 시스템 파일 선택 화면 필요"),
    ("REQ-NOTI", "TC-NOTI-101", "기능적합성", "상", "알림 권한 허용, 내일 일정(알림 1일 전 오전 9시 → 1시간 뒤로 설정)",
     ["일정을 저장하고 알림 시간까지 기다린다"],
     ["설정한 시간에 '내일 ○○ 결혼식' 알림이 온다"],
     "실제 시간 경과가 필요(정확한 알람 권한 없이 예약 알림을 써서 몇 분 늦을 수 있음)"),
    ("REQ-NOTI", "TC-NOTI-102", "기능적합성", "중", "일정 알림이 와 있다",
     ["알림을 누른다"],
     ["경조사 장부가 열리고 그 일정 상세로 간다"],
     "실제 알림 도착이 필요"),
    ("REQ-NOTI", "TC-NOTI-103", "사용성", "중", "앱 처음 설치(알림 권한 묻지 않음)",
     ["첫 실행 후 홈에 들어간다"],
     ["안드로이드 알림 권한 허용 창이 뜬다. 거절해도 스낵바 없이 넘어간다"],
     "OS 권한 창 · 첫 실행 상태(권한 미결정)를 매번 만들기 어려움 (자동화는 권한을 미리 허용)"),
    ("REQ-NOTI", "TC-NOTI-104", "사용성", "중", "알림 권한 꺼짐",
     ["일정 추가에서 알림 칩([1일 전])을 누른다", "[설정 열기]를 누른다"],
     ["알림 허용 안내가 나오고 안드로이드 앱 알림 설정 화면이 열린다"],
     "안드로이드 설정 앱(시스템) 화면 확인 필요"),
    ("REQ-UPD", "TC-UPD-101", "기능적합성", "상", "Play 내부 테스트로 1.0.2(14) 설치, Play에 더 높은 버전 등록",
     ["앱을 켠다"],
     ["'새 버전이 있어요' [나중에] [업데이트] 창이 뜬다"],
     "Play 스토어에서 설치한 앱에서만 동작(debug · 사이드로드 설치에서는 조용히 넘어감)"),
    ("REQ-UPD", "TC-UPD-102", "기능적합성", "상", "TC-UPD-101 창이 떠 있다",
     ["[업데이트]를 누른다"],
     ["Play 즉시 업데이트 화면이 열리고 끝나면 새 버전으로 다시 켜진다"],
     "Play 스토어 · 실제 업데이트 필요"),
    ("REQ-UPD", "TC-UPD-103", "사용성", "중", "TC-UPD-101 창이 떠 있다",
     ["[나중에]를 누른다", "앱을 닫았다가 다시 켠다"],
     ["다시 켤 때 또 묻는다"],
     "Play 스토어에서 설치한 앱 필요"),
    ("REQ-UPD", "TC-UPD-104", "신뢰성", "상", "이전 버전에서 사람 · 기록 · 행사를 만들어 둠",
     ["Play에서 새 버전으로 업데이트"],
     ["기존 데이터가 그대로 남아 있다(DB 마이그레이션)"],
     "Play 업데이트 경로 필요 (자동화 환경은 debug APK)"),
    ("REQ-NFR", "TC-NFR-101", "사용성", "중", "40~60대 사용자 기준",
     ["모든 화면의 글자 크기 · 버튼 크기 · 색 대비를 본다"],
     ["글자가 넉넉하고 버튼이 커서 누르기 쉽다. 보낸 돈은 코랄, 받은 돈은 파랑"],
     "사람이 눈으로 판단하는 항목"),
    ("REQ-NFR", "TC-NFR-102", "사용성", "중", "안드로이드 설정 > 글꼴 크기 최대",
     ["홈 · 사람 · 행사 · 통계 · 입력 화면을 연다"],
     ["글자가 잘리거나 겹치지 않는다"],
     "화면 깨짐은 눈으로 판단"),
    ("REQ-NFR", "TC-NFR-103", "성능효율성", "중", "더미데이터(사람 50명 · 기록 다수)",
     ["앱을 완전히 닫았다가 켠다", "홈 · 사람 탭 스크롤"],
     ["3초 안에 홈이 뜨고 스크롤이 끊기지 않는다"],
     "성능 측정 도구 · 실제 기기 필요(에뮬레이터 측정값은 기준이 안 됨)"),
    ("REQ-NFR", "TC-NFR-104", "호환성", "중", "Android 10 ~ 15 기기",
     ["주요 시나리오(기록 · 행사 장부 · 공유)를 실행"],
     ["모든 버전에서 같게 동작한다"],
     "자동화 환경은 Android 14 에뮬레이터 1대"),
    ("REQ-NFR", "TC-NFR-105", "이식성", "하", "폴더블 · 태블릿",
     ["화면을 펼치거나 돌린다"],
     ["화면이 깨지지 않는다"],
     "폴더블 · 태블릿 기기 필요"),
    ("REQ-NFR", "TC-NFR-106", "보안성", "중", "앱 설치",
     ["앱 권한 목록 확인", "네트워크 사용 확인"],
     ["서버로 개인 데이터를 보내지 않는다. 데이터는 기기에만 저장"],
     "권한 · 네트워크 점검은 별도 보안 점검으로 진행"),
]


# ---------------------------------------------------------------------------
def parse_features():
    """feature 파일에서 (요구사항, TC, 시나리오 이름, 사전조건, 절차, 예상 결과, 태그)를 뽑는다"""
    cases = []
    for path in sorted(glob.glob(os.path.join(BASE_DIR, "features", "*.feature"))):
        name = os.path.splitext(os.path.basename(path))[0]
        req = FEATURE_TO_REQ[name]
        background, tags, current = [], [], None
        in_background = False
        for raw in open(path, encoding="utf-8"):
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith("Feature:"):
                continue
            if line.startswith("@"):
                tags = line.split()
                continue
            if line.startswith("Background:"):
                in_background = True
                continue
            if line.startswith("Scenario"):
                in_background = False
                tc = next((t[1:] for t in tags if t.startswith("@TC-")), None)
                current = {"req": req, "tc": tc, "title": line.split(":", 1)[1].strip(),
                           "tags": [t[1:] for t in tags], "steps": [],
                           "background": list(background)}
                cases.append(current)
                tags = []
                continue
            m = re.match(r"(Given|When|Then|And|But)\s+(.*)", line)
            if not m:
                continue
            if in_background:
                background.append(m.groups())
            elif current is not None:
                current["steps"].append(m.groups())
    rows = []
    for c in cases:
        pre = [f"테스트용 debug APK 설치 · 앱 데이터 초기화 · 알림 권한 {'꺼짐' if 'no_notification' in c['tags'] else '허용'}"]
        kind = None
        for _kw, text in c["background"]:
            pre.append(text)
        proc, exp = [], []
        for kw, text in c["steps"]:
            if kw in ("Given", "When", "Then"):
                kind = kw
            if kind == "Given":
                pre.append(text)
            elif kind == "When":
                proc.append(text)
            else:
                exp.append((len(proc), text))
        rows.append(dict(req=c["req"], tc=c["tc"], title=c["title"], pre=pre, proc=proc, exp=exp,
                         tags=c["tags"]))
    return rows


def fmt_pre(pre):
    return "\n".join(f"- {p}" for p in pre)


def fmt_proc(title, proc):
    lines = [f"[{title}]"] + [f"{i}. {p}" for i, p in enumerate(proc, 1)]
    return "\n".join(lines)


def fmt_exp(exp):
    out = []
    for step_no, text in exp:
        prefix = f"({step_no}단계 후) " if step_no else ""
        out.append(f"- {prefix}{text}")
    return "\n".join(out)


def previous_values(path):
    """이미 있는 엑셀에서 사람이 적은 실제 결과 · 비고를 가져온다"""
    if not os.path.exists(path):
        return {}
    wb = load_workbook(path)
    if TC_SHEET not in wb.sheetnames:
        return {}
    ws = wb[TC_SHEET]
    keep = {}
    for row in ws.iter_rows(min_row=HEADER_ROW + 1, values_only=True):
        if row[1]:
            keep[row[1]] = (row[7], row[8])
    return keep


# ---------------------------------------------------------------------------
HEADER_ROW = 4
COLUMNS = [  # (제목, 너비)
    ("요구사항ID", 12), ("테스트케이스ID", 15), ("품질지표", 11), ("중요도", 8), ("사전조건", 34),
    ("테스트케이스 및 절차", 56), ("예상 결과", 46), ("실제 결과", 10), ("비고", 36), ("자동화 테스트 가능 여부", 12),
]
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
SUB_FILL = PatternFill("solid", fgColor="DDEBF7")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")


def font(**kw):
    return Font(name=FONT, **kw)


def build(path):
    keep = previous_values(path)
    auto_rows = parse_features()

    rows = []
    for r in auto_rows:
        quality, prio = OVERRIDES.get(r["tc"], AREA_DEFAULT.get(r["req"], ("기능적합성", "중")))
        rows.append([r["req"], r["tc"], quality, prio, fmt_pre(r["pre"]), fmt_proc(r["title"], r["proc"]),
                     fmt_exp(r["exp"]), "N/T", NOTES.get(r["tc"], ""), "가능"])
    for req, tc, quality, prio, pre, proc, exp, reason in MANUAL_CASES:
        rows.append([req, tc, quality, prio, f"- {pre}",
                     "\n".join(f"{i}. {p}" for i, p in enumerate(proc, 1)),
                     "\n".join(f"- {e}" for e in exp), "N/T", f"[자동화 불가] {reason}", "불가"])
    order = {r[0]: i for i, r in enumerate(REQUIREMENTS)}
    rows.sort(key=lambda r: (order[r[0]], r[1]))
    for r in rows:
        if r[1] in keep:
            result, _note = keep[r[1]]
            if result in RESULTS:
                r[7] = result

    wb = Workbook()
    dash = wb.active
    dash.title = DASH_SHEET
    req_ws = wb.create_sheet(REQ_SHEET)
    tc_ws = wb.create_sheet(TC_SHEET)

    write_tc_sheet(tc_ws, rows)
    write_req_sheet(req_ws)
    write_dashboard(dash, len(rows))

    os.makedirs(os.path.dirname(path), exist_ok=True)
    wb.save(path)
    print(f"저장: {path}  (자동화 가능 {sum(r[9] == '가능' for r in rows)} · 불가 {sum(r[9] == '불가' for r in rows)} · 전체 {len(rows)})")


def write_tc_sheet(ws, rows):
    ws["A1"] = "경조사 장부 (Android) 테스트케이스"
    ws["A1"].font = font(size=16, bold=True)
    ws["A2"] = ("입력 안내: 노란 칸 '실제 결과'(H열)만 고르면 대시보드가 바로 바뀝니다 (Pass / Fail / Block / N/T). "
                "자동화 실행 후 tools/update_tc_result.py 가 자동화 가능 케이스의 결과를 채웁니다.")
    ws["A2"].font = font(size=10, color="595959")
    ws.merge_cells("A2:J2")
    for i, (title, width) in enumerate(COLUMNS, 1):
        c = ws.cell(row=HEADER_ROW, column=i, value=title)
        c.font = font(bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[HEADER_ROW].height = 30
    for r_i, row in enumerate(rows, HEADER_ROW + 1):
        for c_i, value in enumerate(row, 1):
            c = ws.cell(row=r_i, column=c_i, value=value)
            c.font = font(size=10)
            c.border = BORDER
            center = c_i in (1, 2, 3, 4, 8, 10)
            c.alignment = Alignment(horizontal="center" if center else "left", vertical="top" if not center else "center",
                                    wrap_text=True)
        ws.cell(row=r_i, column=8).fill = INPUT_FILL
        lines = max(str(row[4]).count("\n"), str(row[5]).count("\n"), str(row[6]).count("\n")) + 1
        ws.row_dimensions[r_i].height = max(30, 15 * lines)
    last = HEADER_ROW + len(rows)
    dv = DataValidation(type="list", formula1='"Pass,Fail,Block,N/T"', allow_blank=False)
    dv.error = "Pass / Fail / Block / N/T 중에서 골라 주세요"
    ws.add_data_validation(dv)
    dv.add(f"H{HEADER_ROW + 1}:H{last}")
    dv2 = DataValidation(type="list", formula1='"가능,불가"')
    ws.add_data_validation(dv2)
    dv2.add(f"J{HEADER_ROW + 1}:J{last}")
    dv3 = DataValidation(type="list", formula1='"상,중,하"')
    ws.add_data_validation(dv3)
    dv3.add(f"D{HEADER_ROW + 1}:D{last}")
    for value, color in (("Pass", "C6EFCE"), ("Fail", "FFC7CE"), ("Block", "FFEB9C")):
        ws.conditional_formatting.add(f"H{HEADER_ROW + 1}:H{last}",
                                      CellIsRule(operator="equal", formula=[f'"{value}"'],
                                                 fill=PatternFill("solid", fgColor=color)))
    ws.conditional_formatting.add(f"J{HEADER_ROW + 1}:J{last}",
                                  CellIsRule(operator="equal", formula=['"불가"'], font=Font(name=FONT, color="9C0006")))
    ws.freeze_panes = ws.cell(row=HEADER_ROW + 1, column=3)
    ws.auto_filter.ref = f"A{HEADER_ROW}:J{last}"


def write_req_sheet(ws):
    ws["A1"] = "요구사항 목록"
    ws["A1"].font = font(size=16, bold=True)
    heads = [("요구사항ID", 12), ("영역", 14), ("요구사항 설명", 80), ("자동화 시나리오 파일", 26), ("TC 수", 8)]
    for i, (h, w) in enumerate(heads, 1):
        c = ws.cell(row=3, column=i, value=h)
        c.font = font(bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = w
    for r, (rid, area, desc, feature) in enumerate(REQUIREMENTS, 4):
        values = [rid, area, desc, f"features/{feature}.feature" if feature else "(수동)",
                  f"=COUNTIF('{TC_SHEET}'!$A:$A,A{r})"]
        for c_i, v in enumerate(values, 1):
            c = ws.cell(row=r, column=c_i, value=v)
            c.font = font(size=10)
            c.border = BORDER
            c.alignment = Alignment(vertical="center", wrap_text=True, horizontal="center" if c_i in (1, 5) else "left")
    ws.freeze_panes = "A4"


def write_dashboard(ws, total_rows):
    tc = f"'{TC_SHEET}'"
    first, last = HEADER_ROW + 1, HEADER_ROW + total_rows
    col = lambda letter: f"{tc}!${letter}${first}:${letter}${last}"  # noqa: E731
    A, C, D, H, J = col("A"), col("C"), col("D"), col("H"), col("J")

    ws.sheet_view.showGridLines = False
    for letter, w in zip("ABCDEFGHIJKL", (2, 16, 13, 11, 11, 11, 11, 11, 11, 12, 12, 2)):
        ws.column_dimensions[letter].width = w
    ws["B2"] = "경조사 장부 (Android) 테스트 현황"
    ws["B2"].font = font(size=18, bold=True, color="1F4E78")
    ws["B3"] = ("테스트케이스 시트의 '실제 결과'를 바꾸면 이 화면의 숫자가 바로 바뀝니다. "
                "진행률 = (Pass+Fail+Block)/전체, Pass율 = Pass/(Pass+Fail+Block)")
    ws["B3"].font = font(size=10, color="595959")
    ws["B4"] = "마지막 자동화 실행:"
    ws["B4"].font = font(size=10, color="595959")
    ws["D4"] = "(아직 없음)"
    ws["D4"].font = font(size=10, color="595959")

    # KPI 카드
    kpis = [
        ("전체 TC", f'=COUNTIF({J},"가능")+COUNTIF({J},"불가")', "0"),
        ("Pass", f'=COUNTIF({H},"Pass")', "0"),
        ("Fail", f'=COUNTIF({H},"Fail")', "0"),
        ("Block", f'=COUNTIF({H},"Block")', "0"),
        ("N/T", f'=COUNTIF({H},"N/T")', "0"),
        ("진행률", "=IF(C7=0,0,(D7+E7+F7)/C7)", "0.0%"),
        ("Pass율", "=IF((D7+E7+F7)=0,0,D7/(D7+E7+F7))", "0.0%"),
        ("자동화율", f'=IF(C7=0,0,COUNTIF({J},"가능")/C7)', "0.0%"),
    ]
    colors = ["1F4E78", "548235", "C00000", "BF8F00", "7F7F7F", "2F5597", "548235", "7030A0"]
    for i, ((label, formula, fmt), color) in enumerate(zip(kpis, colors)):
        c_head = ws.cell(row=6, column=3 + i, value=label)
        c_head.font = font(size=10, bold=True, color="FFFFFF")
        c_head.fill = PatternFill("solid", fgColor=color)
        c_head.alignment = Alignment(horizontal="center", vertical="center")
        c_val = ws.cell(row=7, column=3 + i, value=formula)
        c_val.font = font(size=16, bold=True, color=color)
        c_val.number_format = fmt
        c_val.alignment = Alignment(horizontal="center", vertical="center")
        c_val.border = BORDER
    ws["B6"] = "전체 현황"
    ws["B6"].font = font(bold=True)
    ws.row_dimensions[7].height = 34

    # 영역별
    start = 10
    heads = ["영역", "요구사항ID", "전체", "자동화 가능", "Pass", "Fail", "Block", "N/T", "진행률", "Pass율"]
    ws.cell(row=start - 1, column=2, value="영역별 현황").font = font(bold=True)
    for i, h in enumerate(heads):
        c = ws.cell(row=start, column=2 + i, value=h)
        c.font = font(size=10, bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    for k, (rid, area, _, _) in enumerate(REQUIREMENTS):
        r = start + 1 + k
        values = [area, rid,
                  f"=COUNTIF({A},C{r})",
                  f'=COUNTIFS({A},C{r},{J},"가능")',
                  f'=COUNTIFS({A},C{r},{H},"Pass")',
                  f'=COUNTIFS({A},C{r},{H},"Fail")',
                  f'=COUNTIFS({A},C{r},{H},"Block")',
                  f'=COUNTIFS({A},C{r},{H},"N/T")',
                  f"=IF(D{r}=0,0,(F{r}+G{r}+H{r})/D{r})",
                  f"=IF((F{r}+G{r}+H{r})=0,0,F{r}/(F{r}+G{r}+H{r}))"]
        for i, v in enumerate(values):
            c = ws.cell(row=r, column=2 + i, value=v)
            c.font = font(size=10)
            c.border = BORDER
            c.alignment = Alignment(horizontal="left" if i == 0 else "center", vertical="center")
            if i >= 8:
                c.number_format = "0.0%"
    total_r = start + 1 + len(REQUIREMENTS)
    ws.cell(row=total_r, column=2, value="합계")
    ws.cell(row=total_r, column=3, value="")
    for i, letter in enumerate("DEFGHI"):
        ws.cell(row=total_r, column=4 + i, value=f"=SUM({letter}{start + 1}:{letter}{total_r - 1})")
    ws.cell(row=total_r, column=10, value=f"=IF(D{total_r}=0,0,(F{total_r}+G{total_r}+H{total_r})/D{total_r})")
    ws.cell(row=total_r, column=11,
            value=f"=IF((F{total_r}+G{total_r}+H{total_r})=0,0,F{total_r}/(F{total_r}+G{total_r}+H{total_r}))")
    for i in range(10):
        c = ws.cell(row=total_r, column=2 + i)
        c.font = font(size=10, bold=True)
        c.fill = SUB_FILL
        c.border = BORDER
        c.alignment = Alignment(horizontal="left" if i == 0 else "center")
        if i >= 8:
            c.number_format = "0.0%"

    # 중요도별 · 자동화 가능 여부별 · 품질지표별
    r0 = total_r + 3
    small_tables = [
        ("중요도별", "중요도", ["상", "중", "하"], D),
        ("자동화 테스트 가능 여부별", "가능 여부", ["가능", "불가"], J),
        ("품질지표별 (ISO/IEC 25010)", "품질지표", QUALITY, C),
    ]
    for title, label, keys, rng in small_tables:
        ws.cell(row=r0 - 1, column=2, value=title).font = font(bold=True)
        for i, h in enumerate([label, "전체", "Pass", "Fail", "Block", "N/T", "Pass율"]):
            c = ws.cell(row=r0, column=2 + i, value=h)
            c.font = font(size=10, bold=True, color="FFFFFF")
            c.fill = HEAD_FILL
            c.alignment = Alignment(horizontal="center")
            c.border = BORDER
        for k, key in enumerate(keys):
            r = r0 + 1 + k
            vals = [key, f"=COUNTIF({rng},B{r})",
                    f'=COUNTIFS({rng},B{r},{H},"Pass")', f'=COUNTIFS({rng},B{r},{H},"Fail")',
                    f'=COUNTIFS({rng},B{r},{H},"Block")', f'=COUNTIFS({rng},B{r},{H},"N/T")',
                    f"=IF((D{r}+E{r}+F{r})=0,0,D{r}/(D{r}+E{r}+F{r}))"]
            for i, v in enumerate(vals):
                c = ws.cell(row=r, column=2 + i, value=v)
                c.font = font(size=10)
                c.border = BORDER
                c.alignment = Alignment(horizontal="left" if i == 0 else "center")
                if i == 6:
                    c.number_format = "0.0%"
        r0 += len(keys) + 4

    # 영역별 결과 막대그래프
    chart = BarChart()
    chart.type = "bar"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "영역별 결과"
    chart.roundedCorners = False
    data = Reference(ws, min_col=6, max_col=9, min_row=start, max_row=start + len(REQUIREMENTS))
    cats = Reference(ws, min_col=2, min_row=start + 1, max_row=start + len(REQUIREMENTS))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    for s, color in zip(chart.series, ("70AD47", "C00000", "FFC000", "BFBFBF")):
        s.graphicalProperties.solidFill = color
        s.graphicalProperties.line.solidFill = color
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.legend.position = "b"
    chart.legend.overlay = False
    chart.title.overlay = False
    chart.height = 11
    chart.width = 16
    ws.add_chart(chart, f"M{start}")


if __name__ == "__main__":
    build(config.TESTCASE_XLSX)
