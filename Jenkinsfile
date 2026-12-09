pipeline {

    agent any

    environment {
        DOCKERHUB_REPO = 'yourdockerhubusername/flask-trivy-demo'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
        IMAGE_NAME = "${DOCKERHUB_REPO}:${IMAGE_TAG}"
        TRIVY_IMAGE = 'aquasec/trivy:latest'
    }

    stages {

        stage('Git Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Docker Image...'

                sh '''
                    docker build -t ${IMAGE_NAME} .
                    docker tag ${IMAGE_NAME} ${DOCKERHUB_REPO}:latest
                '''
            }
        }

        stage('Trivy Security Scan') {
            steps {
                echo 'Scanning Docker Image with Trivy...'

                sh '''
                    docker run --rm \
                      -v /var/run/docker.sock:/var/run/docker.sock \
                      -v "$WORKSPACE:/work" \
                      -w /work \
                      ${TRIVY_IMAGE} image \
                      --scanners vuln \
                      --exit-code 0 \
                      --format json \
                      --output trivy-report.json \
                      ${IMAGE_NAME}
                '''

                echo 'Trivy JSON report generated.'
            }
        }

        stage('Security Gate') {
            steps {
                echo 'Checking HIGH and CRITICAL vulnerabilities...'

                sh '''
                    docker run --rm \
                      -v /var/run/docker.sock:/var/run/docker.sock \
                      ${TRIVY_IMAGE} image \
                      --scanners vuln \
                      --severity HIGH,CRITICAL \
                      --exit-code 1 \
                      ${IMAGE_NAME}
                '''

                echo 'Security Gate Passed!'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {

                    sh '''
                        echo "$DOCKERHUB_TOKEN" | docker login \
                          -u "$DOCKERHUB_USER" \
                          --password-stdin

                        docker push ${IMAGE_NAME}
                        docker push ${DOCKERHUB_REPO}:latest

                        docker logout
                    '''
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts(
                artifacts: 'trivy-report.json',
                allowEmptyArchive: true
            )

            echo 'Jenkins Pipeline Execution Completed.'
        }

        success {
            echo 'SUCCESS: Image scanned and pushed to Docker Hub.'
        }

        failure {
            echo 'FAILED: Pipeline stopped. Check Trivy security report.'
        }
    }
}
