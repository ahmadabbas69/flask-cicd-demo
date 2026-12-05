# Flask CI/CD Demo

A small Flask API with a Jenkins pipeline. One `git push` tests the code, builds a Docker image, pushes it to Docker Hub and deploys it to Kubernetes (Minikube).

```
git push  ->  GitHub  ->  Jenkins  ->  Docker Hub  ->  Kubernetes
```

## 1. The app

| Endpoint | Response |
|---|---|
| `/` | Hello message with the version |
| `/health` | `{"status": "ok"}` |
| `/api/items` | List of 4 tools |

## 2. Files

| File | What it is |
|---|---|
| `app.py` | The Flask API |
| `test_app.py` | 3 pytest tests |
| `requirements.txt` | Python packages |
| `Dockerfile` | Packs the app into an image |
| `k8s/deployment.yaml` | Runs 2 copies of the app |
| `k8s/service.yaml` | Opens the app on port 30080 |
| `Jenkinsfile` | The pipeline |

## 3. The pipeline

| Stage | What it does |
|---|---|
| Checkout | Gets the code from GitHub |
| Install and Test | Installs packages and runs pytest |
| Build Docker Image | Builds `syedahmadabbbas/flask-cicd-demo:<build number>` |
| Push Image | Pushes the image to Docker Hub |
| Deploy to Kubernetes | Applies `k8s/` and waits for the rollout |
| Notify | Prints SUCCESS or FAILURE with the build number |

If a stage fails, the next stages are skipped, so broken code is never deployed.

## 4. What you need

- Windows, Git, Python, Java 17+
- Docker Desktop, Minikube, kubectl
- Jenkins with the Pipeline, Git and Credentials Binding plugins
- GitHub and Docker Hub accounts (with a Docker Hub access token)

## 5. Setup

**Start the tools**

```powershell
minikube start
cd C:\jenkins
java -jar jenkins.war --httpPort=8080
```

**In Jenkins (http://localhost:8080)**

1. Add a credential: Username with password, your Docker Hub username and token, ID `dockerhub`.
2. Create a Pipeline job named `flask-cicd`.
3. Set Definition to *Pipeline script from SCM*, SCM to *Git*, add this repository's URL, branch `*/main`, script path `Jenkinsfile`.
4. Click **Build Now**. After that, Jenkins checks GitHub every minute and builds new commits by itself.

## 6. Open the app

```powershell
kubectl get pods
kubectl port-forward svc/flask-service 30080:80
```

Open http://localhost:30080. After each deployment, stop the port-forward (`Ctrl+C`), run it again and refresh.

## 7. Demo

**Normal change:** edit the message in `app.py`, then push.

```powershell
git status
git add .
git commit -m "new version"
git push
```

Jenkins starts a build, every stage turns green, and the app shows the new message.

**Failing test:** change `== 4` to `== 5` in `test_app.py` and push. The pipeline stops at *Install and Test* and nothing is deployed. Change it back and push to fix it.

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| Push stage: unauthorized | Check the credential ID is `dockerhub` and the token is valid |
| Deploy stage: connection refused | Run `minikube start` |
| Build Docker Image fails | Start Docker Desktop and wait for *Engine running* |
| App shows the old version | Restart the port-forward, then `Ctrl+F5` |
| No build after a push | Wait one minute, or click **Build Now** |

## 9. Security

- Never commit tokens or passwords. Keep the Docker Hub token only in Jenkins Credentials.
- Run `git status` before every commit.
