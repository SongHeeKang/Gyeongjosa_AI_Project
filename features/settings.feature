Feature: 설정 (백업 · 알림 · 사용 방법 · 문의 · 라이선스 · 버전)

  Background: 설정 화면 진입
    Given 홈 화면을 연다

  @TC-SET-001
  Scenario: 설정 화면에 주요 항목이 모두 보인다
    When 설정 화면을 연다
    Then [백업 파일 만들기]가 보인다
    And [백업에서 복원]이 보인다
    And "프로 평생 이용권" 문구가 보인다
    And [구매 복원]이 보인다
    And [알림 상태]가 보인다
    And [사용 방법]이 보인다
    And [개인정보처리방침]이 보인다
    And [문의하기]가 보인다
    And [오픈소스 라이선스]가 보인다
    And [앱 버전]이 보인다

  @TC-SET-002
  Scenario: 앱 버전이 표시된다
    When 설정 화면을 연다
    Then [앱 버전]에 "앱 버전"이 보인다
    And [앱 버전]에 "1."이 보인다

  @TC-SET-003
  Scenario: 알림 권한이 켜져 있으면 알림 상태가 켜짐으로 보인다
    When 설정 화면을 연다
    Then [알림 상태]에 "켜짐"이 보인다

  @TC-SET-004 @no_notification
  Scenario: 알림 권한이 꺼져 있으면 알림 상태가 꺼짐이고 설정 열기 버튼이 보인다
    When 설정 화면을 연다
    Then [알림 상태]에 "꺼짐 · 행사 알림을 받을 수 없어요"가 보인다
    And [알림 설정 열기]가 보인다

  @TC-SET-005
  Scenario: 백업 파일 만들기를 누르면 백업 파일 공유창이 열린다
    When "김철수"에게 50,000원을 보낸 기록을 남긴다
    And 설정 화면을 연다
    And [백업 파일 만들기]를 누른다
    Then 안드로이드 공유창이 열린다
    When 경조사 장부 앱으로 돌아온다
    Then [백업 파일 만들기]가 보인다

  @TC-SET-006
  Scenario: 오픈소스 라이선스 화면이 열린다
    When 설정 화면을 연다
    And [오픈소스 라이선스]를 누른다
    Then "Powered by Flutter" 문구가 보인다
    And "라이선스" 문구가 보인다

  @TC-SET-007
  Scenario: 개인정보처리방침을 누르면 브라우저가 열린다
    When 설정 화면을 연다
    And [개인정보처리방침]을 누른다
    Then 다른 앱 "com.android.chrome"이 열린다
    When 경조사 장부 앱으로 돌아온다
    Then [개인정보처리방침]이 보인다

  @TC-SET-008
  Scenario: 문의하기를 누르면 메일 앱이 열린다
    When 설정 화면을 연다
    And [문의하기]를 누른다
    Then 다른 앱 "com.google.android.gm"이 열린다
    When 경조사 장부 앱으로 돌아온다
    Then [문의하기]가 보인다

  @TC-SET-009
  Scenario: 사용 방법에서 화면별 도움말을 펼쳐 본다
    When 설정 화면을 연다
    And [사용 방법]을 누른다
    Then "화면별 도움말" 문구가 보인다
    When "사람, 접힘" 글자가 있는 곳을 누른다
    Then "이름으로 찾아요" 문구가 보인다

  @TC-SET-010
  Scenario: 사용 방법에서 처음 4장 가이드를 다시 본다
    When 설정 화면을 연다
    And [사용 방법]을 누른다
    And [처음 가이드 다시 보기]를 누른다
    Then [guide_page_1]이 보인다

  @TC-SET-011
  Scenario: 기록이 바뀌면 다운로드 폴더에 자동 백업 파일이 생긴다
    When 자동 백업 폴더의 파일 목록을 기억해 둔다
    And "김철수"에게 50,000원을 보낸 기록을 남긴다
    Then 20초 안에 자동 백업 폴더에 새 백업 파일이 생긴다
