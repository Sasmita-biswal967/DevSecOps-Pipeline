pipeline {

    agent any

    environment {
        DOCKERHUB_REPO = 'YOUR_DOCKERHUB_USERNAME/flask-trivy-demo'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
        IMAGE_NAME = "${DOCKERHUB_REPO}:${IMAGE_TAG}"
        TRIVY_IMAGE = 'aquasec/trivy:latest'
    }

    stages {

        // Stage 1: Checkout code from GitHub
        stage('Git Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/YOUR_GITHUB_USERNAME/trivy-jenkins-demo.git'
            }
        }

        // Stage 2: Build Docker Image
        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build -t ${IMAGE_NAME} .
                    docker tag ${IMAGE_NAME} ${DOCKERHUB_REPO}:latest
                '''
            }
        }

        // Stage 3: Scan Docker Image using Trivy
        stage('Trivy Security Scan') {
            steps {
                sh '''
                    docker run --rm \
                    -v /var/run/docker.sock:/var/run/docker.sock \
                    ${TRIVY_IMAGE} image \
                    --scanners vuln \
                    --severity HIGH,CRITICAL \
                    --exit-code 1 \
                    ${IMAGE_NAME}
                '''
            }
        }

        // Stage 4: Push Image to Docker Hub
        stage('Push to Docker Hub') {
            steps {

                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {

                    sh '''
                        echo "$DOCKER_TOKEN" | docker login \
                        -u "$DOCKER_USER" \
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
        success {
            echo 'SUCCESS: Image scanned and pushed to Docker Hub!'
        }

        failure {
            echo 'FAILED: Check Jenkins console output and Trivy scan results.'
        }

        always {
            echo 'Jenkins Pipeline Execution Completed.'
        }
    }
}
