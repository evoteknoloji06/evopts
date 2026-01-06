from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from typing import List
import cv2
from datetime import datetime, timezone
import json
import uuid
import threading
from queue import Queue

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from database import get_db
from models import (
    Site, SiteCreate, BlockCreate,
    PlateOwner, PlateOwnerCreate,
    Camera, CameraCreate,
    Door, DoorCreate,
    PlateDetection, PlateDetectionCreate
)

app = FastAPI(title="Plate Recognition System")
api_router = APIRouter(prefix="/api")

from plate_detector_optimized import PlateDetectorOptimized

detector = None
detection_save_queue = Queue(maxsize=50)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def save_detection_worker():
    """Arka plan thread - tespit kaydetme"""
    while True:
        try:
            detection_data = detection_save_queue.get(timeout=1)
            if detection_data is None:
                break
            
            # Veritabanına kaydet
            db = get_db()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            plate_number = detection_data['plate_number']
            confidence = detection_data['confidence']
            camera_name = detection_data.get('camera_name', 'Webcam')
            
            # Plaka sahibini kontrol et
            row = cursor.execute(
                "SELECT * FROM plate_owners WHERE plates LIKE ?",
                (f'%{plate_number.upper()}%',)
            ).fetchone()
            
            status = "unknown"
            owner_info = None
            
            if row:
                owner = dict(row)
                status = owner.get('status', 'authorized')
                owner_info = json.dumps({
                    "name": f"{owner['first_name']} {owner['last_name']}",
                    "phone": owner['phone'],
                    "site_id": owner['site_id']
                })
            
            detection_id = str(uuid.uuid4())
            timestamp = datetime.now(timezone.utc).isoformat()
            
            cursor.execute(
                "INSERT INTO plate_detections (id, plate_number, confidence, timestamp, camera_id, camera_name, owner_info, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (detection_id, plate_number, confidence, timestamp, None, camera_name, owner_info, status)
            )
            conn.commit()
            
            logger.info(f"✓ Saved detection: {plate_number} ({status})")
            
        except Exception as e:
            logger.error(f"Detection save error: {e}")

# Kaydetme thread'ini başlat
save_thread = threading.Thread(target=save_detection_worker, daemon=True)
save_thread.start()

@app.on_event("startup")
async def startup_event():
    global detector
    detector = PlateDetectorOptimized()
    logger.info("✓ Server started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    if detector:
        detector.cleanup()
    detection_save_queue.put(None)
    db = get_db()
    db.close()
    logger.info("Server shutdown complete")

@api_router.get("/")
async def root():
    return {"message": "Plate Recognition System Active", "version": "2.0"}

@api_router.get("/test")
async def test_connection():
    try:
        db = get_db()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sites")
        count = cursor.fetchone()[0]
        return {
            "status": "OK",
            "database": "Connected",
            "sites_count": count,
            "message": "Backend is working properly!"
        }
    except Exception as e:
        return {
            "status": "ERROR",
            "database": "Failed",
            "error": str(e)
        }

@api_router.get("/stats")
async def get_statistics():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    total = cursor.execute("SELECT COUNT(*) FROM plate_detections").fetchone()[0]
    
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    today = cursor.execute("SELECT COUNT(*) FROM plate_detections WHERE timestamp >= ?", (today_start,)).fetchone()[0]
    
    authorized = cursor.execute("SELECT COUNT(*) FROM plate_detections WHERE status = 'authorized'").fetchone()[0]
    guests = cursor.execute("SELECT COUNT(*) FROM plate_detections WHERE status = 'guest'").fetchone()[0]
    banned = cursor.execute("SELECT COUNT(*) FROM plate_detections WHERE status = 'banned'").fetchone()[0]
    
    return {
        "total_entries": total,
        "today_entries": today,
        "authorized_vehicles": authorized,
        "guests": guests,
        "banned_vehicles": banned
    }

# SITE MANAGEMENT
@api_router.post("/sites")
async def create_site(site: SiteCreate):
    try:
        logger.info(f"Creating site: {site.name}")
        db = get_db()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        site_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        
        cursor.execute(
            "INSERT INTO sites (id, name, blocks, created_at) VALUES (?, ?, ?, ?)",
            (site_id, site.name, '[]', created_at)
        )
        conn.commit()
        
        result = {"id": site_id, "name": site.name, "blocks": [], "created_at": created_at}
        logger.info(f"Site created successfully: {site_id}")
        return result
    except Exception as e:
        logger.error(f"Error creating site: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/sites")
async def get_sites():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    rows = cursor.execute("SELECT * FROM sites").fetchall()
    sites = []
    for row in rows:
        site = dict(row)
        site['blocks'] = json.loads(site['blocks']) if site['blocks'] else []
        sites.append(site)
    return sites

@api_router.delete("/sites/{site_id}")
async def delete_site(site_id: str):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM sites WHERE id = ?", (site_id,))
    conn.commit()
    
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Site not found")
    return {"message": "Site deleted"}

@api_router.post("/sites/blocks")
async def add_block(block: BlockCreate):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    row = cursor.execute("SELECT blocks FROM sites WHERE id = ?", (block.site_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Site not found")
    
    blocks = json.loads(row['blocks']) if row['blocks'] else []
    blocks.append({"name": block.name, "apartment_count": block.apartment_count})
    
    cursor.execute("UPDATE sites SET blocks = ? WHERE id = ?", (json.dumps(blocks), block.site_id))
    conn.commit()
    
    return {"message": "Block added"}

# PLATE OWNERS
@api_router.post("/plate-owners")
async def create_plate_owner(owner: PlateOwnerCreate):
    if len(owner.plates) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 plates allowed")
    
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    owner_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    
    cursor.execute(
        "INSERT INTO plate_owners (id, first_name, last_name, phone, plates, site_id, block_name, apartment_number, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (owner_id, owner.first_name, owner.last_name, owner.phone, json.dumps(owner.plates), 
         owner.site_id, owner.block_name, owner.apartment_number, owner.status, created_at)
    )
    conn.commit()
    
    return {"id": owner_id, **owner.model_dump(), "created_at": created_at}

@api_router.get("/plate-owners")
async def get_plate_owners():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    rows = cursor.execute("SELECT * FROM plate_owners").fetchall()
    owners = []
    for row in rows:
        owner = dict(row)
        owner['plates'] = json.loads(owner['plates']) if owner['plates'] else []
        owners.append(owner)
    return owners

@api_router.delete("/plate-owners/{owner_id}")
async def delete_plate_owner(owner_id: str):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM plate_owners WHERE id = ?", (owner_id,))
    conn.commit()
    
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Owner not found")
    return {"message": "Owner deleted"}

# CAMERAS
@api_router.post("/cameras")
async def create_camera(camera: CameraCreate):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    existing = cursor.execute("SELECT id FROM cameras WHERE slot = ? AND is_active = 1", (camera.slot,)).fetchone()
    if existing:
        raise HTTPException(status_code=400, detail=f"Slot {camera.slot} is already occupied")
    
    camera_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    
    cursor.execute(
        "INSERT INTO cameras (id, name, camera_type, direction, slot, source, username, password, door_id, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (camera_id, camera.name, camera.camera_type, camera.direction, camera.slot, camera.source,
         camera.username, camera.password, camera.door_id, 1, created_at)
    )
    conn.commit()
    
    return {"id": camera_id, **camera.model_dump(), "is_active": True, "created_at": created_at}

@api_router.get("/cameras")
async def get_cameras():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    rows = cursor.execute("SELECT * FROM cameras").fetchall()
    return [dict(row) for row in rows]

@api_router.delete("/cameras/{camera_id}")
async def delete_camera(camera_id: str):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("UPDATE cameras SET is_active = 0 WHERE id = ?", (camera_id,))
    conn.commit()
    
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Camera not found")
    return {"message": "Camera deactivated"}

@api_router.get("/cameras/available-slots")
async def get_available_slots():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    occupied = cursor.execute("SELECT slot FROM cameras WHERE is_active = 1").fetchall()
    occupied_slots = [row['slot'] for row in occupied]
    available = [s for s in [1, 2, 3, 4] if s not in occupied_slots]
    
    return {"available_slots": available, "occupied_slots": occupied_slots}

# DOORS
@api_router.post("/doors")
async def create_door(door: DoorCreate):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    door_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    
    cursor.execute(
        "INSERT INTO doors (id, name, ip_address, endpoint, created_at) VALUES (?, ?, ?, ?, ?)",
        (door_id, door.name, door.ip_address, door.endpoint, created_at)
    )
    conn.commit()
    
    return {"id": door_id, **door.model_dump(), "created_at": created_at}

@api_router.get("/doors")
async def get_doors():
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    rows = cursor.execute("SELECT * FROM doors").fetchall()
    return [dict(row) for row in rows]

@api_router.delete("/doors/{door_id}")
async def delete_door(door_id: str):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM doors WHERE id = ?", (door_id,))
    conn.commit()
    
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Door not found")
    return {"message": "Door deleted"}

# PLATE DETECTIONS
@api_router.post("/detections")
async def create_plate_detection(detection: PlateDetectionCreate):
    # Thread-safe kaydetme için kuyruğa ekle
    try:
        detection_save_queue.put_nowait({
            'plate_number': detection.plate_number,
            'confidence': detection.confidence,
            'camera_name': detection.camera_name
        })
        return {"message": "Detection queued"}
    except:
        return {"message": "Queue full, detection dropped"}

@api_router.get("/detections")
async def get_plate_detections(limit: int = 50):
    db = get_db()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    rows = cursor.execute(
        "SELECT * FROM plate_detections ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    ).fetchall()
    
    detections = []
    for row in rows:
        det = dict(row)
        if det['owner_info']:
            det['owner_info'] = json.loads(det['owner_info'])
        detections.append(det)
    return detections

# VIDEO STREAMING
def generate_frames_optimized():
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
    cooldown = 3
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        current_time = datetime.now(timezone.utc).timestamp()
        
        # Her 3. frame'i işle
        if frame_count % 3 == 0 and detector:
            try:
                detections, ready_results = detector.detect_plate_fast(frame)
                
                # Tespit kutularını çiz
                for detection in detections:
                    bbox = detection.get('bbox', [])
                    if len(bbox) == 4:
                        x1, y1, x2, y2 = map(int, bbox)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # OCR sonuçlarını işle
                for result in ready_results:
                    plate_text = result.get('plate_text', '')
                    bbox = result.get('bbox', [])
                    
                    if plate_text and len(plate_text) >= 5:
                        # Cooldown kontrolü
                        if plate_text not in last_plate_time or \
                           (current_time - last_plate_time[plate_text]) > cooldown:
                            
                            last_plate_time[plate_text] = current_time
                            
                            # Thread-safe kaydetme
                            try:
                                detection_save_queue.put_nowait({
                                    'plate_number': plate_text,
                                    'confidence': 0.85,
                                    'camera_name': 'Webcam'
                                })
                                logger.info(f"✓ Queued detection: {plate_text}")
                            except:
                                logger.warning("Detection queue full")
                        
                        # Frame üzerine yaz
                        if len(bbox) == 4:
                            x1, y1, x2, y2 = map(int, bbox)
                            cv2.rectangle(frame, (x1, y1 - 35), (x2, y1), (0, 255, 0), -1)
                            cv2.putText(frame, plate_text, (x1 + 5, y1 - 10),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
                
            except Exception as e:
                logger.error(f"Detection error: {e}")
        
        # Overlay
        cv2.rectangle(frame, (10, 10), (280, 55), (0, 0, 0), -1)
        cv2.putText(frame, "EVO TEKNOLOJI", (20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (16, 185, 129), 2)
        cv2.putText(frame, "Plaka Tanima Sistemi", (20, 48),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Encode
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

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=False,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
