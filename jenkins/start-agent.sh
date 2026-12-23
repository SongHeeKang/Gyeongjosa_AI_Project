#!/bin/bash
# 이 맥을 Jenkins 에이전트 'mac-android' 로 연결한다 (백그라운드). 에뮬레이터 · Appium · adb 는 이 맥에서 돈다.
cd "$(dirname "$0")"
source .env
URL="http://localhost:$JENKINS_PORT"
PID_FILE="$AGENT_DIR/agent.pid"
mkdir -p "$AGENT_DIR"

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "에이전트가 이미 연결되어 있어요 (PID $(cat "$PID_FILE"))"
  exit 0
fi

# 빌드에서 쓰는 도구들 (appium · allure · adb · emulator · flutter · node)
export ANDROID_HOME="$HOME/Library/Android/sdk"
# 순서 중요: homebrew 가 먼저 (nvm 쪽에는 옛 Appium 1.x 가 있어 앞에 두면 그게 실행된다)
NODE_BIN="$(ls -d "$HOME"/.nvm/versions/node/*/bin 2>/dev/null | tail -1)"
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$HOME/fvm/default/bin:${NODE_BIN:+$NODE_BIN:}$PATH"
JAVA="$(/usr/libexec/java_home -v 21 2>/dev/null || /usr/libexec/java_home -v 17)/bin/java"

curl -sf -o "$AGENT_DIR/agent.jar" "$URL/jnlpJars/agent.jar" || { echo "Jenkins($URL)에 접속할 수 없어요"; exit 1; }
SECRET=$(curl -sf -u "$JENKINS_ADMIN_ID:$JENKINS_ADMIN_PASSWORD" "$URL/computer/mac-android/jenkins-agent.jnlp" \
         | grep -o '[0-9a-f]\{64\}' | head -1)
[ -n "$SECRET" ] || { echo "에이전트 secret 을 받지 못했어요 (계정 · 노드 이름 확인)"; exit 1; }

nohup "$JAVA" -jar "$AGENT_DIR/agent.jar" -url "$URL/" -name mac-android -secret "$SECRET" \
      -webSocket -workDir "$AGENT_DIR" > "$AGENT_DIR/agent.log" 2>&1 &
echo $! > "$PID_FILE"
echo "에이전트 연결 중 (PID $!, 로그: $AGENT_DIR/agent.log)"
