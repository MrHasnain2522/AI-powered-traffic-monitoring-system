# AI Traffic Safety Detection System

An advanced AI-powered web application for real-time helmet detection and motorcycle license plate recognition using YOLOv12. This system helps monitor traffic violations, ensure safety compliance, and generate instant alerts for smart city management.

![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![YOLO](https://img.shields.io/badge/YOLO-v12-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 Features

- **🪖 Helmet Detection**: Automatically identify riders wearing or not wearing helmets with high accuracy
- **🏍️ Motorcycle License Plate Detection**: Extract and recognize motorcycle license plate numbers for traffic enforcement
- **⚠️ Violation Alerts**: Instant alerts for traffic violations with audio and visual notifications
- **📊 Analytics Dashboard**: Comprehensive data visualization and statistics for traffic analysis
- **📷 Image & Video Processing**: Support for both still images and video stream analysis
- **💾 Database Storage**: SQLite database for storing detection records and history
- **🎨 Modern UI**: Beautiful, responsive dark-themed interface

## 📋 Requirements

- Python 3.11 or higher
- CPU-only setup (no GPU required)
- Windows/Linux/MacOS

## 🛠️ Installation

### Step 1: Clone or Download the Project

```bash
cd path/to/your/project
```

### Step 2: Create Virtual Environment

**Windows:**
```powershell
python -m venv env
.\env\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv env
source env/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Place Model File

Ensure you have the YOLOv12 model file (`best.pt`) in the project root directory.

### Step 5: Run the Application

```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

## 📦 Project Structure

```
FYP/
├── app.py                  # Flask application main file
├── detection.py            # YOLO detection functions
├── requirements.txt        # Python dependencies
├── best.pt                 # YOLOv12 model file (required)
├── fyp_results.db          # SQLite database (auto-created)
├── static/
│   ├── css/               # Stylesheets
│   ├── js/                # JavaScript files
│   ├── uploads/           # Uploaded images/videos
│   └── outputs/           # Detection results
├── templates/             # HTML templates
│   ├── index.html         # Home page
│   ├── dashboard.html     # Analytics dashboard
│   ├── records.html       # Detection records
│   ├── results.html       # Detection results
│   └── contact.html       # About/Contact page
└── README.md              # This file
```

## 🎯 Usage

### Web Interface

1. **Upload Image**: Navigate to the home page and upload an image containing motorcycles
2. **Upload Video**: Upload a video file for frame-by-frame analysis
3. **View Dashboard**: Check statistics and charts showing detection patterns
4. **View Records**: Browse all detection history with timestamps

### API Endpoints

- `GET /` - Home page
- `POST /upload_image` - Upload and process image
- `POST /upload_video` - Upload and process video
- `GET /dashboard` - Analytics dashboard
- `GET /records` - Detection records
- `GET /contact` - About/Contact page

## ⚙️ Configuration

### Model Path
Edit `detection.py` line 45 to change model file path:
```python
model = YOLO("best.pt")  # Change path if needed
```

### Detection Thresholds
Modify confidence and IoU thresholds in `detection.py`:
```python
# Line 62 (Image detection)
results = model.predict(image, conf=0.25, iou=0.45, device="cpu", verbose=False)[0]

# Line 127 (Video detection)
results = model.predict(frame, conf=0.25, iou=0.45, device="cpu", verbose=False)[0]
```

### Database
The SQLite database (`fyp_results.db`) is automatically created with the following schema:
- `id`: Primary key
- `timestamp`: Detection timestamp
- `cls_name`: Class name (helmet, no_helmet, plate, etc.)
- `alert`: Alert status (YES/NO)
- `image_path`: Path to annotated image/video
- `crop_path`: Path to cropped license plate (if detected)

## 🔧 Technical Details

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 3.0.0 | Web framework |
| ultralytics | 8.3.0 | YOLOv12 models |
| torch | 2.1.0 | Deep learning (CPU) |
| torchvision | 0.16.0 | Computer vision utilities |
| opencv-python | 4.8.1.78 | Image/video processing |
| numpy | 1.24.3 | Numerical operations |
| pandas | 2.0.3 | Data analysis |
| matplotlib | 3.7.2 | Chart generation |
| soundfile | 0.12.1 | Audio processing |

### CPU-Only Setup

This project is configured for CPU-only inference (no GPU required). Key settings:
- `device = "cpu"` in `detection.py`
- All predictions use `device="cpu"` parameter
- Uses matplotlib 'Agg' backend for thread-safe chart generation

## 🐛 Troubleshooting

### Model Loading Errors

**Error**: `Can't get attribute 'A2C2f'`
- **Solution**: Ensure ultralytics version is 8.3.0 or higher
```bash
pip install --upgrade ultralytics
```

### Matplotlib Warnings

**Error**: `Starting a Matplotlib GUI outside of the main thread`
- **Solution**: Already fixed! The code uses 'Agg' backend for thread-safe operation

### Missing Dependencies

**Error**: `ModuleNotFoundError`
- **Solution**: Reinstall all dependencies
```bash
pip install -r requirements.txt
```

### Port Already in Use

**Error**: `Address already in use`
- **Solution**: Change port in `app.py`:
```python
app.run(debug=True, port=5001)
```

## 📊 Performance Notes

- **CPU Inference**: Processing time depends on CPU power (~2-10 seconds per image)
- **Video Processing**: Frame-by-frame analysis (slower for long videos)
- **Memory Usage**: ~500MB-1GB RAM usage during operation

## 🔐 Security Notes

- This is a development server. For production, use a production WSGI server like Gunicorn
- Do not expose this application to the internet without proper security measures
- Validate and sanitize all uploaded files in production

## 📝 License

This project is open source and available for educational purposes.

## 👤 Author

**Created by Hasnain**

## 🙏 Acknowledgments

- Ultralytics for YOLOv12
- Flask community
- OpenCV contributors

## 📞 Support

For issues, questions, or contributions, please refer to the project documentation or contact the author.

---

**Note**: Ensure you have the appropriate model file (`best.pt`) trained with YOLOv12 for this system to work properly.

