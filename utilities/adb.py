"""adb 명령 모음: 앱 데이터 초기화 · 권한 · 기기 파일 확인 등 (Appium으로 하기 번거로운 것)"""
import subprocess

import config.config as config


def adb(*args, check=False):
    cmd = ["adb", "-s", config.DEVICE_NAME, *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"adb 실패: {' '.join(cmd)}\n{r.stderr}")
    return r.stdout.strip()


def shell(*args):
    return adb("shell", *args)


def is_installed(package=config.APP_PACKAGE):
    return f"package:{package}" in shell("pm", "list", "packages", package)


def install(apk=config.APK_PATH):
    return adb("install", "-r", apk, check=True)


def force_stop(package=config.APP_PACKAGE):
    shell("am", "force-stop", package)


# 앱 데이터 중 지우지 않고 남길 것: Flutter debug 빌드가 앱을 켤 때 APK에서 풀어 놓는 파일(약 100MB).
# 내용은 APK가 같으면 늘 같고, APK가 바뀌면 Flutter가 res_timestamp 로 알아채 다시 푼다.
KEEP_FLUTTER = "find . -mindepth 1 -maxdepth 1 ! -name app_flutter -exec rm -rf {} + ; " \
               "[ -d app_flutter ] && find app_flutter -mindepth 1 -maxdepth 1 " \
               "! -name flutter_assets ! -name 'res_timestamp-*' -exec rm -rf {} + ; echo cleared"


# 앱에서 연 뒤 남을 수 있는 시스템 화면: 공유창(Android 14) · 파일 저장(문서 UI)
LEFTOVER_APPS = ["com.android.intentresolver", "com.google.android.documentsui"]


def clear_app(package=config.APP_PACKAGE):
    """앱 데이터를 처음 설치한 상태로 지운다 (DB · 설정 · 파일 · 캐시 · 런타임 권한).

    pm clear 를 쓰지 않는 이유: pm clear 는 Flutter가 풀어 둔 flutter_assets(약 100MB)까지 지워서
    다음 실행 때 100MB를 다시 쓴다. 시나리오마다 반복되면 에뮬레이터 디스크(읽기 전용 실행의 임시 디스크)가
    시나리오당 100~200MB씩 커져 맥 여유 공간이 계속 줄어든다(실측). 그래서 flutter_assets 만 남기고 지운다.
    run-as 를 못 쓰는 빌드(release)면 pm clear 로 지운다."""
    # 앱이 띄운 공유창 · 파일 저장 화면은 앱을 멈춰도 남는다(pm clear 는 함께 닫았음) → 홈으로 가서 닫는다
    shell("input", "keyevent", "KEYCODE_HOME")
    for other in LEFTOVER_APPS:
        shell("am", "force-stop", other)
    shell("am", "force-stop", package)          # 실행 중인 앱 · 예약 알람 · 작업도 함께 멈춘다
    out = shell(f'run-as {package} sh -c "{KEEP_FLUTTER}"')   # adb shell 은 인자를 한 줄로 합치므로 직접 따옴표
    if "cleared" not in out:
        shell("pm", "clear", package)
        return
    shell("rm", "-rf", f"/sdcard/Android/data/{package}", f"/sdcard/Android/media/{package}")
    reset_runtime_permissions(package)


def reset_runtime_permissions(package=config.APP_PACKAGE):
    """pm clear 처럼 런타임 권한을 '설치 직후' 상태로 (거부 + 사용자 선택 표시 지우기)"""
    dump = shell("dumpsys", "package", package)
    section = dump.split("runtime permissions:", 1)[1] if "runtime permissions:" in dump else ""
    for line in section.splitlines()[1:]:
        line = line.strip()
        if not line.startswith("android.permission."):
            break
        perm = line.split(":", 1)[0]
        if "granted=true" in line:
            shell("pm", "revoke", package, perm)
        shell("pm", "clear-permission-flags", package, perm, "user-set", "user-fixed")


def grant_notification(package=config.APP_PACKAGE):
    shell("pm", "grant", package, "android.permission.POST_NOTIFICATIONS")


def revoke_notification(package=config.APP_PACKAGE):
    shell("pm", "revoke", package, "android.permission.POST_NOTIFICATIONS")


def current_package():
    """지금 앞에 떠 있는 앱 패키지. 에뮬레이터는 화면(디스플레이)마다 줄이 있어 런처가 아닌 쪽을 고른다"""
    out = shell("dumpsys", "window")
    pkgs = [line.split()[-1].split("/")[0] for line in out.splitlines()
            if "mCurrentFocus" in line and "/" in line]
    real = [p for p in pkgs if "launcher" not in p]
    return (real or pkgs or [""])[0]


def list_files(path):
    out = shell("ls", path)
    if "No such file" in out:
        return []
    return [f for f in out.splitlines() if f]


def remove_path(path):
    shell("rm", "-rf", path)


# 자동화가 기기에 남기는 파일: 앱 자동 백업(Download/경조사장부)
TEST_LEFTOVERS = ["/sdcard/Download/경조사장부"]


def cleanup_device():
    """실행이 끝난 뒤 기기에 쌓인 것을 정리한다.
    에뮬레이터 디스크 파일(qcow2)은 한 번 커지면 줄지 않으므로, 기기 안에 쌓이지 않게 하는 것이 중요하다"""
    for path in TEST_LEFTOVERS:
        remove_path(path)
    shell("pm", "trim-caches", "999G")   # 모든 앱의 캐시 비우기
    adb("logcat", "-c")                  # 로그 버퍼 비우기
