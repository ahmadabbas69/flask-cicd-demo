Flask CI/CD Demo
Jenkins · Docker · Kubernetes

A small Flask REST API with a complete CI/CD pipeline. One git push tests, builds, uploads and deploys the app automatically.

Table of contents
Overview
Architecture
Pipeline stages
Project structure
API endpoints
Requirements
Quick start
Jenkins setup
See the deployed app
Demo
Security notes
Troubleshooting
Future work
Overview

This project shows how a code change travels from a developer to a running application with no manual steps.

Tool	Role
Git and GitHub	Store the code. Every push starts the pipeline
Jenkins	Runs the pipeline written as code in the Jenkinsfile
pytest	Tests the code. A failed test stops the pipeline
Docker	Packs the app into an image
Docker Hub	Stores each image with a version tag
Kubernetes (Minikube)	Runs 2 copies of the app and updates them safely
Architecture
Developergit push
GitHub
Jenkins
pytest
Docker build
Docker Hub
KubernetesMinikube
Browserlocalhost:30080

Jenkins, Docker Desktop and Minikube run on one Windows laptop. GitHub and Docker Hub are online.

Pipeline stages
#	Stage	What it does	Fails when
1	Checkout	Downloads the code from GitHub	Wrong repository or branch
2	Install and Test	Creates a virtual environment, installs dependencies, runs pytest	A test fails
3	Build Docker Image	Builds syedahmadabbbas/flask-cicd-demo:<build number>	Dockerfile error
4	Push Image	Logs in with a stored credential and pushes to Docker Hub	Wrong token
5	Deploy to Kubernetes	Writes the new tag into k8s/deployment.yaml, runs kubectl apply and waits for the rollout	Cluster not running
6	Notify	The post block prints SUCCESS or FAILURE with the build number	

If any stage fails, the later stages are skipped, so broken code is never deployed.

Project structure
flask-cicd-demo/
├── app.py                  Flask API with 3 endpoints
├── test_app.py             3 pytest tests
├── requirements.txt        Python dependencies
├── Dockerfile              Packs the app (python:3.12-slim)
├── Jenkinsfile             The pipeline as code (Declarative, Windows bat steps)
└── k8s/
    ├── deployment.yaml     Runs 2 copies (pods) of the app
    └── service.yaml        NodePort service on port 30080
API endpoints
Endpoint	Response
/	Hello message with the version
/health	{"status": "ok"}
/api/items	List of 4 tools
Requirements
Windows with PowerShell
Git, Python 3.11 or newer, Java 17 or newer
Docker Desktop
Minikube and kubectl
Jenkins (jenkins.war) with the Pipeline, Git and Credentials Binding plugins
A GitHub account and a Docker Hub account (with an access token)
Quick start
Run the app and tests locally
powershell
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -m pytest -v
venv\Scripts\python app.py

Open http://localhost:5000

Run with Docker
powershell
docker build -t syedahmadabbbas/flask-cicd-demo:manual .
docker run -d -p 5001:5000 --name test-app syedahmadabbbas/flask-cicd-demo:manual

Open http://localhost:5001, then remove the container with docker rm -f test-app.

Jenkins setup

1. Start Minikube and Docker Desktop

powershell
minikube start
kubectl get nodes

2. Start Jenkins and open http://localhost:8080

powershell
cd C:\jenkins
java -jar jenkins.war --httpPort=8080

3. Add the Docker Hub credential Manage Jenkins > Credentials > Global > Add Credentials

Field	Value
Kind	Username with password
Username	Your Docker Hub username
Password	Your Docker Hub access token
ID	dockerhub

4. Create the job New Item > flask-cicd > Pipeline

Field	Value
Definition	Pipeline script from SCM
SCM	Git, with this repository's URL
Branch	*/main
Script Path	Jenkinsfile

5. Click Build Now. The Jenkinsfile also polls GitHub every minute (pollSCM), so later pushes start builds automatically.

See the deployed app

With Minikube the app is reached through a port-forward:

powershell
kubectl get pods
kubectl port-forward svc/flask-service 30080:80

Open http://localhost:30080

After each new deployment, stop the port-forward with Ctrl+C, run it again and refresh the page.

Demo

1. Normal change

powershell
git status
git add .
git commit -m "new version"
git push

Watch Jenkins start a build by itself and turn each stage green. Refresh the app to see the new message.

2. Failing test

Change == 4 to == 5 in test_app.py and push. The pipeline stops at Install and Test and nothing is deployed. Change it back and push to fix it.

Security notes
Never commit tokens or passwords. Keep them outside this folder and store the Docker Hub token only in Jenkins Credentials.
Run git status before every commit. GitHub push protection blocks pushes that contain tokens.
Jenkins runs on a laptop as the current user, which is fine for a lab but not for production.
Troubleshooting
Problem	Fix
Push stage: unauthorized	Check that the credential ID is dockerhub and the token is valid
Deploy stage: connection refused	Run minikube start and check kubectl get nodes
Build Docker Image fails	Open Docker Desktop and wait for Engine running
App shows the old version	Restart the port-forward and press Ctrl+F5
No build after a push	Wait one minute for polling, or click Build Now
