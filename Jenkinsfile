pipeline {
    agent { label 'linux' }
    options {
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }
    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }
        stage('Install') {
            steps {
                sh '''
                    python3.12 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/python -m playwright install chromium
                '''
            }
        }
        stage('Regression') {
            steps {
                sh '.venv/bin/python -m pytest -n 2 --junitxml=artifacts/junit.xml'
            }
        }
        stage('Deliver tested suite') {
            when { branch 'main' }
            steps {
                sh 'git archive --format=zip --prefix=playwright-api-bdd/ -o orders-suite.zip HEAD'
                archiveArtifacts artifacts: 'orders-suite.zip', fingerprint: true
            }
        }
    }
    post {
        always {
            junit testResults: 'artifacts/junit.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'artifacts/**', allowEmptyArchive: true
        }
    }
}
