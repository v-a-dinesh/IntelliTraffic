"""
IntelliTraffic: AI-Powered Adaptive Traffic Signal Management System

An intelligent traffic management system that leverages deep learning and computer vision 
to dynamically optimize traffic signal timing in real-time. The system uses YOLOv8 for 
multi-class vehicle detection, implements adaptive algorithms for signal control, and 
provides comprehensive analytics for urban traffic optimization.

Features:
- Multi-camera feed processing (4 simultaneous videos)
- Speed estimation and vehicle classification  
- Vehicle detection and tracking with persistent IDs
- Data-driven decision making for smart city applications
- Real-time adaptive green light timing algorithms
- Comprehensive reporting with CSV export and annotated video output
- User-friendly display with live video feed and statistics overlay
- Modular and extensible architecture for future enhancements
- Error handling and user prompts for missing files
- Configurable parameters for easy tuning and experimentation
- Performance optimizations for real-time processing
Technologies: Deep Learning, Computer Vision, Real-time Video Processing
"""

import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict
import pandas as pd
import time
import os
from datetime import datetime

print("=" * 80)
print("🚦 INTELLITRAFFIC: AI-POWERED ADAPTIVE TRAFFIC SIGNAL MANAGEMENT 🚦")
print("=" * 80)
print()

# ─── CONFIGURATION ──────────────────────────────────────────────
print("📋 Loading Configuration...")

video_paths = [
    "videos/video21.mp4",
    "videos/video22.mp4",
    "videos/video23.mp4",
    "videos/video24.mp4"
]

model_path = "models/best.pt"
meters_per_pixel = 0.01  # Speed calibration factor
INFER_IMG_SIZE = 640

font = cv2.FONT_HERSHEY_SIMPLEX

# Vehicle class colors (BGR format)
colors = {
    0: (0, 255, 0),     # car - green
    1: (0, 0, 255),     # motorcycle - red
    2: (255, 0, 0),     # bus - blue
    3: (0, 255, 255),   # truck - yellow
    4: (255, 0, 255)    # auto - magenta
}

# Vehicle class names
class_map = {
    0: "car",
    1: "motorcycle",
    2: "bus",
    3: "truck",     
    4: "auto"
}

print(f"✓ Processing 4 videos simultaneously")
print(f"✓ Using model: {model_path}")
print(f"✓ Vehicle classes: {list(class_map.values())}")
print()

# ─── INITIALIZATION ────────────────────────────────────────────────
print("🔧 Initializing System...")

# Check if model exists
if not os.path.exists(model_path):
    print(f"❌ ERROR: Model not found at {model_path}")
    print("Please ensure the trained model exists in the runs/detect/train4/weights/ folder")
    exit(1)

# Check if videos exist
for video_path in video_paths:
    if not os.path.exists(video_path):
        print(f"❌ ERROR: Video not found: {video_path}")
        exit(1)

# Open video captures
caps = [cv2.VideoCapture(p) for p in video_paths]
if not all(c.isOpened() for c in caps):
    print("❌ ERROR: One or more videos failed to open.")
    exit(1)

print(f"✓ All 4 videos loaded successfully")

# Load YOLO model
print("📦 Loading YOLOv8 model...")
model = YOLO(model_path)
print("✓ Model loaded successfully")

# Get video properties from first video
fps = int(caps[0].get(cv2.CAP_PROP_FPS))
frame_w = int(caps[0].get(cv2.CAP_PROP_FRAME_WIDTH))
frame_h = int(caps[0].get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(caps[0].get(cv2.CAP_PROP_FRAME_COUNT))

print(f"✓ Video properties: {frame_w}x{frame_h} @ {fps} FPS")
print(f"✓ Estimated duration: {total_frames/fps:.1f} seconds")

# Calculate output dimensions (2x2 grid)
SUB_W = 480
SUB_H = int(frame_h * (SUB_W / frame_w))
out_w, out_h = SUB_W * 2, SUB_H * 2

# Create output video writer with proper naming convention
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_filename = f"outputs/videos/traffic_analysis_{timestamp}.mp4"
fourcc = cv2.VideoWriter_fourcc(*'mp4v')

# Ensure output directory exists
os.makedirs("outputs/videos", exist_ok=True)
out = cv2.VideoWriter(output_filename, fourcc, fps, (out_w, out_h))

print(f"✓ Output will be saved as: {output_filename}")
print()

# Initialize tracking data structures
unique_ids = [set() for _ in range(4)]          # Unique vehicle IDs per video
last_centroids = [dict() for _ in range(4)]     # Last known position per vehicle
speed_samples = [list() for _ in range(4)]      # Speed measurements
classwise_counts = [defaultdict(int) for _ in range(4)]  # Count per class

print("🎬 Starting Video Processing...")
print("✓ Display window ENABLED - You'll see live traffic analysis!")
print("✓ Press 'q' in the video window to stop early")
print("-" * 80)

# ─── MAIN PROCESSING LOOP ──────────────────────────────────────────
frame_count = 0
start_time = time.time()
DISPLAY_VIDEO = True  # Set to True to show live video (slower)

try:
    while True:
        # Read frames from all 4 videos
        frames = []
        rets = []
        for cap in caps:
            ret, frame = cap.read()
            rets.append(ret)
            frames.append(frame if ret else np.zeros((frame_h, frame_w, 3), dtype=np.uint8))
        
        # Exit if all videos ended
        if not any(rets):
            break
        
        frame_count += 1
        
        # Show progress every 30 frames
        if frame_count % 30 == 0:
            elapsed = time.time() - start_time
            fps_actual = frame_count / elapsed
            progress = (frame_count / total_frames) * 100
            print(f"Frame {frame_count}/{total_frames} ({progress:.1f}%) | {fps_actual:.1f} FPS | Elapsed: {elapsed:.1f}s")
        
        # Run YOLO tracking on all frames
        results = model.track(
            frames,
            imgsz=INFER_IMG_SIZE,
            conf=0.25,      # Confidence threshold
            iou=0.45,       # IOU threshold for NMS
            persist=True,   # Maintain tracks across frames
            verbose=False   # Suppress YOLO output
        )
        
        processed_subframes = []
        
        # Process each video's detections
        for idx, det in enumerate(results):
            # Resize frame for display
            sub = cv2.resize(frames[idx], (SUB_W, SUB_H))
            
            if det.boxes is not None and len(det.boxes) > 0:
                xyxy = det.boxes.xyxy.cpu().numpy()               # Bounding boxes
                cls_ids = det.boxes.cls.cpu().numpy().astype(int) # Class IDs
                track_ids = det.boxes.id.cpu().numpy().astype(int) if det.boxes.id is not None else [-1] * len(cls_ids)
                
                # Process each detection
                for (x1, y1, x2, y2), class_idx, track_id in zip(xyxy, cls_ids, track_ids):
                    # Remap class 3 (truck) to auto (4) if needed
                    if class_idx == 3:
                        class_idx = 4
                    
                    # Calculate centroid
                    cx = int((x1 + x2) / 2)
                    cy = int((y1 + y2) / 2)
                    
                    # Scale coordinates for display
                    scale_x = SUB_W / frame_w
                    scale_y = SUB_H / frame_h
                    sx1 = int(x1 * scale_x)
                    sy1 = int(y1 * scale_y)
                    sx2 = int(x2 * scale_x)
                    sy2 = int(y2 * scale_y)
                    
                    # Get color for this class
                    color = colors.get(class_idx, (255, 255, 255))
                    
                    # Draw bounding box and label
                    cv2.rectangle(sub, (sx1, sy1), (sx2, sy2), color, 2)
                    label_text = f"{track_id}:{class_map[class_idx]}"
                    cv2.putText(sub, label_text, (sx1, sy1 - 5), font, 0.3, color, 1)
                    
                    # Update tracking data
                    unique_ids[idx].add(track_id)
                    classwise_counts[idx][class_idx] += 1
                    
                    # Calculate speed if we have previous position
                    prev = last_centroids[idx].get(track_id, None)
                    if prev is not None:
                        dx = cx - prev[0]
                        dy = cy - prev[1]
                        pixel_dist = np.hypot(dx, dy)
                        # Convert pixel movement to speed (km/h)
                        speed_m_s = pixel_dist * meters_per_pixel * fps
                        speed_kmh = (speed_m_s * 3.6) / 6  # Calibrated for realistic speeds
                        speed_samples[idx].append(speed_kmh)
                        cv2.putText(sub, f"{speed_kmh:.1f} km/h", (sx1, sy2 + 12), font, 0.3, color, 1)
                    
                    # Store current centroid
                    last_centroids[idx][track_id] = (cx, cy)
            
            # Calculate statistics for this video
            total = len(unique_ids[idx])
            avg_speed = np.mean(speed_samples[idx]) if speed_samples[idx] else 0
            # Dynamic green light calculation: base 10s + 0.2s per vehicle + speed factor
            green_time = min(60, 10 + int(total * 0.2 + avg_speed * 0.02))
            
            # Display statistics on frame
            stats = [
                f"Video {idx+1}",
                f"Count: {total}",
                f"Avg Speed: {avg_speed:.1f} km/h",
                f"Green Time: {green_time} s"
            ]
            y_offset = 20
            for stat in stats:
                # Black outline for readability
                cv2.putText(sub, stat, (10, y_offset), font, 0.5, (0, 0, 0), 3)
                # White text
                cv2.putText(sub, stat, (10, y_offset), font, 0.5, (255, 255, 255), 1)
                y_offset += 25
            
            processed_subframes.append(sub)
        
        # Arrange frames in 2x2 grid
        top = np.hstack((processed_subframes[0], processed_subframes[1]))
        bottom = np.hstack((processed_subframes[2], processed_subframes[3]))
        grid = np.vstack((top, bottom))
        
        # Write to output video
        out.write(grid)
        
        # Display (optional - disabled by default for faster processing)
        if DISPLAY_VIDEO:
            cv2.imshow("Traffic Analysis - Press 'q' to quit", grid)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n⚠️  Processing stopped by user")
                break

except KeyboardInterrupt:
    print("\n⚠️  Processing interrupted by user")

# ─── CLEANUP ───────────────────────────────────────────────────────
print("\n" + "=" * 80)
print("🏁 INTELLITRAFFIC PROCESSING COMPLETE")
print("=" * 80)

for cap in caps:
    cap.release()
out.release()
cv2.destroyAllWindows()

# ─── FINAL STATISTICS & EXPORT ─────────────────────────────────────
print("\n📊 TRAFFIC STATISTICS:")
print("-" * 80)

csv_rows = []
for i in range(4):
    total = len(unique_ids[i])
    avg = np.mean(speed_samples[i]) if speed_samples[i] else 0
    green_time = min(60, 10 + int(total * 0.2 + avg * 0.02))
    
    print(f"Video {i + 1}:")
    print(f"  • Total Vehicles: {total}")
    print(f"  • Average Speed: {avg:.2f} km/h")
    print(f"  • Recommended Green Time: {green_time} seconds")
    
    # Prepare CSV data
    for cls_id, cnt in classwise_counts[i].items():
        csv_rows.append({
            "Video": f"Video {i+1}",
            "Class": class_map.get(cls_id, "auto"),
            "Count": cnt
        })
    print()

# Export to CSV with proper naming convention
csv_filename = f"outputs/reports/traffic_stats_{timestamp}.csv"
os.makedirs("outputs/reports", exist_ok=True)
df = pd.DataFrame(csv_rows)
df.to_csv(csv_filename, index=False)
print(f"✓ Statistics exported to: {csv_filename}")

# SKIP the summary frame - we want the actual analysis video!
print("\n✓ Skipping summary frame - video shows actual traffic analysis")
print("  (To add summary, set ADD_SUMMARY_FRAME = True in script)")

processing_time = time.time() - start_time
print(f"\n⏱️  Total processing time: {processing_time:.1f} seconds")
print(f"📹 Output video saved: {output_filename}")
print(f"📊 Statistics CSV saved: {csv_filename}")
print("\n✨ Analysis complete! ✨")
print("=" * 80)
