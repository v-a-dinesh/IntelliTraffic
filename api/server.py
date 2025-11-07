"""
IntelliTraffic API Server
Serves latest analysis results to frontend
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json
from typing import Dict, List, Optional
from datetime import datetime
import os

app = FastAPI(
    title="IntelliTraffic API",
    description="Traffic Analysis Results API",
    version="3.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
DATA_DIR = OUTPUTS_DIR / "data"
VIDEOS_DIR = OUTPUTS_DIR / "videos"

# We'll mount static files at the end after all routes are defined


def load_latest_results() -> Dict:
    """Load latest analysis results"""
    latest_file = DATA_DIR / "latest_results.json"
    
    if not latest_file.exists():
        return {
            "error": "No analysis results found. Please run analyze_traffic.py first.",
            "timestamp": datetime.now().isoformat()
        }
    
    with open(latest_file, 'r') as f:
        return json.load(f)


@app.get("/")
def root():
    """API root"""
    return {
        "name": "IntelliTraffic API",
        "version": "3.0.0",
        "status": "operational",
        "endpoints": {
            "results": "/api/results",
            "summary": "/api/summary",
            "videos": "/api/videos",
            "violations": "/api/violations",
            "analytics": "/api/analytics",
            "health": "/api/health"
        }
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    latest_file = DATA_DIR / "latest_results.json"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_available": latest_file.exists(),
        "videos_directory": str(VIDEOS_DIR),
        "data_directory": str(DATA_DIR)
    }


@app.get("/api/results")
def get_results():
    """Get complete latest analysis results"""
    results = load_latest_results()
    
    if "error" in results:
        raise HTTPException(status_code=404, detail=results["error"])
    
    return results


@app.get("/api/summary")
def get_summary():
    """Get analysis summary"""
    results = load_latest_results()
    
    if "error" in results:
        raise HTTPException(status_code=404, detail=results["error"])
    
    return {
        "timestamp": results.get("timestamp"),
        "summary": results.get("summary", {}),
        "video_count": len(results.get("videos", [])),
        "videos": [
            {
                "name": v["name"],
                "total_vehicles": v["total_vehicles"],
                "avg_speed": round(v["avg_speed"], 2),
                "violations": v["violations"],
                "emergencies": v["emergencies"]
            }
            for v in results.get("videos", [])
        ]
    }


@app.get("/api/videos")
def get_videos():
    """Get list of processed videos"""
    videos = []
    
    # Check if videos directory exists
    if not VIDEOS_DIR.exists():
        return {"videos": [], "error": "Videos directory not found"}
    
    # List all video files
    video_files = list(VIDEOS_DIR.glob("video*_analyzed_*.mp4"))
    
    # Load results for stats
    results = load_latest_results()
    video_stats = {}
    if "error" not in results:
        for v in results.get("videos", []):
            video_stats[v["name"]] = {
                "vehicles": v.get("total_vehicles", 0),
                "violations": v.get("violations", 0),
                "emergencies": v.get("emergencies", 0),
                "avg_speed": v.get("avg_speed", 0)
            }
    
    # Build video list
    for idx, video_file in enumerate(sorted(video_files)):
        video_name = f"Video {idx + 1}"
        videos.append({
            "name": video_name,
            "filename": video_file.name,
            "url": f"/videos/{video_file.name}",
            "size": video_file.stat().st_size,
            "stats": video_stats.get(video_name, {
                "vehicles": 0,
                "violations": 0,
                "emergencies": 0,
                "avg_speed": 0
            })
        })
    
    return {"videos": videos, "count": len(videos)}


@app.get("/api/violations")
def get_violations():
    """Get violations data"""
    results = load_latest_results()
    
    if "error" in results:
        raise HTTPException(status_code=404, detail=results["error"])
    
    all_violations = []
    for video in results.get("videos", []):
        all_violations.extend(video.get("violation_details", []))
    
    # Group by type
    by_type = {}
    for v in all_violations:
        vtype = v.get("type", "Unknown")
        if vtype not in by_type:
            by_type[vtype] = []
        by_type[vtype].append(v)
    
    return {
        "total": len(all_violations),
        "by_type": {k: len(v) for k, v in by_type.items()},
        "violations": all_violations[:100],  # Limit to 100 for performance
        "summary": {
            "speeding": len(by_type.get("Speeding", [])),
            "red_light": len(by_type.get("Red Light", []))
        }
    }


@app.get("/api/analytics")
def get_analytics():
    """Get analytics data"""
    results = load_latest_results()
    
    if "error" in results:
        raise HTTPException(status_code=404, detail=results["error"])
    
    analytics = results.get("analytics", {})
    
    # Prepare chart data
    vehicle_dist = analytics.get("vehicle_distribution", {})
    speed_dist = analytics.get("speed_distribution", {})
    violation_types = analytics.get("violation_types", {})
    
    # Vehicle distribution for pie chart
    vehicle_chart = [
        {"name": k, "value": v}
        for k, v in vehicle_dist.items()
    ]
    
    # Speed distribution for bar chart
    speed_chart = [
        {"range": k, "count": v}
        for k, v in sorted(speed_dist.items())
    ]
    
    # Violation types for pie chart
    violation_chart = [
        {"name": k, "value": v}
        for k, v in violation_types.items()
    ]
    
    return {
        "vehicle_distribution": vehicle_chart,
        "speed_distribution": speed_chart,
        "violation_types": violation_chart,
        "raw_data": analytics
    }


@app.get("/api/dashboard")
def get_dashboard_data():
    """Get all data needed for dashboard in one call"""
    results = load_latest_results()
    
    if "error" in results:
        return {
            "error": results["error"],
            "has_data": False
        }
    
    # Prepare dashboard data
    summary = results.get("summary", {})
    videos_data = results.get("videos", [])
    analytics = results.get("analytics", {})
    
    # Get actual video files from disk
    video_list = []
    if VIDEOS_DIR.exists():
        video_files = sorted(list(VIDEOS_DIR.glob("video*_analyzed_*.mp4")))
        for idx, video_file in enumerate(video_files):
            # Match with stats from results
            video_stats = {"vehicles": 0, "violations": 0, "emergencies": 0, "avg_speed": 0}
            if idx < len(videos_data):
                vd = videos_data[idx]
                video_stats = {
                    "vehicles": vd.get("total_vehicles", 0),
                    "violations": vd.get("violations", 0),
                    "emergencies": vd.get("emergencies", 0),
                    "avg_speed": round(vd.get("avg_speed", 0), 2)
                }
            
            video_list.append({
                "name": f"Video {idx + 1}",
                "filename": video_file.name,
                "url": f"/videos/{video_file.name}",
                "stats": video_stats
            })
    
    # Prepare charts
    vehicle_dist = [{"name": k, "value": v} for k, v in analytics.get("vehicle_distribution", {}).items()]
    speed_dist = [{"range": k, "count": v} for k, v in sorted(analytics.get("speed_distribution", {}).items())]
    violation_types = [{"name": k, "value": v} for k, v in analytics.get("violation_types", {}).items()]
    
    return {
        "has_data": True,
        "timestamp": results.get("timestamp"),
        "summary": {
            "total_vehicles": summary.get("total_vehicles", 0),
            "total_violations": summary.get("total_violations", 0),
            "total_emergencies": summary.get("total_emergencies", 0),
            "total_videos": summary.get("total_videos", 0),
            "processing_time": round(summary.get("processing_time", 0), 1)
        },
        "videos": video_list,
        "charts": {
            "vehicle_distribution": vehicle_dist,
            "speed_distribution": speed_dist,
            "violation_types": violation_types
        },
        "video_details": [
            {
                "name": v["name"],
                "vehicles": v["total_vehicles"],
                "avg_speed": round(v["avg_speed"], 2),
                "violations": v["violations"],
                "emergencies": v["emergencies"]
            }
            for v in videos_data
        ]
    }


@app.api_route("/videos/{filename}", methods=["GET", "HEAD", "OPTIONS"])
async def stream_video(filename: str, request: Request):
    """Stream video file with range support and HEAD method"""
    video_path = VIDEOS_DIR / filename
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get file size
    file_size = os.path.getsize(video_path)
    
    # Handle OPTIONS request (CORS preflight)
    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
            "Access-Control-Allow-Headers": "Range, Content-Type",
            "Access-Control-Max-Age": "3600"
        }
        return Response(headers=headers)
    
    # Handle HEAD request
    if request.method == "HEAD":
        headers = {
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
            "Content-Type": "video/mp4",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Expose-Headers": "Accept-Ranges, Content-Length, Content-Type"
        }
        return Response(headers=headers, media_type="video/mp4")
    
    # Handle GET request
    # Check for range request
    range_header = request.headers.get("range")
    
    if range_header:
        # Parse range header
        range_match = range_header.replace("bytes=", "").split("-")
        start = int(range_match[0]) if range_match[0] else 0
        end = int(range_match[1]) if len(range_match) > 1 and range_match[1] else file_size - 1
        
        # Read the requested range
        with open(video_path, "rb") as video_file:
            video_file.seek(start)
            data = video_file.read(end - start + 1)
        
        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(len(data)),
            "Content-Type": "video/mp4",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Expose-Headers": "Content-Range, Accept-Ranges, Content-Length"
        }
        
        return Response(content=data, status_code=206, headers=headers, media_type="video/mp4")
    
    # No range request - return full file
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=filename,
        headers={
            "Accept-Ranges": "bytes",
            "Cache-Control": "public, max-age=3600",
            "Access-Control-Allow-Origin": "*"
        }
    )


# Mount static files at the end
try:
    if VIDEOS_DIR.exists():
        print(f"✓ Videos directory: {VIDEOS_DIR}")
        print(f"✓ Video endpoint: /videos/{{filename}}")
except Exception as e:
    print(f"⚠ Error: {e}")


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting IntelliTraffic API Server...")
    print("📊 Serving latest analysis results")
    print("🌐 API: http://localhost:8080")
    print("📚 Docs: http://localhost:8080/docs")
    print("\n✓ Ready to serve data to frontend!")
    uvicorn.run(app, host="0.0.0.0", port=8080)
