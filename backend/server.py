from fastapi import FastAPI, APIRouter
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid
from datetime import datetime, timezone
import cv2
import numpy as np
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Import plate recognition module
from plate_detector import PlateDetector

# Initialize detector
detector = PlateDetector()
executor = ThreadPoolExecutor(max_workers=2)

# Define Models
class PlateDetection(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    plate_number: str
    confidence: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    camera_name: str = "Front Door"
    vehicle_type: str = "Unknown"

class PlateDetectionCreate(BaseModel):
    plate_number: str
    confidence: float
    camera_name: str = "Front Door"

class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

# Add your routes to the router
@api_router.get("/")
async def root():
    return {"message": "Plate Recognition System Active"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

@api_router.post("/detections", response_model=PlateDetection)
async def create_plate_detection(input: PlateDetectionCreate):
    detection_dict = input.model_dump()
    detection_obj = PlateDetection(**detection_dict)
    
    doc = detection_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.plate_detections.insert_one(doc)
    return detection_obj

@api_router.get("/detections", response_model=List[PlateDetection])
async def get_plate_detections(limit: int = 50):
    detections = await db.plate_detections.find({}, {"_id": 0}).sort("timestamp", -1).to_list(limit)
    
    for detection in detections:
        if isinstance(detection['timestamp'], str):
            detection['timestamp'] = datetime.fromisoformat(detection['timestamp'])
    
    return detections

@api_router.get("/stats")
async def get_statistics():
    total_detections = await db.plate_detections.count_documents({})
    
    # Get today's detections
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_detections = await db.plate_detections.count_documents({
        "timestamp": {"$gte": today_start.isoformat()}
    })
    
    return {
        "total_entries": total_detections,
        "today_entries": today_detections,
        "authorized_vehicles": 0,
        "guests": 0,
        "banned_vehicles": 0
    }

def generate_frames():
    """Generator function for video streaming with plate detection"""
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    camera.set(cv2.CAP_PROP_FPS, 30)
    
    if not camera.isOpened():
        logging.error("Cannot open camera")
        return
    
    frame_count = 0
    last_plate = None
    last_plate_time = 0
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        
        # Process every 3rd frame for performance
        if frame_count % 3 == 0:
            try:
                results = detector.detect_plate(frame)
                
                if results and len(results) > 0:
                    for result in results:
                        plate_text = result.get('plate_text', '')
                        confidence = result.get('confidence', 0)
                        bbox = result.get('bbox', [])
                        
                        if plate_text and len(plate_text) >= 5:
                            # Draw bounding box
                            if len(bbox) == 4:
                                x1, y1, x2, y2 = map(int, bbox)
                                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                                
                                # Draw plate text and confidence
                                label = f"{plate_text} ({confidence:.2f})"
                                cv2.rectangle(frame, (x1, y1 - 35), (x2, y1), (0, 255, 0), -1)
                                cv2.putText(frame, label, (x1 + 5, y1 - 10),
                                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
                            
                            # Save detection (avoid duplicates within 3 seconds)
                            current_time = datetime.now(timezone.utc).timestamp()
                            if plate_text != last_plate or (current_time - last_plate_time) > 3:
                                last_plate = plate_text
                                last_plate_time = current_time
                                
                                # Send to database asynchronously
                                asyncio.create_task(create_plate_detection(
                                    PlateDetectionCreate(
                                        plate_number=plate_text,
                                        confidence=confidence,
                                        camera_name="Webcam"
                                    )
                                ))
            except Exception as e:
                logging.error(f"Detection error: {e}")
        
        # Add system info overlay
        cv2.rectangle(frame, (10, 10), (300, 60), (0, 0, 0), -1)
        cv2.putText(frame, "EVO TEKNOLOJI", (20, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (16, 185, 129), 2)
        cv2.putText(frame, "Plaka Tanima Sistemi", (20, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    
    camera.release()

@api_router.get("/video-feed")
async def video_feed():
    """Video streaming endpoint"""
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
