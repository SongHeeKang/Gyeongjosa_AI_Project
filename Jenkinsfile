// 경조사 장부 앱 자동화 파이프라인
// Jenkins(도커) → 맥 에이전트 'mac-android' 에서 이 프로젝트 폴더 그대로 실행한다.
// 에뮬레이터 · Appium 은 allure-behave-run.sh 가 필요할 때 켜고, 끝나거나 중단되면 끈다.
// @PROJECT_DIR@ 은 Jenkins가 Job을 만들 때 프로젝트 경로로 바꾼다 (jenkins/casc/jenkins.yaml).
pipeline {
    agent {
        node {
            label 'mac-android'
            customWorkspace '@PROJECT_DIR@'
        }
    }
    parameters {
        string(name: 'TARGET', defaultValue: 'features',
               description: '실행할 feature 파일 또는 폴더 (예: features/home.feature)')
        string(name: 'TAGS', defaultValue: '',
               description: '태그로 고르기 (예: @TC-REC-003, -slow). 비우면 전체')
        booleanParam(name: 'BUILD_APP', defaultValue: false,
                     description: '../gyeongjosa-book 을 debug APK로 새로 빌드해 이번 실행에만 설치 (에뮬레이터는 읽기 전용이라 끝나면 원래 앱으로 돌아감)')
    }
    options {
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '10'))  // 디스크가 쌓이지 않게
        disableConcurrentBuilds()                                                     // 에뮬레이터는 하나
        timeout(time: 90, unit: 'MINUTES')
        timestamps()
    }
    stages {
        stage('준비') {
            steps {
                sh label: 'Python 가상환경 · 패키지 준비', script: '''
                    [ -x .venv/bin/python ] || python3 -m venv .venv
                    .venv/bin/pip install -q -r requirements.txt
                '''
            }
        }
        stage('앱 빌드') {
            when { expression { params.BUILD_APP } }
            steps {
                sh label: '앱 debug APK 빌드', script: 'cd "${APP_PROJECT_DIR:-../gyeongjosa-book}" && flutter build apk --debug'
            }
        }
        stage('자동화') {
            environment {
                REINSTALL_APP = "${params.BUILD_APP ? '1' : ''}"
            }
            steps {
                script {
                    def rc = sh(label: '에뮬레이터 · Appium 켜기 → behave 실행 → 끄기', returnStatus: true, script: '''
                        set -- ${TARGET:-features}
                        [ -n "$TAGS" ] && set -- "--tags=$TAGS" "$@"
                        ./allure-behave-run.sh "$@"
                    ''')
                    if (rc == 1) {
                        unstable('실패한 시나리오가 있어요')
                    } else if (rc != 0) {
                        error("자동화가 끝까지 수행되지 않았어요 (종료 코드 ${rc})")
                    }
                }
            }
        }
    }
    post {
        always {
            // 중단(Abort)돼도 맥에서는 실행 스크립트가 남을 수 있어 직접 멈춘다 → 스크립트가 behave · Appium · 에뮬레이터를 끈다
            sh label: '중단된 실행 정리', script: '''
                if [ -f logs/run.pid ] && kill -0 "$(cat logs/run.pid)" 2>/dev/null; then
                    echo "실행 중인 자동화를 멈춥니다"
                    kill -TERM "$(cat logs/run.pid)"
                    for i in $(seq 1 90); do [ -f logs/run.pid ] || break; sleep 1; done
                fi
            '''
            script {
                // 끝까지 돈 실행만 테스트케이스 엑셀에 반영 (중단된 실행의 '실패'가 들어가지 않게)
                if (currentBuild.currentResult != 'ABORTED') {
                    sh label: '테스트케이스 엑셀에 결과 반영', script: '[ -f test_result.json ] && .venv/bin/python tools/update_tc_result.py || true'
                }
            }
            allure includeProperties: false, results: [[path: 'reports/allure-results']]
            archiveArtifacts allowEmptyArchive: true,
                artifacts: 'test_result.json, testcases/*.xlsx, logs/*.log, reports/screenshots/**'
        }
    }
}
