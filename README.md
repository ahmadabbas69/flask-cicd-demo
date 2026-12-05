Flask CI/CD Demo: Jenkins, Docker and Kubernetes

A small Flask REST API with a complete CI/CD pipeline. One git push makes Jenkins test the code, build a Docker image, push it to Docker Hub and deploy it to Kubernetes (Minikube).

How it works
git push -> GitHub -> Jenkins -> pytest -> docker build -> Docker Hub -> Kubernetes
Checkout: Jenkins downloads the code from GitHub.
Install and Test: creates a virtual environment, installs dependencies, runs pytest.
Build Docker Image: builds syedahmadabbbas/flask-cicd-demo:<build number>.
Push Image: logs in to Docker Hub with a stored credential and pushes the image.
Deploy to Kubernetes: puts the new image tag into k8s/deployment.yaml, runs kubectl apply and waits for the rollout.
Notify: the post block prints SUCCESS or FAILURE with the build number.

If any stage fails, the later stages are skipped, so broken code is never deployed.

Project files
File	Purpose
app.py	Flask API with 3 endpoints
test_app.py	3 pytest tests
requirements.txt	Python dependencies
Dockerfile	Packs the app into an image (python:3.12-slim)
k8s/deployment.yaml	Runs 2 copies (pods) of the app
k8s/service.yaml	NodePort service on port 30080
Jenkinsfile	The pipeline as code (Declarative, Windows bat steps)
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

Open http://localhost:5001, then remove it with docker rm -f test-app.

Jenkins setup
Start Minikube and Docker Desktop:
powershell
minikube start
kubectl get nodes
Start Jenkins and open http://localhost:8080:
powershell
cd C:\jenkins
java -jar jenkins.war --httpPort=8080
Add the credential: Manage Jenkins > Credentials > Global > Add Credentials
Kind: Username with password
Username: your Docker Hub username
Password: your Docker Hub access token
ID: dockerhub
Create the job: New Item > flask-cicd > Pipeline
Definition: Pipeline script from SCM
SCM: Git, with this repository's URL
Branch: */main
Script Path: Jenkinsfile
Click Build Now. The Jenkinsfile also polls GitHub every minute (pollSCM), so later pushes start builds automatically.
See the deployed app

With Minikube the app is reached through a port-forward:

powershell
kubectl get pods
kubectl port-forward svc/flask-service 30080:80

Open http://localhost:30080. After each new deployment, stop the port-forward (Ctrl+C), run it again and refresh the page.

Demo
Change the version text in app.py and push:
powershell
git status
git add .
git commit -m "new version"
git push
Watch Jenkins start a build by itself and turn each stage green.
Refresh the app to see the new message.
Failing test: change == 4 to == 5 in test_app.py and push. The pipeline stops at Install and Test and nothing is deployed. Change it back and push to fix it.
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
