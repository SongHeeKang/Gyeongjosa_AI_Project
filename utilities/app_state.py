"""앱을 켜기 전에 앱 설정(SharedPreferences)을 미리 넣어 두는 도구.

debug 빌드는 run-as로 앱 폴더에 쓸 수 있다. '첫 실행 가이드 · 이전 백업 묻기 ·
화면별 도움말을 이미 본 상태'로 만들어, 시나리오가 확인할 기능에만 집중하게 한다.
"""
import subprocess
from xml.sax.saxutils import escape

import config.config as config

COACH_SCREENS = ["home", "recordMenu", "people", "myEvents", "eventDetail",
                 "stats", "receiveMoney", "quickEntry"]


def seen_everything():
    prefs = {
        "onboarding_seen": True,
        "restore_prompt_done": True,
        "notif_permission_asked": True,
    }
    for name in COACH_SCREENS:
        prefs[f"coach_seen_{name}"] = True
    return prefs


def _xml(prefs):
    lines = ["<?xml version='1.0' encoding='utf-8' standalone='yes' ?>", "<map>"]
    for key, value in prefs.items():
        name = escape("flutter." + key, {'"': "&quot;"})
        if isinstance(value, bool):
            lines.append(f'    <boolean name="{name}" value="{str(value).lower()}" />')
        elif isinstance(value, int):
            # Flutter shared_preferences는 int를 long으로 저장한다
            lines.append(f'    <long name="{name}" value="{value}" />')
        else:
            lines.append(f'    <string name="{name}">{escape(str(value))}</string>')
    lines.append("</map>")
    return "\n".join(lines) + "\n"


def write_prefs(prefs):
    cmd = ["adb", "-s", config.DEVICE_NAME, "exec-in", "run-as", config.APP_PACKAGE, "sh", "-c",
           "mkdir -p shared_prefs && cat > shared_prefs/FlutterSharedPreferences.xml"]
    r = subprocess.run(cmd, input=_xml(prefs).encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("앱 설정을 넣지 못했어요(debug 빌드인지 확인): " + r.stderr.decode())
