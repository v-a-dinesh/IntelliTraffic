"""
IntelliTraffic - Multi-Video Analysis System
Processes 4 videos simultaneously with 2x2 grid display
Saves all results and individual processed videos
"""

import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict
import time
import json
import csv
from pathlib import Path
from datetime import datetime
import shutil
import os

# ==================== CONFIGURATION ====================

MODEL_PATH = "models/best.pt"
VIDEO_PATHS = [
    "videos/video21.mp4",
    "videos/video22.mp4",
    "videos/video23.mp4",
    "videos/video24.mp4"
]

# Clean output directories before starting
OUTPUT_DIR = Path("outputs")
VIDEOS_OUTPUT_DIR = OUTPUT_DIR / "videos"
DATA_OUTPUT_DIR = OUTPUT_DIR / "data"

# Clear old outputs to ensure fresh results
print("🧹 Cleaning output directories...")
if VIDEOS_OUTPUT_DIR.exists():
    for file in VIDEOS_OUTPUT_DIR.glob("*.mp4"):
        file.unlink()
    print(f"   ✓ Cleared {VIDEOS_OUTPUT_DIR}")

if DATA_OUTPUT_DIR.exists():
    for file in DATA_OUTPUT_DIR.glob("*.json"):
        file.unlink()
    for file in DATA_OUTPUT_DIR.glob("*.csv"):
        file.unlink()
    print(f"   ✓ Cleared {DATA_OUTPUT_DIR}")

# Create directories
OUTPUT_DIR.mkdir(exist_ok=True)
VIDEOS_OUTPUT_DIR.mkdir(exist_ok=True)
DATA_OUTPUT_DIR.mkdir(exist_ok=True)
print("✓ Output directories ready\n")

SPEED_LIMIT = 60  # km/h
PIXELS_PER_METER = 20
FPS_CALIBRATION = 30
RED_LIGHT_ZONE_Y = 100

VEHICLE_CLASSES = ['car', 'motorcycle', 'bus', 'truck', 'auto']
CLASS_COLORS = {
    'car': (0, 255, 0),
    'motorcycle': (255, 0, 255),
    'bus': (0, 165, 255),
    'truck': (0, 255, 255),
    'auto': (255, 255, 0)
}

# ==================== HELPER CLASSES ====================

class VehicleTracker:
    def __init__(self):
        self.vehicles = {}
        self.next_id = 1
        self.max_distance = 100
        
    def update(self, detections):
        current_vehicles = {}
        for det in detections:
            x, y, w, h, conf, cls = det
            cx, cy = int(x + w/2), int(y + h/2)
            
            min_dist = self.max_distance
            matched_id = None
            for vid, vdata in self.vehicles.items():
                dist = np.sqrt((cx - vdata['cx'])**2 + (cy - vdata['cy'])**2)
                if dist < min_dist:
                    min_dist = dist
                    matched_id = vid
            
            vehicle_id = matched_id if matched_id else self.next_id
            if not matched_id:
                self.next_id += 1
            
            current_vehicles[vehicle_id] = {
                'cx': cx, 'cy': cy, 'x': x, 'y': y, 'w': w, 'h': h,
                'conf': conf, 'cls': cls, 'class_name': VEHICLE_CLASSES[int(cls)]
            }
        
        self.vehicles = current_vehicles
        return current_vehicles


class SpeedEstimator:
    def __init__(self):
        self.positions = defaultdict(list)
        
    def estimate_speed(self, vehicle_id, cx, cy, frame_num):
        self.positions[vehicle_id].append((frame_num, cx, cy))
        if len(self.positions[vehicle_id]) < 2:
            return 0
        
        f1, x1, y1 = self.positions[vehicle_id][-2]
        f2, x2, y2 = self.positions[vehicle_id][-1]
        
        pixel_distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        distance_meters = pixel_distance / PIXELS_PER_METER
        frame_diff = f2 - f1
        time_seconds = frame_diff / FPS_CALIBRATION
        
        if time_seconds == 0:
            return 0
        
        speed_ms = distance_meters / time_seconds
        speed_kmh = speed_ms * 3.6
        return min(speed_kmh, 120)


class EmergencyDetector:
    def is_emergency(self, frame, x, y, w, h):
        vehicle_roi = frame[int(y):int(y+h), int(x):int(x+w)]
        if vehicle_roi.size == 0:
            return False
        
        hsv = cv2.cvtColor(vehicle_roi, cv2.COLOR_BGR2HSV)
        
        # Check for red/blue emergency lights
        red_mask = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
        blue_mask = cv2.inRange(hsv, np.array([100, 100, 100]), np.array([130, 255, 255]))
        
        red_ratio = np.sum(red_mask > 0) / red_mask.size
        blue_ratio = np.sum(blue_mask > 0) / blue_mask.size
        
        if red_ratio > 0.15 or blue_ratio > 0.15:
            return True
        
        # Large vehicle check
        area = w * h
        if area > 15000:
            return True
        
        return False


class ViolationDetector:
    def __init__(self):
        self.violations = []
    
    def check_violations(self, vehicle_id, speed, y_pos, frame_num, video_name):
        violations_found = []
        
        if speed > SPEED_LIMIT:
            violations_found.append({
                'video': video_name,
                'frame': frame_num,
                'vehicle_id': vehicle_id,
                'type': 'Speeding',
                'speed': round(speed, 2),
                'limit': SPEED_LIMIT
            })
        
        if y_pos < RED_LIGHT_ZONE_Y and speed > 10:
            violations_found.append({
                'video': video_name,
                'frame': frame_num,
                'vehicle_id': vehicle_id,
                'type': 'Red Light',
                'speed': round(speed, 2),
                'y_position': int(y_pos)
            })
        
        self.violations.extend(violations_found)
        return len(violations_found) > 0


# ==================== MAIN ANALYZER ====================

class MultiVideoAnalyzer:
    def __init__(self):
        self.model = None
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'videos': [],
            'summary': {
                'total_vehicles': 0,
                'total_violations': 0,
                'total_emergencies': 0,
                'processing_time': 0
            },
            'analytics': {
                'vehicle_distribution': defaultdict(int),
                'speed_distribution': defaultdict(int),
                'violation_types': defaultdict(int)
            }
        }
        
    def load_model(self):
        print("📦 Loading YOLOv8 model...")
        self.model = YOLO(MODEL_PATH)
        print("✓ Model loaded successfully\n")
        
    def process_all_videos(self):
        """Process all 4 videos simultaneously with 2x2 grid display"""
        
        print("=" * 100)
        print("🚦 INTELLITRAFFIC - MULTI-VIDEO ANALYSIS SYSTEM")
        print("=" * 100)
        print(f"📹 Processing {len(VIDEO_PATHS)} videos simultaneously")
        print(f"🎬 Display: 2x2 Grid View")
        print(f"💾 Saving: Individual videos + Combined results")
        print("=" * 100 + "\n")
        
        self.load_model()
        
        # Open all video captures
        caps = []
        video_writers = []
        video_stats = []
        trackers = []
        speed_estimators = []
        emergency_detectors = []
        violation_detectors = []
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Initialize for each video
        for idx, video_path in enumerate(VIDEO_PATHS):
            if not Path(video_path).exists():
                print(f"✗ Video not found: {video_path}")
                continue
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"✗ Failed to open: {video_path}")
                continue
            
            caps.append(cap)
            
            # Video properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            
            # Individual output video (H.264 codec for browser compatibility)
            output_path = VIDEOS_OUTPUT_DIR / f"video{idx+1}_analyzed_{timestamp}.mp4"
            fourcc = cv2.VideoWriter_fourcc(*'avc1')  # H.264 codec - browser compatible!
            writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
            video_writers.append(writer)
            
            # Initialize trackers
            trackers.append(VehicleTracker())
            speed_estimators.append(SpeedEstimator())
            emergency_detectors.append(EmergencyDetector())
            violation_detectors.append(ViolationDetector())
            
            # Stats
            video_stats.append({
                'name': f'Video {idx + 1}',
                'path': video_path,
                'output_path': str(output_path),
                'total_vehicles': 0,
                'unique_vehicles': set(),
                'violations': 0,
                'emergencies': 0,
                'speeds': [],
                'vehicle_counts': defaultdict(int)
            })
            
            print(f"✓ Video {idx + 1} loaded: {width}x{height} @ {fps} FPS")
        
        if not caps:
            print("✗ No videos loaded!")
            return
        
        print(f"\n🎬 Starting processing...")
        print("=" * 100)
        
        frame_num = 0
        start_time = time.time()
        
        while True:
            frames = []
            all_done = True
            
            # Read frame from each video
            for cap in caps:
                ret, frame = cap.read()
                if ret:
                    frames.append(frame)
                    all_done = False
                else:
                    # Create black frame if video ended
                    if frames:
                        frames.append(np.zeros_like(frames[0]))
                    else:
                        frames.append(np.zeros((720, 1280, 3), dtype=np.uint8))
            
            if all_done or not frames:
                break
            
            frame_num += 1
            
            # Process each frame
            processed_frames = []
            for idx, frame in enumerate(frames):
                if idx >= len(caps):
                    processed_frames.append(frame)
                    continue
                
                # Run detection
                results = self.model(frame, verbose=False)
                
                # Extract detections
                detections = []
                for r in results:
                    boxes = r.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        
                        if cls < len(VEHICLE_CLASSES) and conf > 0.3:
                            w, h = x2 - x1, y2 - y1
                            detections.append([x1, y1, w, h, conf, cls])
                
                # Update tracking
                vehicles = trackers[idx].update(detections)
                
                # Process each vehicle
                for vid, vdata in vehicles.items():
                    video_stats[idx]['unique_vehicles'].add(vid)
                    video_stats[idx]['vehicle_counts'][vdata['class_name']] += 1
                    
                    # Estimate speed
                    speed = speed_estimators[idx].estimate_speed(
                        vid, vdata['cx'], vdata['cy'], frame_num
                    )
                    if speed > 0:
                        video_stats[idx]['speeds'].append(speed)
                    
                    # Check emergency
                    is_emergency = emergency_detectors[idx].is_emergency(
                        frame, vdata['x'], vdata['y'], vdata['w'], vdata['h']
                    )
                    if is_emergency:
                        video_stats[idx]['emergencies'] += 1
                    
                    # Check violations
                    has_violation = violation_detectors[idx].check_violations(
                        vid, speed, vdata['cy'], frame_num, video_stats[idx]['name']
                    )
                    if has_violation:
                        video_stats[idx]['violations'] += 1
                    
                    # Draw on frame
                    x, y, w, h = int(vdata['x']), int(vdata['y']), int(vdata['w']), int(vdata['h'])
                    class_name = vdata['class_name']
                    color = CLASS_COLORS.get(class_name, (255, 255, 255))
                    
                    if is_emergency:
                        color = (0, 0, 255)
                    elif speed > SPEED_LIMIT:
                        color = (0, 165, 255)
                    
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    
                    label = f"ID:{vid} {class_name}"
                    if speed > 0:
                        label += f" {int(speed)}km/h"
                    if is_emergency:
                        label += " [EMG]"
                    
                    cv2.putText(frame, label, (x, y - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                # Add info overlay
                info_y = 30
                cv2.putText(frame, f"Video {idx + 1}", (10, info_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                info_y += 30
                cv2.putText(frame, f"Frame: {frame_num}", (10, info_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                info_y += 25
                cv2.putText(frame, f"Vehicles: {len(vehicles)}", (10, info_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                info_y += 25
                cv2.putText(frame, f"Violations: {video_stats[idx]['violations']}", (10, info_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
                info_y += 25
                cv2.putText(frame, f"Emergency: {video_stats[idx]['emergencies']}", (10, info_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                
                # Save individual frame
                video_writers[idx].write(frame)
                processed_frames.append(frame)
            
            # Create 2x2 grid display
            if len(processed_frames) >= 4:
                # Resize frames for grid
                h, w = processed_frames[0].shape[:2]
                grid_w, grid_h = w // 2, h // 2
                
                resized = [cv2.resize(f, (grid_w, grid_h)) for f in processed_frames[:4]]
                
                # Create grid
                top_row = np.hstack([resized[0], resized[1]])
                bottom_row = np.hstack([resized[2], resized[3]])
                grid = np.vstack([top_row, bottom_row])
                
                # Add title
                title_bar = np.zeros((60, grid.shape[1], 3), dtype=np.uint8)
                cv2.putText(title_bar, "IntelliTraffic - Multi-Video Analysis", (20, 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
                
                display = np.vstack([title_bar, grid])
                
                # Show display
                cv2.imshow('IntelliTraffic - 2x2 Grid View', display)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n⚠ Processing stopped by user")
                    break
            
            # Progress update
            if frame_num % 30 == 0:
                elapsed = time.time() - start_time
                fps_current = frame_num / elapsed if elapsed > 0 else 0
                total_vehicles = sum(len(stats['unique_vehicles']) for stats in video_stats)
                total_violations = sum(stats['violations'] for stats in video_stats)
                
                print(f"Frame {frame_num} | {fps_current:.1f} FPS | "
                      f"Vehicles: {total_vehicles} | Violations: {total_violations}")
        
        # Cleanup
        for cap in caps:
            cap.release()
        for writer in video_writers:
            writer.release()
        cv2.destroyAllWindows()
        
        # Calculate final statistics
        for idx, stats in enumerate(video_stats):
            stats['total_vehicles'] = len(stats['unique_vehicles'])
            stats['avg_speed'] = np.mean(stats['speeds']) if stats['speeds'] else 0
            stats['violation_details'] = violation_detectors[idx].violations
            stats['unique_vehicles'] = list(stats['unique_vehicles'])
            stats['vehicle_counts'] = dict(stats['vehicle_counts'])
            
            self.results['videos'].append(stats)
            self.results['summary']['total_vehicles'] += stats['total_vehicles']
            self.results['summary']['total_violations'] += stats['violations']
            self.results['summary']['total_emergencies'] += stats['emergencies']
            
            # Update analytics
            for vtype, count in stats['vehicle_counts'].items():
                self.results['analytics']['vehicle_distribution'][vtype] += count
            
            for speed in stats['speeds']:
                speed_range = f"{int(speed//10)*10}-{int(speed//10)*10+10}"
                self.results['analytics']['speed_distribution'][speed_range] += 1
            
            for v in violation_detectors[idx].violations:
                self.results['analytics']['violation_types'][v['type']] += 1
        
        self.results['summary']['processing_time'] = time.time() - start_time
        self.results['summary']['total_videos'] = len(video_stats)
        
        # Save results
        self.save_results()
        self.print_summary()
        
    def save_results(self):
        print("\n" + "=" * 100)
        print("💾 SAVING RESULTS")
        print("=" * 100)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Convert defaultdict to dict
        results_copy = self.results.copy()
        results_copy['analytics']['vehicle_distribution'] = dict(results_copy['analytics']['vehicle_distribution'])
        results_copy['analytics']['speed_distribution'] = dict(results_copy['analytics']['speed_distribution'])
        results_copy['analytics']['violation_types'] = dict(results_copy['analytics']['violation_types'])
        
        # 1. Complete JSON
        json_path = DATA_OUTPUT_DIR / f"analysis_results_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(results_copy, f, indent=2)
        print(f"✓ Complete results: {json_path}")
        
        # 2. Summary CSV
        csv_path = DATA_OUTPUT_DIR / f"summary_{timestamp}.csv"
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Video', 'Total Vehicles', 'Avg Speed (km/h)', 'Violations', 'Emergencies'])
            for video in self.results['videos']:
                writer.writerow([
                    video['name'],
                    video['total_vehicles'],
                    round(video['avg_speed'], 2),
                    video['violations'],
                    video['emergencies']
                ])
        print(f"✓ Summary CSV: {csv_path}")
        
        # 3. Violations CSV
        if any(video.get('violation_details') for video in self.results['videos']):
            violations_path = DATA_OUTPUT_DIR / f"violations_{timestamp}.csv"
            with open(violations_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['video', 'frame', 'vehicle_id', 'type', 'speed', 'limit', 'y_position'])
                writer.writeheader()
                for video in self.results['videos']:
                    for v in video.get('violation_details', []):
                        writer.writerow({
                            'video': v.get('video', ''),
                            'frame': v.get('frame', ''),
                            'vehicle_id': v.get('vehicle_id', ''),
                            'type': v.get('type', ''),
                            'speed': v.get('speed', ''),
                            'limit': v.get('limit', ''),
                            'y_position': v.get('y_position', '')
                        })
            print(f"✓ Violations CSV: {violations_path}")
        
        # 4. Latest results (for API)
        latest_path = DATA_OUTPUT_DIR / "latest_results.json"
        with open(latest_path, 'w') as f:
            json.dump(results_copy, f, indent=2)
        print(f"✓ Latest results: {latest_path}")
        
    def print_summary(self):
        print("\n" + "=" * 100)
        print("📊 ANALYSIS COMPLETE - SUMMARY")
        print("=" * 100)
        
        print(f"\n📹 Videos Processed: {self.results['summary']['total_videos']}")
        print(f"🚗 Total Vehicles: {self.results['summary']['total_vehicles']}")
        print(f"⚠️  Total Violations: {self.results['summary']['total_violations']}")
        print(f"🚨 Emergency Vehicles: {self.results['summary']['total_emergencies']}")
        print(f"⏱️  Processing Time: {self.results['summary']['processing_time']:.1f} seconds")
        
        print(f"\n📊 Vehicle Distribution:")
        for vtype, count in self.results['analytics']['vehicle_distribution'].items():
            print(f"  • {vtype}: {count}")
        
        print(f"\n⚠️  Violation Types:")
        for vtype, count in self.results['analytics']['violation_types'].items():
            print(f"  • {vtype}: {count}")
        
        print(f"\n📁 Output Files:")
        print(f"  • Individual Videos: {len(self.results['videos'])} files in outputs/videos/")
        print(f"  • Data Files: outputs/data/")
        
        print("\n✨ All results saved successfully!")
        print("=" * 100)


if __name__ == "__main__":
    analyzer = MultiVideoAnalyzer()
    analyzer.process_all_videos()
