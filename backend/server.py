from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from typing import List
import cv2
import asyncio
from datetime import datetime, timezone
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Import database and models
from database import connect_db, close_db, get_db
from models import (
    Site, SiteCreate, BlockCreate,
    PlateOwner, PlateOwnerCreate,
    Camera, CameraCreate,
    Door, DoorCreate,
    PlateDetection, PlateDetectionCreate
)

# Create the main app
app = FastAPI(title="Plate Recognition System")

# Create API router
api_router = APIRouter(prefix="/api")

# Import optimized plate detector
from plate_detector_optimized import PlateDetectorOptimized

# Global instances
detector = None
active_cameras = {}
detection_results = []

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    global detector
    await connect_db()
    detector = PlateDetectorOptimized()
    logger.info("✓ Server started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    if detector:
        detector.cleanup()
    await close_db()
    logger.info("Server shutdown complete")

# ==================== BASIC ENDPOINTS ====================

@api_router.get("/")
async def root():
    return {"message": "Plate Recognition System Active", "version": "2.0"}

@api_router.get("/stats")
async def get_statistics():
    db = get_db()
    
    total_detections = await db.plate_detections.count_documents({})
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_detections = await db.plate_detections.count_documents({
        "timestamp": {"$gte": today_start.isoformat()}
    })
    
    # Count by status
    authorized = await db.plate_detections.count_documents({"status": "authorized"})
    guests = await db.plate_detections.count_documents({"status": "guest"})
    banned = await db.plate_detections.count_documents({"status": "banned"})
    
    return {
        "total_entries": total_detections,
        "today_entries": today_detections,
        "authorized_vehicles": authorized,
        "guests": guests,
        "banned_vehicles": banned
    }

# ==================== SITE MANAGEMENT ====================

@api_router.post("/sites", response_model=Site)
async def create_site(site: SiteCreate):
    db = get_db()
    site_obj = Site(name=site.name)
    doc = site_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.sites.insert_one(doc)
    return site_obj

@api_router.get("/sites", response_model=List[Site])
async def get_sites():
    db = get_db()
    sites = await db.sites.find({}, {"_id": 0}).to_list(1000)
    for site in sites:
        if isinstance(site['created_at'], str):
            site['created_at'] = datetime.fromisoformat(site['created_at'])
    return sites

@api_router.put("/sites/{site_id}", response_model=Site)
async def update_site(site_id: str, site: SiteCreate):
    db = get_db()
    result = await db.sites.update_one(
        {"id": site_id},
        {"$set": {"name": site.name}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Site not found")
    
    updated_site = await db.sites.find_one({"id": site_id}, {"_id": 0})
    if updated_site and isinstance(updated_site['created_at'], str):
        updated_site['created_at'] = datetime.fromisoformat(updated_site['created_at'])
    return updated_site

@api_router.delete("/sites/{site_id}")
async def delete_site(site_id: str):
    db = get_db()
    result = await db.sites.delete_one({"id": site_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Site not found")
    return {"message": "Site deleted successfully"}

@api_router.post("/sites/blocks")
async def add_block(block: BlockCreate):
    db = get_db()
    result = await db.sites.update_one(
        {"id": block.site_id},
        {"$push": {"blocks": {"name": block.name, "apartment_count": block.apartment_count}}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Site not found")
    return {"message": "Block added successfully"}

@api_router.delete("/sites/{site_id}/blocks/{block_name}")
async def delete_block(site_id: str, block_name: str):
    db = get_db()
    result = await db.sites.update_one(
        {"id": site_id},
        {"$pull": {"blocks": {"name": block_name}}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Site or block not found")
    return {"message": "Block deleted successfully"}

# ==================== PLATE MANAGEMENT ====================

@api_router.post("/plate-owners", response_model=PlateOwner)
async def create_plate_owner(owner: PlateOwnerCreate):
    db = get_db()
    
    # Validate plate count
    if len(owner.plates) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 plates allowed")
    
    owner_obj = PlateOwner(**owner.model_dump())
    doc = owner_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.plate_owners.insert_one(doc)
    return owner_obj

@api_router.get("/plate-owners", response_model=List[PlateOwner])
async def get_plate_owners():
    db = get_db()
    owners = await db.plate_owners.find({}, {"_id": 0}).to_list(1000)
    for owner in owners:
        if isinstance(owner['created_at'], str):
            owner['created_at'] = datetime.fromisoformat(owner['created_at'])
    return owners

@api_router.put("/plate-owners/{owner_id}", response_model=PlateOwner)
async def update_plate_owner(owner_id: str, owner: PlateOwnerCreate):
    db = get_db()
    
    if len(owner.plates) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 plates allowed")
    
    update_data = owner.model_dump()
    result = await db.plate_owners.update_one(
        {"id": owner_id},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    updated_owner = await db.plate_owners.find_one({"id": owner_id}, {"_id": 0})
    if updated_owner and isinstance(updated_owner['created_at'], str):
        updated_owner['created_at'] = datetime.fromisoformat(updated_owner['created_at'])
    return updated_owner

@api_router.delete("/plate-owners/{owner_id}")
async def delete_plate_owner(owner_id: str):
    db = get_db()
    result = await db.plate_owners.delete_one({"id": owner_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Owner not found")
    return {"message": "Plate owner deleted successfully"}

@api_router.get("/plate-owners/search/{plate_number}")
async def search_plate_owner(plate_number: str):
    db = get_db()
    owner = await db.plate_owners.find_one(
        {"plates": {"$in": [plate_number.upper()]}},
        {"_id": 0}
    )
    if owner:
        if isinstance(owner['created_at'], str):
            owner['created_at'] = datetime.fromisoformat(owner['created_at'])
        return owner
    return None

# ==================== CAMERA MANAGEMENT ====================

@api_router.post("/cameras", response_model=Camera)
async def create_camera(camera: CameraCreate):
    db = get_db()
    
    # Check if slot is already taken
    existing = await db.cameras.find_one({"slot": camera.slot, "is_active": True})
    if existing:
        raise HTTPException(status_code=400, detail=f"Slot {camera.slot} is already occupied")
    
    camera_obj = Camera(**camera.model_dump())
    doc = camera_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.cameras.insert_one(doc)
    return camera_obj

@api_router.get("/cameras", response_model=List[Camera])
async def get_cameras():
    db = get_db()
    cameras = await db.cameras.find({}, {"_id": 0}).to_list(1000)
    for camera in cameras:
        if isinstance(camera['created_at'], str):
            camera['created_at'] = datetime.fromisoformat(camera['created_at'])
    return cameras

@api_router.put("/cameras/{camera_id}", response_model=Camera)
async def update_camera(camera_id: str, camera: CameraCreate):
    db = get_db()
    
    # Check if new slot is available
    existing = await db.cameras.find_one({
        "slot": camera.slot,
        "is_active": True,
        "id": {"$ne": camera_id}
    })
    if existing:
        raise HTTPException(status_code=400, detail=f"Slot {camera.slot} is already occupied")
    
    update_data = camera.model_dump()
    result = await db.cameras.update_one(
        {"id": camera_id},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    updated_camera = await db.cameras.find_one({"id": camera_id}, {"_id": 0})
    if updated_camera and isinstance(updated_camera['created_at'], str):
        updated_camera['created_at'] = datetime.fromisoformat(updated_camera['created_at'])
    return updated_camera

@api_router.delete("/cameras/{camera_id}")
async def delete_camera(camera_id: str):
    db = get_db()
    result = await db.cameras.update_one(
        {"id": camera_id},
        {"$set": {"is_active": False}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Camera not found")
    return {"message": "Camera deactivated successfully"}

@api_router.get("/cameras/available-slots")
async def get_available_slots():
    db = get_db()
    occupied_slots = await db.cameras.distinct("slot", {"is_active": True})
    all_slots = [1, 2, 3, 4]
    available = [s for s in all_slots if s not in occupied_slots]
    return {"available_slots": available, "occupied_slots": occupied_slots}

# ==================== DOOR MANAGEMENT ====================

@api_router.post("/doors", response_model=Door)
async def create_door(door: DoorCreate):
    db = get_db()
    door_obj = Door(**door.model_dump())
    doc = door_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.doors.insert_one(doc)
    return door_obj

@api_router.get("/doors", response_model=List[Door])
async def get_doors():
    db = get_db()
    doors = await db.doors.find({}, {"_id": 0}).to_list(1000)
    for door in doors:
        if isinstance(door['created_at'], str):
            door['created_at'] = datetime.fromisoformat(door['created_at'])
    return doors

@api_router.put("/doors/{door_id}", response_model=Door)
async def update_door(door_id: str, door: DoorCreate):
    db = get_db()
    result = await db.doors.update_one(
        {"id": door_id},
        {"$set": door.model_dump()}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Door not found")
    
    updated_door = await db.doors.find_one({"id": door_id}, {"_id": 0})
    if updated_door and isinstance(updated_door['created_at'], str):
        updated_door['created_at'] = datetime.fromisoformat(updated_door['created_at'])
    return updated_door

@api_router.delete("/doors/{door_id}")
async def delete_door(door_id: str):
    db = get_db()
    result = await db.doors.delete_one({"id": door_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Door not found")
    return {"message": "Door deleted successfully"}

# ==================== PLATE DETECTION ====================

@api_router.post("/detections", response_model=PlateDetection)
async def create_plate_detection(detection: PlateDetectionCreate):
    db = get_db()
    
    # Check if plate owner exists
    owner = await db.plate_owners.find_one(
        {"plates": {"$in": [detection.plate_number.upper()]}},
        {"_id": 0}
    )
    
    status = "unknown"
    owner_info = None
    
    if owner:
        status = owner.get('status', 'authorized')
        owner_info = {
            "name": f"{owner['first_name']} {owner['last_name']}",
            "phone": owner['phone'],
            "site_id": owner['site_id']
        }
    
    detection_obj = PlateDetection(
        **detection.model_dump(),
        status=status,
        owner_info=owner_info
    )
    
    doc = detection_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    await db.plate_detections.insert_one(doc)
    return detection_obj

@api_router.get("/detections", response_model=List[PlateDetection])
async def get_plate_detections(limit: int = 50):
    db = get_db()
    detections = await db.plate_detections.find({}, {"_id": 0}).sort("timestamp", -1).to_list(limit)
    
    for detection in detections:
        if isinstance(detection['timestamp'], str):
            detection['timestamp'] = datetime.fromisoformat(detection['timestamp'])
    
    return detections

# ==================== VIDEO STREAMING ====================

def generate_frames_optimized():
    """Optimized video streaming with background plate detection"""
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    camera.set(cv2.CAP_PROP_FPS, 30)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    if not camera.isOpened():
        logger.error("Cannot open camera")
        return
    
    frame_count = 0
    last_plate_time = {}
    cooldown = 3  # seconds
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        current_time = datetime.now(timezone.utc).timestamp()
        
        # Process every 3rd frame for better performance
        if frame_count % 3 == 0 and detector:
            try:
                detections, ready_results = detector.detect_plate_fast(frame)
                
                # Draw detection boxes
                for detection in detections:
                    bbox = detection.get('bbox', [])
                    if len(bbox) == 4:
                        x1, y1, x2, y2 = map(int, bbox)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Process ready OCR results
                for result in ready_results:
                    plate_text = result.get('plate_text', '')
                    bbox = result.get('bbox', [])
                    
                    if plate_text and len(plate_text) >= 5:
                        # Check cooldown
                        if plate_text not in last_plate_time or \
                           (current_time - last_plate_time[plate_text]) > cooldown:
                            
                            last_plate_time[plate_text] = current_time
                            
                            # Save detection asynchronously
                            asyncio.create_task(create_plate_detection(
                                PlateDetectionCreate(
                                    plate_number=plate_text,
                                    confidence=0.85,
                                    camera_name="Webcam"
                                )
                            ))
                            
                            logger.info(f"✓ Detected: {plate_text}")
                        
                        # Draw on frame
                        if len(bbox) == 4:
                            x1, y1, x2, y2 = map(int, bbox)
                            cv2.rectangle(frame, (x1, y1 - 30), (x2, y1), (0, 255, 0), -1)
                            cv2.putText(frame, plate_text, (x1 + 5, y1 - 8),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
                
            except Exception as e:
                logger.error(f"Detection error: {e}")
        
        # Add overlay
        cv2.rectangle(frame, (10, 10), (280, 55), (0, 0, 0), -1)
        cv2.putText(frame, "EVO TEKNOLOJI", (20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (16, 185, 129), 2)
        cv2.putText(frame, "Plaka Tanima Sistemi", (20, 48),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Encode frame with optimization
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 75]
        ret, buffer = cv2.imencode('.jpg', frame, encode_param)
        if not ret:
            continue
        
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    
    camera.release()

@api_router.get("/video-feed")
async def video_feed():
    return StreamingResponse(
        generate_frames_optimized(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

# Include router
app.include_router(api_router)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
