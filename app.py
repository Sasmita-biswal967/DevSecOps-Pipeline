from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello! Flask application running with Jenkins and Trivy."

@app.route("/health")
def health():
    return {"status": "healthy"}
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
