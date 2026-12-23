"""자동화 결과(test_result.json)를 테스트케이스 엑셀의 '실제 결과' · '비고'에 채운다

    .venv/bin/python tools/update_tc_result.py

- 자동화로 실행한 케이스만 바꾼다 (passed → Pass, failed/error → Fail). 수동 케이스는 그대로 둔다.
- 실패한 케이스는 비고에 '자동화 실패 (일시): 단계 — 오류'를 한 줄 넣는다(이전 실패 줄은 바꿔 쓴다).
- 대시보드의 '마지막 자동화 실행' 칸에 실행 일시와 결과 요약을 적는다.
"""
import json
import os
import sys

from openpyxl import load_workbook

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
import config.config as config  # noqa: E402

TC_SHEET, DASH_SHEET, HEADER_ROW = "테스트케이스", "대시보드", 4
FAIL_PREFIX = "자동화 실패"


def main():
    if not os.path.exists(config.RESULT_JSON):
        print(f"결과 파일이 없어요: {config.RESULT_JSON}")
        return 1
    if not os.path.exists(config.TESTCASE_XLSX):
        print("테스트케이스 엑셀이 없어요. 먼저 tools/make_testcases.py 를 실행하세요")
        return 1
    with open(config.RESULT_JSON, encoding="utf-8") as f:
        results = json.load(f)
    by_tc = {}
    for r in results:
        for tc in r["tc_ids"]:
            by_tc[tc] = r

    wb = load_workbook(config.TESTCASE_XLSX)
    ws = wb[TC_SHEET]
    changed = {"Pass": 0, "Fail": 0}
    for row in range(HEADER_ROW + 1, ws.max_row + 1):
        tc = ws.cell(row=row, column=2).value
        if tc not in by_tc:
            continue
        r = by_tc[tc]
        status = "Pass" if r["status"] == "passed" else ("Fail" if r["status"] in ("failed", "error") else None)
        if status is None:
            continue
        ws.cell(row=row, column=8, value=status)
        changed[status] += 1
        note = ws.cell(row=row, column=9).value or ""
        lines = [line for line in note.splitlines() if not line.startswith(FAIL_PREFIX)]
        if status == "Fail":
            detail = " — ".join(x for x in (r.get("failed_step", ""), r.get("error", "")) if x)
            lines.append(f"{FAIL_PREFIX} ({r['finished_at']}): {detail}")
        ws.cell(row=row, column=9, value="\n".join(lines))

    if results:
        last = max(r["finished_at"] for r in results)
        wb[DASH_SHEET]["D4"] = (f"{last} · 자동화 {len(results)}개 시나리오 실행 "
                                f"(성공 {changed['Pass']} · 실패 {changed['Fail']})")
    wb.save(config.TESTCASE_XLSX)
    print(f"엑셀 결과 반영: Pass {changed['Pass']} · Fail {changed['Fail']} → {config.TESTCASE_XLSX}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
