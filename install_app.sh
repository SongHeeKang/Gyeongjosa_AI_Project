#!/bin/bash
# 테스트 대상 앱(../gyeongjosa-book)을 debug APK로 빌드해 연결된 기기(에뮬레이터)에 설치한다.
# debug 빌드에만 설정 > '테스트 전용' 메뉴(isPro · 더미데이터 등)가 있어 자동화는 debug APK를 쓴다.
cd "$(dirname "$0")"
APP_DIR="${APP_PROJECT_DIR:-../gyeongjosa-book}"
set -e
(cd "$APP_DIR" && flutter build apk --debug)
adb ${DEVICE_NAME:+-s $DEVICE_NAME} install -r "$APP_DIR/build/app/outputs/flutter-apk/app-debug.apk"
echo "설치 완료"
