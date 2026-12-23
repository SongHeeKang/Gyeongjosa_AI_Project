Feature: 데이터 유지 (앱을 다시 켜도 기록이 남는다)

  Background: 홈 화면 진입
    Given 홈 화면을 연다

  @TC-NFR-001
  Scenario: 보낸 기록은 앱을 완전히 닫았다 켜도 남아 있다
    When "김철수"에게 50,000원을 보낸 기록을 남긴다
    And 앱을 완전히 닫았다가 다시 켠다
    Then [보낸 마음]에 "50,000원"이 보인다
    When 사람 탭으로 간다
    Then [people_item_김철수]가 보인다

  @TC-NFR-002
  Scenario: 일정은 앱을 다시 켜도 다가오는 일정에 남아 있다
    When 일정 "박민수"를 추가한다
    And 앱을 완전히 닫았다가 다시 켠다
    Then [upcoming_item_박민수 결혼식]이 보인다

  @TC-NFR-003
  Scenario: 행사 장부는 앱을 다시 켜도 손님 명단이 남아 있다
    When 다른 사람 행사 "누나 결혼식"을 만들고 받기를 시작한다
    And 손님 "이영희" 50,000원을 저장한다
    And 받기를 끝낸다
    And 앱을 완전히 닫았다가 다시 켠다
    And 행사 탭으로 간다
    Then [reception_item_누나 결혼식]에 "1명 · 50,000원"이 보인다

  @TC-NFR-004
  Scenario: 접어 둔 홈 섹션은 앱을 다시 켜도 접힌 채로 있다
    When [최근 기록 섹션 접기]를 누른다
    And 앱을 완전히 닫았다가 다시 켠다
    Then [최근 기록] 섹션이 접혀 있다
