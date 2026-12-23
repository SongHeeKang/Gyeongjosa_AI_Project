#!/bin/bash
# 자동화용 에뮬레이터 실행. 맥 디스크 · 메모리를 덜 쓰도록 옵션을 고정한다.
#   ./start_emulator.sh          테스트용으로 켜기 (기본: 읽기 전용 → 끄면 기기 변경이 모두 버려짐)
#   ./start_emulator.sh --keep   변경을 저장하며 켜기 (앱 새 버전을 '기본 상태'로 넣어 둘 때)
#   ./start_emulator.sh --wipe   기기 데이터를 지우고 새로 켜기 (변경 저장). 디스크 파일이 처음 크기로 돌아감
#
# 왜 읽기 전용인가:
#   기기 데이터는 맥의 userdata-qemu.img.qcow2 파일에 저장되는데, 기기 안에서 지운 공간을 맥에 돌려주지 않는다.
#   자동화는 시나리오마다 앱 데이터를 지우고(pm clear) 다시 쓰므로, 저장 모드로 돌리면 실행할 때마다 수 GB씩 커진다.
#   읽기 전용(-read-only)으로 켜면 실행 중 변경은 임시로만 쓰이고 끌 때 버려져, 파일 크기가 그대로 유지된다.
# 그 밖에:
# - RAM 4GB: 맥(16GB)에서 12GB를 주면 실행 중 맥의 스왑 파일이 커져 '시스템 데이터'가 늘어난다.
# - 스냅샷 없음: 끌 때마다 RAM 크기만큼의 스냅샷 파일이 생기는 것을 막는다.
AVD="${AVD_NAME:-TDevice}"
EMULATOR="${ANDROID_HOME:-$HOME/Library/Android/sdk}/emulator/emulator"
ARGS=(-avd "$AVD" -memory "${EMULATOR_RAM_MB:-4096}" -no-snapshot -no-boot-anim)
case "$1" in
  --wipe) ARGS+=(-wipe-data); echo "기기 데이터를 지우고 켭니다 (변경 저장) - $AVD" ;;
  --keep) echo "변경을 저장하며 켭니다 - $AVD" ;;
  *)      ARGS+=(-read-only); echo "읽기 전용으로 켭니다 (끄면 변경이 버려짐) - $AVD" ;;
esac
echo "에뮬레이터 실행: ${ARGS[*]}"
exec "$EMULATOR" "${ARGS[@]}"
