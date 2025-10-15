# 🚦 IntelliTraffic: AI-Powered Adaptive Traffic Signal Management System - Quick Start Guide

## ⚡ Quick Run (3 Steps)

### 1️⃣ Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 2️⃣ Navigate to Code Folder

```powershell
cd "Project Code Files"
```

### 3️⃣ Run the System

```powershell
python run_traffic_analysis.py
```

---

## 📊 What You'll Get

✅ **Real-time video analysis** of 4 traffic feeds  
✅ **Vehicle detection & tracking** (5 classes)  
✅ **Speed estimation** in km/h  
✅ **Dynamic green light timing** recommendations  
✅ **Output video** with annotations  
✅ **CSV statistics report** with detailed counts

---

## 🎥 Output Files

After running, check for:

- `traffic_analysis_[timestamp].mp4` - Annotated video
- `traffic_stats_[timestamp].csv` - Detailed statistics

---

## 🛠️ Troubleshooting

**Problem:** `ModuleNotFoundError`  
**Solution:** Install packages in venv:

```powershell
pip install ultralytics opencv-python numpy pandas
```

**Problem:** Slow processing  
**Solution:** Normal on CPU. Expected ~1.7 FPS (18s per video second)

**Problem:** No display window  
**Solution:** Press 'q' during processing or wait for completion

---

## 📁 Key Files

- `run_traffic_analysis.py` - Main script
- `runs/detect/train4/weights/best.pt` - Trained model
- `videos/` - Input traffic videos
- `PROJECT_SUMMARY.md` - Detailed documentation

---

## 🎯 Green Light Algorithm

```
Green Time = 10 + (Vehicles × 0.2) + (Avg Speed × 0.02)
Maximum: 60 seconds
```

**Example:**

- 206 vehicles @ 57 km/h → 52 seconds green light ✅

---

## 📞 Need Help?

See `PROJECT_SUMMARY.md` for complete documentation.

**Project:** IntelliTraffic - AI-Powered Adaptive Traffic Signal Management System  
**Last Run:** October 15, 2025 ✅  
**Status:** Working perfectly! 🎉
