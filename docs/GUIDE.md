# 실행 가이드 (설치 · 실행 · 구조)

Python + Appium(UiAutomator2) + Selenium + behave + Allure Report로 만든 경조사 장부 앱(소스는 비공개 저장소)의 자동화 테스트입니다. 전체 진행 과정은 [README](../README.md)를 보세요.
테스트케이스는 엑셀(`testcases/경조사장부_테스트케이스.xlsx`)로 관리하고, 첫 시트는 전체 현황 대시보드입니다.

## 폴더 구조

```
gyeongjosa-autotest/
├── base/BasePage.py          # 공통 동작: 찾기 · 기다리기 · 스크롤 · 누르기 · 입력 · 확인 · 스크린샷
├── pages/                    # 화면별 Page Object
│   ├── PageElements.py       #   앱의 TestId(resource-id) 모음 + 시나리오에서 쓰는 한글 이름 → 위치 표
│   ├── StartPage.py          #   앱 켜기 · 첫 실행 가이드 · 홈 열기(가이드/도움말 본 상태로)
│   ├── HomePage.py  RecordPage.py  PeoplePage.py  SchedulePage.py
│   ├── EventPage.py  LedgerPage.py  SettingsPage.py
├── features/                 # behave 시나리오 (*.feature, 시나리오마다 @TC-xxx 태그)
│   ├── environment.py        #   드라이버 시작/종료 · 시나리오마다 앱 데이터 초기화 · 실패 스크린샷 · 결과 json
│   └── steps/                #   commonSteps(공통) · dataSteps(데이터 만들기 · 화면 이동) · homeSteps(날짜 계산)
├── config/config.py          # Appium 주소 · 기기 · 앱 패키지 · 대기 시간 · 경로
├── utilities/                # CustomLogger(로그 · Allure 단계) · adb(앱 초기화 · 권한 · 파일) · app_state(설정값 심기)
├── tools/
│   ├── make_testcases.py     # 시나리오 → 테스트케이스 엑셀 만들기 (+ 자동화 불가 케이스)
│   └── update_tc_result.py   # 자동화 결과 → 엑셀 '실제 결과' 채우기
├── testcases/경조사장부_테스트케이스.xlsx
├── allure-behave-run.sh      # 에뮬레이터 · Appium 켜기 → 자동화 실행 (Allure 결과 저장) → 끄기
├── allure-generate.sh        # 실행 → 리포트 생성 → 엑셀 반영 → 리포트 열기
├── install_app.sh            # 앱 debug APK 빌드 · 설치
├── start_appium.sh           # Appium 서버만 따로 실행 (선택)
├── Jenkinsfile               # Jenkins 파이프라인
├── jenkins/                  # Jenkins(도커) · 맥 에이전트 설정 · 실행 스크립트
└── start_emulator.sh         # 에뮬레이터 실행 (읽기 전용 · RAM 4GB, --keep 변경 저장, --wipe 기기 초기화)
```

## 처음 한 번 준비

| 항목 | 버전 / 명령 |
|---|---|
| Node.js · Appium | `npm i -g appium@2.5.4` |
| UiAutomator2 드라이버 | `appium driver install uiautomator2@3.10.0` (4.x는 Appium 3 필요) |
| Python 패키지 | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` |
| Allure CLI | `brew install allure` |
| Android SDK · 에뮬레이터 | Android 14 에뮬레이터 (개발 때는 AVD `TDevice`, 1440×3120) |
| 테스트 대상 앱 | `./install_app.sh` → `../gyeongjosa-book` 을 debug APK로 빌드해 설치 |

> 자동화는 **debug APK**를 씁니다. 설정 화면의 '테스트 전용' 메뉴(isPro 켜기 · 더미데이터 · 샘플 데이터)가 debug 빌드에만 있기 때문입니다.
> APK가 설치되어 있지 않으면 첫 실행 때 `config.APK_PATH`의 APK를 자동으로 설치합니다.

## 실행

```bash
./allure-generate.sh                    # 명령 하나로: 에뮬레이터 · Appium 켜기 → 전체 실행 → Appium 끄기 → 리포트 → 엑셀 반영 → 리포트 열기

./allure-behave-run.sh features/home.feature        # 파일 하나만 (리포트 없이 실행만)
./allure-behave-run.sh --tags=@TC-REC-003           # 케이스 하나만
./allure-behave-run.sh --tags=-slow                 # 오래 걸리는 시나리오(더미데이터 50명) 빼고
```

- 에뮬레이터 · Appium 서버가 꺼져 있으면 스크립트가 직접 켜고, **자동화가 끝나거나 Ctrl + C로 멈추면 직접 켠 것만 끕니다**. 이미 켜 둔 에뮬레이터 · Appium(`./start_emulator.sh`, `./start_appium.sh`, Android Studio)은 그대로 둡니다.
- 중간에 멈추면(Ctrl + C) 리포트를 만들지 않습니다. 실패한 시나리오가 있어도 끝까지 돌았으면 리포트를 만듭니다.
- 로그: Appium `logs/appium.log`, 에뮬레이터 `logs/emulator.log`.

- 기기를 바꾸려면 `DEVICE_NAME=emulator-5556 ./allure-generate.sh` 처럼 환경 변수로 넘깁니다.
- 결과: Allure 리포트 `allure-report/`, 실패 스크린샷 `reports/screenshots/`, 시나리오별 결과 `test_result.json`, 로그 `logs/automation.log`.
- 전체 실행은 에뮬레이터 기준 약 30분 걸립니다(시나리오마다 앱 데이터를 지우고 새로 시작).

## Jenkins (CI)

Jenkins 본체는 **Docker**로 띄우고, 테스트는 이 **맥을 에이전트(`mac-android`)로 연결**해서 돌립니다.
안드로이드 에뮬레이터는 맥의 Docker(리눅스 VM) 안에서 돌릴 수 없기 때문입니다.

```
[Docker] Jenkins controller  ──(WebSocket)──  [맥] 에이전트 mac-android
  http://localhost:8090                          └ 이 프로젝트 폴더에서 ./allure-behave-run.sh
  Job · 빌드 기록 · Allure 리포트                     (에뮬레이터 · Appium 켜기 → 실행 → 끄기)
```

```bash
cd jenkins
./setup.sh          # 처음 설치 · 다시 실행(설정 반영). Jenkins 켜기 + 에이전트 연결
./start-agent.sh    # 맥을 재부팅했거나 에이전트가 끊겼을 때 다시 연결
./stop-agent.sh     # 에이전트 연결 끊기
docker compose stop # Jenkins 끄기 (다시 켜기: docker compose start)
```

- 접속: http://localhost:8090 · 계정 · 비밀번호는 `jenkins/.env` (`JENKINS_ADMIN_ID` · `JENKINS_ADMIN_PASSWORD`. 바꾼 뒤 `./setup.sh`) (처음 `setup.sh` 때 만들어짐, git 제외)
- Job `gyeongjosa-autotest` → **Build with Parameters**
  - `TARGET`: feature 파일 또는 폴더 (기본 `features` = 전체)
  - `TAGS`: 예 `@TC-REC-003`, `-slow`
  - `BUILD_APP`: 체크하면 `../gyeongjosa-book`을 debug APK로 새로 빌드해 **이번 실행에만** 설치 (에뮬레이터가 읽기 전용이라 끝나면 원래 앱으로 돌아감)
- 결과: 빌드 화면의 **Allure Report**, 성공 · 불안정(실패한 시나리오 있음 · 노란색) · 실패(실행 준비 실패), 아티팩트로 `test_result.json` · 테스트케이스 엑셀 · 로그 · 실패 스크린샷
- **Abort(중단)**하면 behave · Appium · 에뮬레이터가 정리되고, 중단된 실행 결과는 엑셀에 넣지 않습니다.
- 빌드 기록은 최근 20개(아티팩트는 10개)만 남깁니다 (디스크).
- 파이프라인은 프로젝트의 `Jenkinsfile`, Jenkins 설정은 `jenkins/casc/jenkins.yaml`(Configuration as Code). 둘을 고친 뒤에는 `cd jenkins && docker compose restart` 로 반영합니다.
- 에이전트는 **실제 프로젝트 폴더**에서 실행합니다(별도 체크아웃 없음). 그래서 Jenkins 실행과 터미널 실행을 동시에 하면 안 됩니다.

## 테스트케이스 엑셀

```bash
.venv/bin/python tools/make_testcases.py     # 시나리오를 추가 · 수정한 뒤 엑셀을 다시 만들 때
.venv/bin/python tools/update_tc_result.py   # test_result.json 결과를 엑셀에 넣을 때 (allure-generate.sh가 자동으로 실행)
```

| 시트 | 내용 |
|---|---|
| 대시보드 | 전체 · Pass · Fail · Block · N/T · 진행률 · Pass율 · 자동화율, 영역별 · 중요도별 · 자동화 가능 여부별 · 품질지표별 표, 영역별 결과 그래프 (모두 수식이라 결과를 바꾸면 바로 바뀜) |
| 요구사항 | 요구사항ID · 영역 · 설명 · 시나리오 파일 · TC 수 |
| 테스트케이스 | 요구사항ID · 테스트케이스ID · 품질지표 · 중요도 · 사전조건 · 테스트케이스 및 절차 · 예상 결과 · **실제 결과**(Pass/Fail/Block/N/T 선택) · 비고 · **자동화 테스트 가능 여부** |

- 자동화 가능 케이스의 절차 · 예상 결과는 `.feature` 시나리오 문장에서 그대로 만들어지므로 시나리오와 엑셀이 항상 같습니다.
- 자동화 불가 케이스(실제 결제 · Play 업데이트 · 실제 알림 도착 · 시스템 파일/연락처 선택 · 눈으로 보는 사용성 · 성능 · 여러 기기 호환성 등)는 `tools/make_testcases.py`의 `MANUAL_CASES`에 있고, 비고에 불가 사유가 적혀 있습니다.
- 엑셀을 다시 만들어도 사람이 적어 둔 '실제 결과'는 그대로 옮겨집니다.

## 시나리오 태그

| 태그 | 뜻 |
|---|---|
| `@TC-xxx-nnn` | 엑셀의 테스트케이스ID. 결과가 이 ID로 엑셀에 들어감 |
| `@coach` | 화면별 도움말을 자동으로 닫지 않음 (도움말 자체를 확인하는 시나리오) |
| `@no_notification` | 알림 권한을 허용하지 않은 상태로 시작 |
| `@slow` | 더미데이터(사람 50명)를 넣어 오래 걸림 |
| `@known_defect` | 앱 결함으로 실패하는 것이 정상인 시나리오 (엑셀 비고에 [결함]) |

## 시나리오 쓰는 법

시나리오는 한국어 문장으로 씁니다. 대괄호 안에는 `pages/PageElements.py`의 `NAMES`에 있는 이름이나 앱의 TestId를 그대로 씁니다.

```gherkin
@TC-REC-003
Scenario: 새 사람을 추가하며 보낸 기록을 남기면 사람 탭에 그 사람이 생긴다
  Given 홈 화면을 연다
  When "김철수"에게 50,000원을 보낸 기록을 남긴다
  And 사람 탭으로 간다
  Then [people_item_김철수]에 "보냄 50,000원"이 보인다
```

자주 쓰는 문장: `[이름]을 누른다` · `[이름]에 "값"을 입력한다` · `[이름]이 보인다/보이지 않는다` · `[이름]에 "글자"가 보인다` ·
`"문구" 문구가 보인다` · `"문구" 글자가 있는 곳을 누른다` · `[이름]이 선택되어 있다` · `[이름]이 비활성화되어 있다` ·
`결제 화면이 열린다` · `안드로이드 공유창이 열린다` · `다른 앱 "패키지"이 열린다` · `앱을 완전히 닫았다가 다시 켠다`

## 알아 둘 점 (자동화 환경)

- **시나리오마다 처음부터**: 앱 데이터(DB · 설정 · 파일 · 캐시 · 런타임 권한)를 지우고(`adb.clear_app()`, `pm clear`와 같은 결과이되 Flutter가 풀어 둔 `flutter_assets` 약 100MB는 남김 — 아래 '디스크 용량') 알림 권한을 다시 줍니다. 홈에서 시작하는 시나리오는 첫 실행 가이드 · 이전 백업 묻기 · 화면별 도움말을 '본 상태'로 설정값을 미리 심어 둡니다(`utilities/app_state.py`).
- **키보드**: 실행하는 동안 기기의 키보드를 빈 키보드(`io.appium.settings/.EmptyIME`)로 바꾸고 끝나면 되돌립니다. Gboard 위에서 화면을 넘기면 글자가 입력되는 문제를 막기 위해서입니다. `hide_keyboard()`는 쓰지 않습니다(뒤로 가기로 처리되어 '작성 중인 내용이 있어요' 창이 뜸).
- **Flutter 화면 정보 지연**: 화면 위쪽 내용이 바뀌어 아래 버튼 자리가 밀리면, 스크롤하기 전까지 버튼 위치를 옛 자리로 알려 주는 경우가 있습니다. `BasePage.wait_label()`이 버튼 글자를 확인하고 필요하면 살짝 스크롤해 새로 읽습니다.
- **디스크 용량**: 에뮬레이터의 기기 데이터는 맥에 `~/.android/avd/TDevice.avd/userdata-qemu.img.qcow2` 파일로 저장되고, 기기 안에서 지운 공간을 맥에 돌려주지 않습니다. 시나리오마다 `pm clear`를 반복하므로 저장 모드로 돌리면 실행할 때마다 수 GB씩 커집니다(실측: 약 7분 실행에 3GB). 그래서 자동화는 에뮬레이터를 **읽기 전용(`-read-only`)**으로 켭니다. 실행 중 변경은 `/private/tmp/android-<사용자>/emulator-*.qcow2`에 임시로 쓰이고 끌 때 지워져, 기본 파일 크기가 그대로 유지됩니다(실측: 10개 시나리오 실행 전후 같은 크기). 그 밖에 데이터 파티션 16GB 제한, 실행 후 기기 정리(`adb.cleanup_device()`), 남은 임시 파일 정리(`allure-behave-run.sh`의 `clean_leftovers`)를 합니다.
- **시나리오마다 쓰는 양 줄이기**: debug 빌드 Flutter 앱은 처음 켤 때 APK의 `flutter_assets`(약 100MB)를 앱 데이터 폴더에 풀어 놓습니다. `pm clear`는 이것까지 지워 시나리오마다 100MB를 다시 썼고, 읽기 전용 에뮬레이터의 임시 디스크가 그만큼 커졌습니다. 그래서 `clear_app()`은 `flutter_assets`만 남기고 지우며, `pm clear`가 해 주던 공유창 · 파일 저장 화면 닫기와 런타임 권한 초기화도 직접 합니다.
- **맥 여유 공간이 테스트와 상관없이 줄 때**: macOS 자동 업데이트(다운로드 · 설치 준비)는 관리자만 읽을 수 있는 곳에 수 GB를 씁니다. 테스트를 돌리지 않아도 줄어든다면 시스템 설정 > 일반 > 소프트웨어 업데이트를 확인하세요.
- **기기 기본 상태 바꾸기**: 읽기 전용이라 실행 중 설치한 앱은 끝나면 사라집니다. 앱 새 버전을 기본으로 넣어 두려면 `./start_emulator.sh --keep`으로 켜고 `./install_app.sh` 후 에뮬레이터를 끕니다. 기본 파일이 커졌으면 `./start_emulator.sh --wipe`로 초기화한 뒤 같은 방법으로 앱을 넣습니다.
- **TestId**: 앱의 `TestId('이름', ...)`가 resource-id가 됩니다. 앱에서 TestId 이름을 바꾸면 `PageElements.py`도 함께 고쳐야 합니다.

## 발견한 앱 결함

| TC | 내용 |
|---|---|
| TC-REC-006 | 내역 추가 창에서 금액 없이 [저장] → '금액을 입력해 주세요.' 안내가 창 뒤에 가려 보이지 않음 (저장은 막힘) |
| TC-PPL-003 | 사람 추가 창에서 이름 없이 [저장] → '이름을 입력해 주세요.' 안내가 창 뒤에 가려 보이지 않음 (저장은 막힘) |
