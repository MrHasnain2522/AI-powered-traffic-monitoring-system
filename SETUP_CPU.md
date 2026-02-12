# CPU-Only Setup for YOLOv12 Helmet Detection System

## Changes Made

### 1. Forced CPU Usage
- **File**: `detection.py`
- **Changes**:
  - Changed line 44-45 to force CPU usage: `device = "cpu"`
  - Added `device="cpu"` parameter to all `model.predict()` calls
  - Removed GPU detection logic

### 2. Environment Setup
- Created `requirements.txt` with CPU-only PyTorch packages
- All GPU/CUDA dependencies removed

## Installation Instructions

### Step 1: Activate Virtual Environment
```powershell
cd C:\Users\T L S\Flask\tf_env\FYP
.\env\Scripts\Activate.ps1
```

### Step 2: Install CPU-Only Dependencies
```powershell
pip install -r requirements.txt
```

Or install packages individually:
```powershell
pip install Flask==3.0.0
pip install opencv-python==4.8.1.78
pip install ultralytics==8.3.0
pip install torch==2.1.0
pip install torchvision==0.16.0
pip install numpy==1.24.3
pip install pandas==2.0.3
pip install matplotlib==3.7.2
pip install soundfile==0.12.1
```

### Step 3: Run the Application
```powershell
python app.py
```

## Important Notes

1. **CPU Only**: This setup is configured to use CPU only. No GPU/CUDA dependencies.
2. **YOLOv12 Compatible**: Uses Ultralytics 8.3.0 which supports YOLOv12 models.
3. **Model File**: Ensure `best.pt` is present in the project directory.
4. **Performance**: CPU inference will be slower than GPU but will work on any machine.

## Code Changes Summary

### detection.py
- Line 44-45: Force CPU device selection
- Line 62: Add device="cpu" to image prediction
- Line 127: Add device="cpu" to video prediction

## Switching Back to GPU (if needed)

If you want to use GPU in the future:
1. Uninstall CPU PyTorch:
   ```powershell
   pip uninstall torch torchvision
   ```
2. Install CUDA-enabled PyTorch:
   ```powershell
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```
3. Update detection.py line 44-45:
   ```python
   device = 0 if torch.cuda.is_available() else "cpu"
   ```
4. Remove `device="cpu"` from predict() calls

## Verification

To verify CPU-only setup:
```python
import torch
print(torch.cuda.is_available())  # Should print False
print(torch.__version__)          # Should show version installed
```

