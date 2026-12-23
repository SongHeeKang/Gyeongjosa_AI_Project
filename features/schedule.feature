Feature: 일정 (남의 행사 일정 · 알림 · 빠른 연속 입력)

  Background: 홈 화면 진입
    Given 홈 화면을 연다

  @TC-SCH-001
  Scenario: 일정을 추가하면 홈 다가오는 일정에 오늘 표시(D-day)와 함께 보인다
    When 일정 "박민수"를 추가한다
    Then [upcoming_item_박민수 결혼식]이 보인다
    And [upcoming_item_박민수 결혼식]에 "D-day"가 보인다

  @TC-SCH-002
  Scenario: 이름 없이 일정을 저장하면 이름을 입력하라는 안내가 나온다
    When 일정 추가 화면을 연다
    And [저장]을 누른다
    Then "이름을 입력해 주세요." 문구가 바로 보인다

  @TC-SCH-003
  Scenario: 새 일정의 알림 기본값은 1일 전 오전 9시다
    When 일정 추가 화면을 연다
    Then [reminder_1]이 선택되어 있다
    And [reminder_none]이 선택되어 있지 않다
    And [알림 시간]에 "오전 9시"가 보인다

  @TC-SCH-004
  Scenario: 오늘 날짜 일정은 이미 지난 알림 시간이라는 안내가 보인다
    When 일정 추가 화면을 연다
    Then [알림 안내 문구]에 "이미 지난 시간이라 알림이 오지 않아요"가 보인다
    When [reminder_none]을 누른다
    Then [reminder_none]이 선택되어 있다
    And "이미 지난 시간이라" 문구가 보이지 않는다

  @TC-SCH-005
  Scenario: 다가오는 일정을 누르면 일정 상세가 열린다
    When 일정 "박민수"를 추가한다
    And [upcoming_item_박민수 결혼식]을 누른다
    Then "남의 행사 · 결혼" 문구가 보인다
    And "알림: 1일 전 오전 9시" 문구가 보인다
    And "빠른 연속 입력 (보낸 돈)" 문구가 보인다
    And "아직 기록이 없어요." 문구가 보인다

  @TC-SCH-006
  Scenario: 일정 상세 메뉴에서 일정을 수정한다
    When 일정 "박민수"를 추가한다
    And [upcoming_item_박민수 결혼식]을 누른다
    And [행사 메뉴]를 누른다
    And "행사 수정" 글자가 있는 곳을 누른다
    And [장소 입력칸]에 "서울웨딩홀"을 입력한다
    And [저장]을 누른다
    Then "서울웨딩홀" 문구가 보인다

  @TC-SCH-007
  Scenario: 일정 상세 메뉴에서 일정을 삭제하면 홈에서 사라진다
    When 일정 "박민수"를 추가한다
    And [upcoming_item_박민수 결혼식]을 누른다
    And [행사 메뉴]를 누른다
    And "삭제" 글자가 있는 곳을 누른다
    Then "행사만 삭제되고, 사람별 내역은 그대로 남아요." 문구가 보인다
    When [삭제]를 누른다
    Then [다가오는 일정 없음]이 보인다
    And [upcoming_item_박민수 결혼식]이 보이지 않는다

  @TC-SCH-008
  Scenario: 빠른 연속 입력으로 여러 사람의 보낸 돈을 한 번에 적는다
    When 일정 "박민수"를 추가한다
    And [upcoming_item_박민수 결혼식]을 누른다
    And "빠른 연속 입력" 글자가 있는 곳을 누른다
    And [손님 이름칸]에 "김철수"를 입력한다
    And [amount_50000]을 스크롤 없이 누른다
    And [손님 이름칸]에 "이영희"를 입력한다
    And [amount_100000]을 스크롤 없이 누른다
    Then "보낸 사람 2명 · 150,000원" 문구가 보인다
    And [recent_item_0]에 "이영희 (새로 등록) · 10만"이 보인다
    When [완료]를 누른다
    Then "150,000원" 문구가 보인다
    And "김철수" 문구가 보인다
    When 사람 탭으로 간다
    Then [사람 수]에 "전체 3명"이 보인다
    And [people_item_김철수]에 "보냄 50,000원"이 보인다

  @TC-SCH-009
  Scenario: 빠른 연속 입력에서 방금 적은 내역을 되돌린다
    When 일정 "박민수"를 추가한다
    And [upcoming_item_박민수 결혼식]을 누른다
    And "빠른 연속 입력" 글자가 있는 곳을 누른다
    And [손님 이름칸]에 "김철수"를 입력한다
    And [amount_50000]을 스크롤 없이 누른다
    And [되돌리기]를 스크롤 없이 누른다
    Then "보낸 사람 0명 · 0원" 문구가 보인다

  @TC-SCH-010
  Scenario: 일정 전체 보기에서 추가한 일정을 본다
    When 일정 "박민수"를 추가한다
    And [일정 전체 보기]를 누른다
    Then "일정 전체" 문구가 보인다
    And "박민수 결혼식" 문구가 보인다
