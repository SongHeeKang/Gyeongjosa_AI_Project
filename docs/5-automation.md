# 5단계 · UI 자동화 — 테스트케이스로 Appium 자동화 환경 만들기

> **도구**: VS Code + Claude Code · Python · Appium 2 (UiAutomator2) · Selenium · behave(BDD, 한국어 Gherkin) · Allure Report · Android Emulator
> **기간**: 2026-12-16 ~ 12-17
> **결과물**: 시나리오 127개 · 전체 실행 약 26~28분 · **Pass 125 · Fail 2(앱 결함)** · [📊 Allure 리포트](https://songheekang.github.io/Gyeongjosa_AI_Project/allure-report/)

[← 4단계 테스트케이스](4-testcases.md) · [전체 과정](../README.md) · [6단계 CI/CD →](6-ci-cd.md)

---

## 요청

4단계와 같은 요청(2026-12-16)으로 시작했습니다. 테스트케이스를 먼저 만들고, 그 케이스를 그대로 자동화하도록 했습니다.

> (…) python+selenium+appium+behave+allure report 로 자동화를 구축할꺼야. 일단 자동화는 안드로이드만 만들꺼고 테스트케이스를 먼저 생성해야 할 것 같아. (…) 테스트 케이스 생성 후에 자동화 생성해줘.

이어서 실행 환경을 다듬었습니다(2026-12-17).

> appium 서버를 따로 띄우고 자동화도 띄워야하잖아. 너무 번거로워. 하나의 명령어로 appium서버까지 다 띄울수 있게 해주고 자동화 수행이 완료되거나 멈추면 appium 서버를 종료하게 진행해줘.

- 직접 만들었던 웹 자동화 프로젝트(Python_Auto_WEB_Naver)의 폴더 구조와 한국어 step 문장 스타일을 Claude가 참고해 같은 방식으로 맞췄습니다.
- 앱 개발 단계(11-11)에 미리 달아 둔 `TestId` 식별자 덕분에, 화면 글자가 바뀌어도 깨지지 않는 locator를 쓸 수 있었습니다.

---

## 테스트 설계

```mermaid
flowchart LR
    R[요구사항<br/>16개 영역] --> TC[테스트케이스 엑셀<br/>153개]
    TC --> F[behave 시나리오<br/>*.feature · 한국어]
    F --> S[Step 정의<br/>공통 문장 재사용]
    S --> P[Page Object<br/>화면별 동작]
    P --> A[Appium<br/>UiAutomator2]
    A --> E[Android 에뮬레이터<br/>경조사 장부 앱]
    E --> RES[결과]
    RES --> X[엑셀 '실제 결과' 자동 반영]
    RES --> AL[Allure 리포트]
```

**시나리오 예시** ([features/record.feature](../features/record.feature)) — 테스트케이스 ID가 태그로 붙어, 결과가 엑셀의 같은 행에 들어갑니다.

```gherkin
@TC-REC-003
Scenario: 새 사람을 추가하며 보낸 기록을 남기면 사람 탭에 그 사람이 생긴다
  When "김철수"에게 50,000원을 보낸 기록을 남긴다
  And 사람 탭으로 간다
  Then [people_item_김철수]에 "보냄 50,000원"이 보인다
```

- **locator 전략**: 앱의 `TestId('btn_record')` → Android `resource-id`. 화면 글자가 바뀌어도 테스트가 깨지지 않게 했고, 시나리오에서는 `[기록하기 버튼]`처럼 한글 이름으로 씁니다 ([PageElements.py](../pages/PageElements.py)).
- **독립성**: 시나리오마다 앱 데이터(DB · 설정 · 파일 · 권한)를 지우고 시작합니다 ([adb.clear_app](../utilities/adb.py)). 첫 실행 가이드 · 도움말은 설정값을 미리 심어 건너뜁니다 ([app_state.py](../utilities/app_state.py)).
- **재사용 문장**: `[이름]을 누른다` · `[이름]에 "값"을 입력한다` · `"문구" 문구가 보인다` 등 공통 step으로 시나리오 127개를 작성했습니다.
- **수동 케이스**: 알림 도착 · Play 업데이트 · 실제 결제처럼 에뮬레이터로 확인할 수 없는 26개는 '자동화 불가'로 분리해 엑셀에서 관리합니다.

### 영역별 테스트케이스 (153개) — [전체 보기](TESTCASES.md)

| 요구사항 | 영역 | 범위 | 시나리오 파일 | TC | 자동화 | Pass | Fail | N/T |
|---|---|---|---|---:|---:|---:|---:|---:|
| [REQ-ONB](TESTCASES.md#req-onb) | 첫 실행 | 첫 실행 가이드(4장) · 건너뛰기 · 이전 백업 불러오기 묻기 | [onboarding.feature](../features/onboarding.feature) | 7 | 6 | 6 | 0 | 1 |
| [REQ-HOME](TESTCASES.md#req-home) | 홈 | 요약 카드(기간 선택) · 일정 달력(주간/월) · 다가오는 일정 · 최근 6개월 · 최근 기록 · 섹션 접기 | [home.feature](../features/home.feature) | 15 | 15 | 15 | 0 | 0 |
| [REQ-REC](TESTCASES.md#req-rec) | 기록하기 | 연필 버튼 메뉴 · 보낸/받은 돈 기록 입력 · 수정 · 삭제 | [record.feature](../features/record.feature) | 10 | 10 | 9 | 1 | 0 |
| [REQ-PPL](TESTCASES.md#req-ppl) | 사람 | 사람 목록 · 검색 · 관계 필터 · 추가 · 수정 · 삭제 · 무료 인원 안내 | [people.feature](../features/people.feature) | 12 | 11 | 10 | 1 | 1 |
| [REQ-SCH](TESTCASES.md#req-sch) | 일정 | 남의 행사 일정 추가 · 알림 설정 · 일정 상세 · 수정 · 삭제 · 빠른 연속 입력 | [schedule.feature](../features/schedule.feature) | 10 | 10 | 10 | 0 | 0 |
| [REQ-EVT](TESTCASES.md#req-evt) | 행사 | 행사 만들기(내 행사/다른 사람 행사) · 행사 탭 · 내 행사 한도 · 행사 수정 · 삭제 | [event.feature](../features/event.feature) | 13 | 13 | 13 | 0 | 0 |
| [REQ-LED](TESTCASES.md#req-led) | 행사 장부 | 행사 장부 작성(손님 · 금액 · 식권 · 계좌) · 되돌리기 · 항목 수정/삭제 · 받기 끝내기 · 내 행사로 바꾸기 | [ledger.feature](../features/ledger.feature) | 12 | 12 | 12 | 0 | 0 |
| [REQ-SHR](TESTCASES.md#req-shr) | 공유·다운로드 | 홈 · 행사 상세의 엑셀/텍스트 공유 · 폰에 저장 · 장부 보내기(복사/보내기) | [share.feature](../features/share.feature) | 14 | 11 | 11 | 0 | 3 |
| [REQ-STAT](TESTCASES.md#req-stat) | 통계 | 요약 · 월별 그래프 · 관계별/연도별 통계(프로) | [stats.feature](../features/stats.feature) | 6 | 6 | 6 | 0 | 0 |
| [REQ-PRO](TESTCASES.md#req-pro) | 프로·결제 | 결제 화면 · 무료 한도(사람 50명 · 내 행사 1개) · 구매/복원 | [pro.feature](../features/pro.feature) | 11 | 6 | 6 | 0 | 5 |
| [REQ-SET](TESTCASES.md#req-set) | 설정·백업 | 백업 파일 · 복원 · 자동 백업 · 알림 상태 · 사용 방법 · 문의 · 개인정보처리방침 · 라이선스 · 버전 | [settings.feature](../features/settings.feature) | 13 | 11 | 11 | 0 | 2 |
| [REQ-NAV](TESTCASES.md#req-nav) | 화면 이동 | 하단 탭 · 뒤로 가기 · 종료 확인 · 작성 중 나가기 확인 | [navigation.feature](../features/navigation.feature) | 8 | 8 | 8 | 0 | 0 |
| [REQ-HELP](TESTCASES.md#req-help) | 도움말 | 화면별 도움말 자동 표시(한 번) · 연필 버튼 > 도움말 · 처음부터 다시 보기 | [help.feature](../features/help.feature) | 4 | 4 | 4 | 0 | 0 |
| [REQ-NOTI](TESTCASES.md#req-noti) | 알림 | 일정 알림 예약 · 알림 권한 안내 | (수동) | 4 | 0 | 0 | 0 | 4 |
| [REQ-UPD](TESTCASES.md#req-upd) | 앱 업데이트 | 앱 실행 시 Play 새 버전 확인 · 업데이트 묻기 | (수동) | 4 | 0 | 0 | 0 | 4 |
| [REQ-NFR](TESTCASES.md#req-nfr) | 비기능 | 데이터 유지(신뢰성) · 사용성 · 성능 · 호환성 | [reliability.feature](../features/reliability.feature) | 10 | 4 | 4 | 0 | 6 |

엑셀 원본: [testcases/경조사장부_테스트케이스.xlsx](../testcases/경조사장부_테스트케이스.xlsx) — 대시보드(진행률 · Pass율 · 자동화율 · 영역별 그래프) · 요구사항 · 테스트케이스 시트

---

## 테스트 결과 (Allure Report)

**[👉 Allure 리포트 열기](https://songheekang.github.io/Gyeongjosa_AI_Project/allure-report/)** — 시나리오별 단계 · 실패 화면 스크린샷 · 소요 시간을 볼 수 있습니다.
(저장소에서 바로 받으려면 [docs/allure-report.html](allure-report.html) — 파일 하나로 된 리포트, 내려받아 브라우저로 열기)

| Overview | Behaviors (영역별) |
|---|---|
| ![Allure Overview](images/allure-overview.png) | ![Allure Behaviors](images/allure-behaviors.png) |
| **Graphs** | **Timeline** |
| ![Allure Graphs](images/allure-graphs.png) | ![Allure Timeline](images/allure-timeline.png) |

**실패한 시나리오** — 모두 자동화가 찾아낸 앱 결함입니다([아래](#자동화로-발견한-앱-결함)).

| TC | 시나리오 | 실패한 단계 |
|---|---|---|
| TC-PPL-003 | 이름 없이 저장하면 이름을 입력하라는 안내가 나온다 | Then "이름을 입력해 주세요." 문구가 바로 보인다 |
| TC-REC-006 | 금액 없이 저장하면 금액을 입력하라는 안내가 나온다 | Then "금액을 입력해 주세요." 문구가 바로 보인다 |

---

## 자동화로 발견한 앱 결함

| TC | 내용 | 상태 |
|---|---|---|
| TC-REC-006 | 내역 추가 창에서 금액 없이 [저장] → '금액을 입력해 주세요.' 안내가 창 뒤에 가려 보이지 않음 (저장은 막힘) | 앱 수정 필요 (`@known_defect`) |
| TC-PPL-003 | 사람 추가 창에서 이름 없이 [저장] → '이름을 입력해 주세요.' 안내가 창 뒤에 가려 보이지 않음 (저장은 막힘) | 앱 수정 필요 (`@known_defect`) |

---

## 문제 해결 기록

자동화를 만들고 돌리며 부딪힌 문제입니다. (숫자는 실제 측정값, CI 관련 문제는 [6단계](6-ci-cd.md#문제-해결-기록))

| 문제 | 원인 | 해결 |
|---|---|---|
| 자동화를 돌리면 **맥 저장 공간이 120GB 가까이 줄어듦** | 에뮬레이터 데이터 파티션이 128GB · RAM 12GB(맥 16GB)로 잡혀 있었음. 기기 데이터 파일(qcow2)은 기기 안에서 지워도 줄지 않음 | 데이터 파티션 16GB · RAM 4GB로 줄이고 초기화 → 디스크 파일 **17GB → 0.96GB** |
| 실행 **중에** 쓰는 임시 공간이 큼 (시나리오별 실시간 측정) | `pm clear`가 Flutter 디버그 빌드의 `flutter_assets`(약 105MB)까지 지워, 시나리오마다 앱이 이를 다시 풀어 씀 | `adb.clear_app()`: `flutter_assets`만 남기고 앱 데이터 · 외부 폴더 · 권한을 초기화 (공유 시트가 남지 않게 HOME · 관련 앱 종료 포함). 127개 시나리오 전체 실행 기준 임시 디스크 최대 **1,331MB → 851MB (−36%)**, 끝나면 0MB · 기본 디스크는 바이트 단위로 그대로 · 결과는 125 통과 / 2 알려진 결함으로 같음 |
| Appium 서버 · 자동화를 따로 띄워야 해서 번거로움 | — | `allure-behave-run.sh`가 에뮬레이터 · Appium을 필요할 때 켜고, 끝나거나 Ctrl+C로 멈추면 직접 켠 것만 끔 |
| 화면을 넘기면 키보드에 글자가 입력됨 | Gboard 위에서 스와이프 | 실행 중에는 빈 키보드(`io.appium.settings/.EmptyIME`)로 바꾸고 끝나면 되돌림 |
| Flutter 버튼 위치를 옛 자리로 알려 줌 | 위쪽 내용이 바뀌면 접근성 정보 갱신이 늦음 | `BasePage.wait_label()`이 글자를 확인하고 필요하면 살짝 스크롤해 다시 읽음 |

---

## 구조 · 실행 방법

```
├── features/          # behave 시나리오 (*.feature) · steps · environment.py(시나리오마다 초기화 · 실패 스크린샷)
├── pages/             # Page Object (화면별 동작) · PageElements.py (TestId · 한글 이름 표)
├── base/BasePage.py   # 공통 동작: 찾기 · 기다리기 · 스크롤 · 누르기 · 입력 · 확인
├── utilities/         # adb 도구 · 로거 · 앱 설정값 심기
├── tools/             # 테스트케이스 엑셀 만들기 · 결과 반영 · Markdown 내보내기
├── testcases/         # 테스트케이스 엑셀
├── Jenkinsfile        # CI 파이프라인
├── jenkins/           # Jenkins(Docker) · Configuration as Code · 맥 에이전트 스크립트
├── docs/              # 테스트케이스 문서 · 스크린샷 · 영상 · Allure 리포트(단일 파일) · 실행 가이드
└── *.sh               # 실행 스크립트 (에뮬레이터 · Appium · 자동화 · 리포트)
```

```bash
./allure-generate.sh                         # 로컬: 에뮬레이터 · Appium 켜기 → 전체 실행 → 끄기 → 리포트 → 엑셀 반영
./allure-behave-run.sh --tags=@TC-REC-003    # 케이스 하나만
cd jenkins && ./setup.sh                     # Jenkins(Docker) 설치 · 에이전트 연결 → http://localhost:8090
```

설치 · 환경 · 자세한 사용법: **[docs/GUIDE.md](GUIDE.md)**

---

[← 4단계 테스트케이스](4-testcases.md) · [전체 과정](../README.md) · [6단계 CI/CD →](6-ci-cd.md)
