from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return jsonify(message="Hello from Jenkins CI/CD pipeline! Version 1")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/items")
def items():
    return jsonify(items=["Git", "Jenkins", "Docker", "Kubernetes"])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
