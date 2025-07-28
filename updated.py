from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for,
    jsonify,
    Response,
)
from firebase_admin import credentials, auth
from dotenv import load_dotenv
import firebase_admin
import os
import cv2
import time
import threading
import jetson_inference
import jetson_utils
import Jetson.GPIO as GPIO
import numpy as np

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = "fcdaed89e02a09484aec3733eaa048d50aac7fd59d21096a99a0ee96d56cb0e1"

# Firebase Admin
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

# GPIO setup
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
IN1, IN2, IN3, IN4 = 13, 19, 20, 21
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)
motor_lock = threading.Lock()

# Camera and Detection Net
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Camera not detected")
    exit()

net = jetson_inference.detectNet("ssd-mobilenet-v2", threshold=0.5)

# ========== ROUTES ==========
@app.route("/firebase-config")
def firebase_config():
    config = {
        "apiKey": "AIzaSyAT7pkfovRIcPjt-LTarmTJ6P5E4_Bx99c",
        "authDomain": "pfe-master2-3a254.firebaseapp.com",
        "projectId": "pfe-master2-3a254",
        "storageBucket": "pfe-master2-3a254.firebasestorage.app",
        "messagingSenderId": "787519468161",
        "appId": "1:787519468161:web:7e2a9a9b0d3e6947489380",
    }
    return jsonify(config)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/verify_token", methods=["POST"])
def verify_token():
    id_token = request.json.get("idToken")
    if not id_token:
        return jsonify({"error": "Missing token"}), 400
    try:
        decoded_token = auth.verify_id_token(id_token)
        session["user"] = decoded_token["uid"]
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 401


@app.route("/camera")
def camera():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("camera.html")


@app.route("/video_feed")
def video_feed():
    if "user" not in session:
        return redirect(url_for("index"))
    return Response(
        generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ========== VIDEO STREAMING ==========
def generate_frames():
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA).astype(np.float32)
        img_cuda = jetson_utils.cudaFromNumpy(rgba)
        detections = net.Detect(img_cuda, frame.shape[1], frame.shape[0])
        for det in detections:
            x1, y1 = int(det.Left), int(det.Top)
            x2, y2 = int(det.Right), int(det.Bottom)
            label = net.GetClassDesc(det.ClassID)
            conf = det.Confidence
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"{label} ({int(conf * 100)}%)",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2,
            )
        ret, buffer = cv2.imencode(".jpg", frame)
        if not ret:
            continue
        yield (
            b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
            + buffer.tobytes()
            + b"\r\n\r\n"
        )


# ========== START ==========
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
