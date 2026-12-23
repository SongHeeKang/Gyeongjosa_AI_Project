#!/bin/bash
# Jenkins(도커) 설치 · 실행 + 이 맥을 에이전트로 연결. 다시 실행해도 된다(설정 반영).
cd "$(dirname "$0")"
set -e

if [ ! -f .env ]; then
  cat > .env <<ENV
JENKINS_PORT=8090
JENKINS_ADMIN_ID=admin
JENKINS_ADMIN_PASSWORD=$(openssl rand -hex 12)
PROJECT_DIR=$(cd .. && pwd)
AGENT_DIR=$HOME/.jenkins-agent
ENV
  chmod 600 .env
  echo "관리자 계정을 만들었어요: jenkins/.env"
fi
source .env

docker info >/dev/null 2>&1 || { echo "Docker Desktop 을 먼저 켜 주세요"; exit 1; }
docker compose up -d --build

echo "Jenkins 켜지는 중..."
for _ in $(seq 1 90); do
  curl -sf -o /dev/null "http://localhost:$JENKINS_PORT/login" && break
  sleep 2
done
curl -sf -o /dev/null "http://localhost:$JENKINS_PORT/login" || { echo "Jenkins가 켜지지 않았어요: docker logs gyeongjosa-jenkins"; exit 1; }

./start-agent.sh
echo
echo "Jenkins: http://localhost:$JENKINS_PORT  (계정: $JENKINS_ADMIN_ID / 비밀번호: jenkins/.env)"
