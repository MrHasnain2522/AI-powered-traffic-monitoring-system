import os
import cv2
import sqlite3
import numpy as np
import soundfile as sf
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime
from ultralytics import YOLO

# -----------------------
# Setup Folders
# -----------------------
os.makedirs("static/uploads", exist_ok=True)
os.makedirs("static/outputs", exist_ok=True)
os.makedirs("static/outputs/annotated", exist_ok=True)
os.makedirs("static/outputs/crops", exist_ok=True)
os.makedirs("static/outputs/violations", exist_ok=True)
os.makedirs("static/outputs/charts", exist_ok=True)
os.makedirs("static/outputs/alerts", exist_ok=True)

# -----------------------
# Database Setup
# -----------------------
conn = sqlite3.connect("fyp_results.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS detections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    cls_name TEXT,
    alert TEXT,
    image_path TEXT,
    crop_path TEXT
)
""")
conn.commit()

# -----------------------
# YOLO Lazy Loader (FIX)
# -----------------------
MODEL_PATH = "best.pt"
model = None

def load_model():
    global model
    if model is None:
        print("🔹 Loading YOLO model...")
        model = YOLO(MODEL_PATH)
        model.to("cpu")
        print("✅ YOLO loaded successfully")

# -----------------------
# Generate alert.wav
# -----------------------
if not os.path.exists("static/alert.wav"):
    sr = 44100
    t = np.linspace(0, 1, sr, False)
    tone = 0.5 * np.sin(2 * np.pi * 440 * t)
    sf.write("static/alert.wav", tone, sr)

# -----------------------
# Image Detection
# -----------------------
def detect_image(image_path):
    load_model()

    image = cv2.imread(image_path)
    results = model.predict(image, conf=0.25, iou=0.45, device="cpu", verbose=False)[0]
    annotated = results.plot()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ann_path = f"static/outputs/{ts}_annotated.jpg"
    cv2.imwrite(ann_path, annotated)

    outputs = []
    alert_path = None

    for box, cls in zip(results.boxes.xyxy, results.boxes.cls):
        cls_name = model.names[int(cls)]
        crop_path = None
        has_alert = False

        if "plate" in cls_name.lower():
            x1, y1, x2, y2 = map(int, box)
            crop = image[y1:y2, x1:x2]
            crop_path = f"static/outputs/plate_{ts}.jpg"
            cv2.imwrite(crop_path, crop)
            outputs.append("Plate detected")

        if "no_helmet" in cls_name.lower() or "without_helmet" in cls_name.lower():
            has_alert = True
            alert_path = "static/alert.wav"
            outputs.append("🚨 No helmet detected")

        cur.execute(
            "INSERT INTO detections (timestamp, cls_name, alert, image_path, crop_path) VALUES (?, ?, ?, ?, ?)",
            (ts, cls_name, "YES" if has_alert else "NO", ann_path, crop_path)
        )
        conn.commit()

    return ann_path, "\n".join(outputs) if outputs else "No detections", alert_path

# -----------------------
# Video Detection
# -----------------------
def detect_video(video_path):
    load_model()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    cap = cv2.VideoCapture(video_path)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out_path = f"static/outputs/{ts}_annotated.mp4"
    out = None

    outputs = []
    alert_path = None
    summary = {}

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model.predict(frame, conf=0.25, iou=0.45, device="cpu", verbose=False)[0]
        annotated = results.plot()

        if out is None:
            h, w = annotated.shape[:2]
            out = cv2.VideoWriter(out_path, fourcc, 20, (w, h))

        out.write(annotated)

        for box, cls in zip(results.boxes.xyxy, results.boxes.cls):
            cls_name = model.names[int(cls)]
            summary[cls_name] = summary.get(cls_name, 0) + 1
            has_alert = False
            crop_path = None

            if "plate" in cls_name.lower():
                x1, y1, x2, y2 = map(int, box)
                crop = frame[y1:y2, x1:x2]
                crop_path = f"static/outputs/plate_{ts}.jpg"
                cv2.imwrite(crop_path, crop)

            if "no_helmet" in cls_name.lower() or "without_helmet" in cls_name.lower():
                has_alert = True
                alert_path = "static/alert.wav"
                if "🚨 No helmet detected in video" not in outputs:
                    outputs.append("🚨 No helmet detected in video")

            cur.execute(
                "INSERT INTO detections (timestamp, cls_name, alert, image_path, crop_path) VALUES (?, ?, ?, ?, ?)",
                (ts, cls_name, "YES" if has_alert else "NO", out_path, crop_path)
            )
            conn.commit()

    cap.release()
    if out:
        out.release()

    summary_text = [f"{k}: {v}" for k, v in summary.items()]
    outputs.extend(summary_text)

    return out_path, "\n".join(outputs), alert_path

# -----------------------
# Dashboard
# -----------------------
def generate_dashboard():
    df = pd.read_sql_query("SELECT * FROM detections ORDER BY id DESC LIMIT 100", conn)

    pie_path = "static/outputs/pie_chart.png"
    bar_path = "static/outputs/bar_chart.png"

    if df.empty:
        for p in [pie_path, bar_path]:
            plt.figure()
            plt.text(0.5, 0.5, "No Data", ha="center", va="center")
            plt.axis("off")
            plt.savefig(p)
            plt.close()
        return "No data", pie_path, bar_path

    helmets = df[df["cls_name"].str.contains("helmet", case=False)]
    no_helmets = df[df["cls_name"].str.contains("no_helmet|without_helmet", case=False)]
    plates = df[df["cls_name"].str.contains("plate", case=False)]

    summary = f"""
Total: {len(df)}
Helmet: {len(helmets)}
No Helmet: {len(no_helmets)}
Plates: {len(plates)}
"""

    plt.figure()
    plt.pie([len(helmets), len(no_helmets)], labels=["Helmet", "No Helmet"], autopct="%1.1f%%")
    plt.savefig(pie_path)
    plt.close()

    plt.figure()
    df["cls_name"].value_counts().plot(kind="bar")
    plt.savefig(bar_path)
    plt.close()

    return summary, pie_path, bar_path
