import cv2
import time
import threading
import Jetson.GPIO as GPIO
import jetson_inference
import jetson_utils
from flask import Flask, Response
import signal
import numpy as np

# ========== GPIO SETUP ==========
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

IN1 = 13
IN2 = 19
IN3 = 20
IN4 = 21

GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)

motor_lock = threading.Lock()

def avancer():
    with motor_lock:
        GPIO.output(IN1, GPIO.HIGH)
        GPIO.output(IN2, GPIO.LOW)
        GPIO.output(IN3, GPIO.HIGH)
        GPIO.output(IN4, GPIO.LOW)

def reculer():
    with motor_lock:
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.HIGH)
        GPIO.output(IN3, GPIO.LOW)
        GPIO.output(IN4, GPIO.HIGH)

def arreter():
    with motor_lock:
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.LOW)
        GPIO.output(IN3, GPIO.LOW)
        GPIO.output(IN4, GPIO.LOW)

def tourner_droite():
    with motor_lock:
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.HIGH)
        GPIO.output(IN3, GPIO.HIGH)
        GPIO.output(IN4, GPIO.LOW)

def tourner_gauche():
    with motor_lock:
        GPIO.output(IN1, GPIO.HIGH)
        GPIO.output(IN2, GPIO.LOW)
        GPIO.output(IN3, GPIO.LOW)
        GPIO.output(IN4, GPIO.HIGH)

# ========== FLASK SETUP ==========
app = Flask(__name__)

# Capture vidéo avec OpenCV
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Erreur : caméra non détectée")
    exit()

# Réseau de détection Jetson
net = jetson_inference.detectNet("ssd-mobilenet-v2", threshold=0.5)

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <title>Flux Vidéo avec Détection AI</title>
        <style>
            body {
                margin: 0;
                padding: 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f0f2f5;
                display: flex;
                flex-direction: column;
                align-items: center;
            }

            h1 {
                margin-top: 40px;
                color: #333;
                font-size: 2.5em;
                text-align: center;
            }

            img {
                margin: 30px auto;
                max-width: 90%;
                border-radius: 12px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            }
        </style>
    </head>
    <body>
        <h1>Flux Vidéo avec Détection AI</h1>
        <img src="/video_feed" alt="Flux vidéo en direct avec AI">
    </body>
    </html>
'''

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), 
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# ========== STREAMING AVEC BOITES DE DÉTECTION ==========
def generate_frames():
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Erreur de capture")
            break

        # Convertir en RGBA pour Jetson
        rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA).astype(np.float32)
        img_cuda = jetson_utils.cudaFromNumpy(rgba)

        # Détection
        detections = net.Detect(img_cuda, frame.shape[1], frame.shape[0])

        # Dessin des objets détectés
        for det in detections:
            x1, y1 = int(det.Left), int(det.Top)
            x2, y2 = int(det.Right), int(det.Bottom)
            label = net.GetClassDesc(det.ClassID)
            conf = det.Confidence

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{label} ({int(conf * 100)}%)", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # Encodage JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n\r\n')

# ========== MOUVEMENT AUTONOME EN BOUCLE ==========
def loop_square_forever():
    while True:
        for i in range(4):
            print(f"[Carré] Segment {i+1}")
            move_forward_and_avoid(4)
            arreter()
            time.sleep(0.5)
            print("[Carré] Tourner à droite")
            tourner_droite()
            time.sleep(1)
        arreter()
        print("[Carré] Boucle terminée — redémarrage")
        time.sleep(1)

def move_forward_and_avoid(duration):
    start_time = time.time()
    while time.time() - start_time < duration:
        ret, frame = cap.read()
        if not ret:
            continue

        rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA).astype(np.float32)
        img_cuda = jetson_utils.cudaFromNumpy(rgba)
        detections = net.Detect(img_cuda, frame.shape[1], frame.shape[0])

        if detections:
            print("[Obstacle] Évitement...")
            arreter()
            time.sleep(0.5)
            avoid_obstacle()
            start_time = time.time()
            break

        avancer()
        time.sleep(0.1)
    arreter()

def avoid_obstacle():
    reculer()
    time.sleep(1)
    tourner_droite()
    time.sleep(1)
    avancer()
    time.sleep(1)
    tourner_gauche()
    time.sleep(1)
    avancer()
    time.sleep(1)
    arreter()
    time.sleep(2)

# ========== GESTION SIGINT ==========
def shutdown(signal, frame):
    print("Extinction...")
    arreter()
    GPIO.cleanup()
    cap.release()
    exit(0)

signal.signal(signal.SIGINT, shutdown)

# ========== LANCEMENT ==========
if __name__ == '__main__':
    # Démarrage du thread autonome
    threading.Thread(target=loop_square_forever).start()

    # Serveur Flask pour flux vidéo
    app.run(host='0.0.0.0', port=5000)