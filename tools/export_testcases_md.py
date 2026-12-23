"""테스트케이스 엑셀 → docs/TESTCASES.md (GitHub에서 바로 볼 수 있는 표)

사용: .venv/bin/python tools/export_testcases_md.py
"""
import os
import sys
from collections import OrderedDict

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config.config as config  # noqa: E402

OUT = os.path.join(config.BASE_DIR, "docs", "TESTCASES.md")
RESULT_MARK = {"Pass": "✅ Pass", "Fail": "❌ Fail", "Block": "⛔ Block", "N/T": "➖ N/T"}


def cell(value):
    text = "" if value is None else str(value).strip()
    return text.replace("|", "\\|").replace("\n", "<br>")


def main():
    wb = openpyxl.load_workbook(config.TESTCASE_XLSX, data_only=True)

    reqs = OrderedDict()
    for row in wb["요구사항"].iter_rows(min_row=4, values_only=True):
        if row[0] and str(row[0]).startswith("REQ-"):
            reqs[row[0]] = {"area": row[1], "desc": row[2], "feature": row[3], "tcs": []}

    ws = wb["테스트케이스"]
    header_row = next(r for r in range(1, 10) if ws.cell(row=r, column=2).value == "테스트케이스ID")
    for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
        if not row[1]:
            continue
        req, tc, quality, prio, pre, steps, expected, actual, note, auto = row[:10]
        reqs.setdefault(req, {"area": req, "desc": "", "feature": "", "tcs": []})["tcs"].append({
            "tc": tc, "quality": quality, "prio": prio, "pre": pre, "steps": steps,
            "expected": expected, "actual": actual or "N/T", "note": note, "auto": auto,
        })

    last_run = wb["대시보드"]["D4"].value or ""
    all_tcs = [t for r in reqs.values() for t in r["tcs"]]

    def count(tcs, key, value):
        return sum(1 for t in tcs if t[key] == value)

    lines = [
        "# 테스트케이스",
        "",
        "> 이 문서는 [`testcases/경조사장부_테스트케이스.xlsx`](../testcases/경조사장부_테스트케이스.xlsx)에서 "
        "`tools/export_testcases_md.py`로 만든 것입니다. 실제 결과는 마지막 자동화 실행 기준입니다.",
        "",
        f"- 마지막 자동화 실행: **{last_run}**",
        f"- 전체 **{len(all_tcs)}**개 · 자동화 가능 **{count(all_tcs, 'auto', '가능')}**개 · "
        f"Pass **{count(all_tcs, 'actual', 'Pass')}** · Fail **{count(all_tcs, 'actual', 'Fail')}** · "
        f"N/T(수동 · 미수행) **{count(all_tcs, 'actual', 'N/T')}**",
        "",
        "## 영역별 요약",
        "",
        "| 요구사항 | 영역 | 범위 | 시나리오 파일 | TC | 자동화 | Pass | Fail | N/T |",
        "|---|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for rid, r in reqs.items():
        t = r["tcs"]
        feature = r["feature"] or ""
        link = f"[{os.path.basename(feature)}](../{feature})" if feature.endswith(".feature") else cell(feature)
        lines.append(
            f"| [{rid}](#{rid.lower()}) | {cell(r['area'])} | {cell(r['desc'])} | {link} | {len(t)} | "
            f"{count(t, 'auto', '가능')} | {count(t, 'actual', 'Pass')} | {count(t, 'actual', 'Fail')} | "
            f"{count(t, 'actual', 'N/T')} |")

    for rid, r in reqs.items():
        lines += ["", f"## {rid}", "", f"**{cell(r['area'])}** — {cell(r['desc'])}", "",
                  "| TC | 중요도 | 품질지표 | 테스트케이스 및 절차 | 예상 결과 | 결과 | 자동화 |",
                  "|---|---|---|---|---|---|---|"]
        for t in r["tcs"]:
            result = RESULT_MARK.get(t["actual"], cell(t["actual"]))
            if t["note"]:
                result += f"<br><sub>{cell(t['note'])}</sub>"
            lines.append(f"| {t['tc']} | {cell(t['prio'])} | {cell(t['quality'])} | {cell(t['steps'])} | "
                         f"{cell(t['expected'])} | {result} | {cell(t['auto'])} |")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{OUT} ({len(all_tcs)}개)")


if __name__ == "__main__":
    main()
