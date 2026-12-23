# Jenkins controller (Docker). 테스트 자체는 맥 에이전트(mac-android)에서 돈다.
FROM jenkins/jenkins:lts-jdk21
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
