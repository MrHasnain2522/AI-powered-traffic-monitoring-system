from flask import Flask, render_template, request, redirect, url_for, session
import os
import time
import sqlite3
from detection import detect_image, detect_video, generate_dashboard
from functools import wraps

app = Flask(__name__)
app.secret_key = "fyp_admin_secret"  # Required for admin login session

# --- Folders ---
UPLOAD_FOLDER = "static/uploads"
OUTPUT_FOLDER = "static/outputs"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

DB_NAME = "fyp_results.db"

# ---------------- DECORATORS ---------------- #
def admin_required(func):
    """Protect admin routes with login session"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return func(*args, **kwargs)
    return wrapper

# ---------------- PUBLIC ROUTES ---------------- #
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload_image", methods=["POST"])
def upload_image():
    file = request.files.get("image")
    if file:
        filename = f"{int(time.time())}_{file.filename}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        annotated, logs, alert = detect_image(filepath)

        return render_template(
            "results.html",
            image=annotated.replace("static/", ""),
            video=None,
            logs=logs,
            alert=alert.replace("static/", "") if alert else None
        )
    return redirect(url_for("index"))

@app.route("/upload_video", methods=["POST"])
def upload_video():
    file = request.files.get("video")
    if file:
        filename = f"{int(time.time())}_{file.filename}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        out_vid, logs, alert = detect_video(filepath)

        return render_template(
            "results.html",
            image=None,
            video=out_vid.replace("static/", ""),
            logs=logs,
            alert=alert.replace("static/", "") if alert else None
        )
    return redirect(url_for("index"))

@app.route("/dashboard")
def dashboard():
    summary, pie, bar = generate_dashboard()
    return render_template("dashboard.html", summary=summary, pie=pie, bar=bar)

@app.route("/records")
def records():
    """Public view of last 50 detections"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM detections ORDER BY id DESC LIMIT 50")
    rows = cur.fetchall()
    conn.close()
    return render_template("records.html", records=rows)

@app.route("/contact")
def contact():
    return render_template("contact.html")

# ---------------- ADMIN ROUTES ---------------- #
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Demo credentials
        if username == "admin" and password == "admin123":
            session["admin_logged_in"] = True
            return redirect(url_for("admin_panel"))
        else:
            error = "Invalid username or password!"

    return render_template("admin/login.html", error=error)

@app.route("/admin/panel")
@admin_required
def admin_panel():
    return render_template("admin/panel.html")

@app.route("/admin/records")
@admin_required
def admin_records():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM detections ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return render_template("admin/records.html", records=rows)

@app.route("/admin/delete/<int:id>")
@admin_required
def admin_delete(id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM detections WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_records"))

@app.route("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

# ---------------- RUN APP ---------------- #
if __name__ == "__main__":
    # Use host="0.0.0.0" to access from LAN
    app.run(debug=True)
