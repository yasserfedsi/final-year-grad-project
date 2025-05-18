from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from firebase_admin import credentials, auth
from dotenv import load_dotenv
from flask_cors import CORS
import firebase_admin
import os

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
CORS(app)

# Initialize Firebase Admin SDK with your service account json file
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)


@app.route("/firebase-config")
def firebase_config():
    config = {
        "apiKey": os.getenv("FIREBASE_API_KEY"),
        "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN"),
        "projectId": os.getenv("FIREBASE_PROJECT_ID"),
        "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET"),
        "messagingSenderId": os.getenv("FIREBASE_MESSAGING_SENDER_ID"),
        "appId": os.getenv("FIREBASE_APP_ID"),
    }
    return jsonify(config)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/test")
def test():
    return render_template("test.html")


@app.route("/verify_token", methods=["POST"])
def verify_token():
    id_token = request.json.get("idToken")
    if not id_token:
        return jsonify({"error": "Missing token"}), 400
    try:
        decoded_token = auth.verify_id_token(id_token)
        uid = decoded_token["uid"]
        session["user"] = uid
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 401


@app.route("/camera")
def camera():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("camera.html")


@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
