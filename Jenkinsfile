pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'syedahmadabbbas'
        IMAGE          = "${DOCKERHUB_USER}/flask-cicd-demo"
        TAG            = "${env.BUILD_NUMBER}"
        DOCKER_CREDS   = credentials('dockerhub')
    }

    triggers {
        pollSCM('* * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Stage 1: pulling code from GitHub'
                checkout scm
            }
        }

        stage('Install and Test') {
            steps {
                echo 'Stage 2: installing dependencies and running unit tests'
                bat 'python -m venv venv'
                bat 'venv\\Scripts\\python -m pip install -r requirements.txt'
                bat 'venv\\Scripts\\python -m pytest -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Stage 3: building the Docker image'
                bat 'docker build -t %IMAGE%:%TAG% .'
            }
        }

        stage('Push Image') {
            steps {
                echo 'Stage 4: pushing the image to Docker Hub'
                bat 'echo %DOCKER_CREDS_PSW%| docker login -u %DOCKER_CREDS_USR% --password-stdin'
                bat 'docker push %IMAGE%:%TAG%'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                echo 'Stage 5: deploying to Kubernetes'
                powershell '(Get-Content k8s/deployment.yaml) -replace "IMAGE_PLACEHOLDER", "${env:IMAGE}:${env:TAG}" | Set-Content k8s/deployment.yaml'
                bat 'kubectl apply -f k8s/'
                bat 'kubectl rollout status deployment/flask-api --timeout=120s'
            }
        }
    }

    post {
        success {
            echo "SUCCESS: build ${env.BUILD_NUMBER} deployed as ${IMAGE}:${TAG}"
        }
        failure {
            echo "FAILURE: build ${env.BUILD_NUMBER} failed, check the red stage"
        }
    }
}
