# 6단계 · CI/CD — Docker Jenkins로 UI 자동화 파이프라인 만들기

> **도구**: VS Code + Claude Code · Jenkins LTS(Docker, Configuration as Code) · macOS 에이전트 · Allure Jenkins 플러그인
> **기간**: 2026-12-18
> **결과물**: 버튼 하나로 에뮬레이터 · Appium 실행 → 전체 시나리오 → 결과(Allure · 엑셀 · 로그) 보관까지 자동

[← 5단계 UI 자동화](5-automation.md) · [전체 과정](../README.md)

---

## 요청

> 자 이제 젠킨스를 설치해서 해당 프로젝트의 자동화를 CI/CD로 설정해서 진행하자. 젠킨스는 도커로 설치하고 젠킨스에서 해당 프로젝트를 실행하게 진행해줘.

Claude Code가 Jenkins 이미지(필요한 플러그인 포함), docker-compose, 설정 파일(Configuration as Code), 맥 에이전트 연결 스크립트, Jenkinsfile을 만들고, 실제로 빌드를 돌려 가며 문제를 고쳤습니다. 저는 빌드를 직접 돌려 보고 맥 저장 공간이 줄어드는 문제를 찾아 다시 요청했습니다.

---

## CI 실행 영상

Jenkins에서 **[파라미터와 함께 빌드]를 눌러 전체 시나리오를 실행**한 실제 화면입니다.
왼쪽은 Jenkins 파이프라인의 실시간 로그, 오른쪽은 그 순간 테스트 중인 에뮬레이터 화면이며, 마지막에 빌드 결과와 Allure 리포트가 이어집니다.
(실제 28분 15초 실행을 약 33배속으로 줄였습니다.)

[![CI 실행 영상](video/ci-run.gif)](https://songheekang.github.io/Gyeongjosa_AI_Project/)

▶ **[원본 화질 영상(mp4)으로 보기](https://songheekang.github.io/Gyeongjosa_AI_Project/)** · [mp4 파일](video/ci-run.mp4)

---

## 구성

```mermaid
flowchart LR
    U[사용자] -->|파라미터와 함께 빌드| J
    subgraph Docker
      J[Jenkins controller<br/>Configuration as Code<br/>Allure plugin]
    end
    J <-->|WebSocket| AG
    subgraph Mac[macOS 에이전트 mac-android]
      AG[agent] --> RUN[allure-behave-run.sh]
      RUN --> EMU[에뮬레이터 켜기<br/>읽기 전용]
      RUN --> APM[Appium 켜기]
      RUN --> BH[behave 실행]
      BH --> OFF[Appium · 에뮬레이터 끄기]
    end
    AG -->|결과| J
    J --> REP[Allure 리포트 · 엑셀 · 로그 보관]
```

- **왜 이렇게 나눴나**: Android 에뮬레이터는 맥의 Docker(리눅스 VM) 안에서 돌릴 수 없어, Jenkins 본체만 Docker로 두고 테스트는 맥 에이전트에서 실행합니다.
- **파이프라인** ([Jenkinsfile](../Jenkinsfile)): 준비(가상환경) → 앱 빌드(옵션) → 자동화 → 결과 반영(엑셀) · Allure · 아티팩트 보관
- **파라미터**: `TARGET`(feature 파일/폴더) · `TAGS`(예: `@TC-REC-003`, `not @slow`) · `BUILD_APP`(앱을 새로 빌드해 설치)
- **빌드 상태**: 성공 / 불안정(실패한 시나리오 있음) / 실패(실행 준비 실패) · 중단하면 결과를 엑셀에 넣지 않음
- **설치**: `cd jenkins && ./setup.sh` 한 번 ([jenkins/](../jenkins/) — Dockerfile · docker-compose · casc · 에이전트 스크립트)

| Job · 파라미터 | 파이프라인 단계 |
|---|---|
| ![Jenkins 파라미터](images/jenkins-params.png) | ![Jenkins 파이프라인](images/jenkins-pipeline.png) |
| **실시간 로그 (실행 중)** | **빌드 결과** |
| ![Jenkins 실행 중](images/jenkins-running.png) | ![Jenkins 결과](images/jenkins-build.png) |

### 테스트 중인 앱 화면

CI 실행 중 에뮬레이터에서 캡처한 화면입니다 (홈 · 행사 장부 작성 · 내역 추가 · 행사 만들기 · 일정 추가 · 사람 탭).

| ![app-1.png](images/app-1.png) | ![app-2.png](images/app-2.png) | ![app-3.png](images/app-3.png) | ![app-4.png](images/app-4.png) | ![app-5.png](images/app-5.png) | ![app-6.png](images/app-6.png) |
|---|---|---|---|---|---|

---

## 문제 해결 기록

| 문제 | 원인 | 해결 |
|---|---|---|
| Jenkins로 돌릴 때마다 **용량이 계속 줄어듦** | 시나리오마다 `pm clear`로 지우고 다시 쓰는 공간을 맥 파일이 돌려주지 않음 (기기 안 사용량 1.7GB인데 파일은 4.1GB, **약 7분 실행에 3GB 증가**) | 에뮬레이터를 **읽기 전용(`-read-only`)** 으로 실행 → 변경은 임시 파일에만 쓰고 끌 때 삭제. 빌드 #8 전체 실행(28분 15초) 전후 디스크 파일 **1.54GB → 1.54GB (바이트 단위로 같음)** |
| Jenkins 에이전트에서 **Appium이 안 켜짐** | 에이전트 PATH에서 nvm의 옛 **Appium 1.22.3**이 먼저 잡힘 (터미널은 2.5.4) | PATH 순서 수정 + 실행 로그에 Appium 버전 출력 |
| Jenkins에서 **Abort해도 프로세스가 남음** | macOS에서는 Jenkins가 다른 프로세스의 환경 변수를 읽지 못해 손자 프로세스를 정리하지 못함 | 실행 스크립트가 PID를 남기고, Jenkins가 그 PID에 종료 신호 → behave · Appium · 에뮬레이터 순서로 정리 |
| Jenkins 로그가 끝날 때까지 안 보임 | 파이프로 출력하면 Python이 출력을 모아 둠 | `PYTHONUNBUFFERED=1` → 시나리오가 실시간으로 찍힘 |

---

[← 5단계 UI 자동화](5-automation.md) · [전체 과정](../README.md)
