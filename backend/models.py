from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
import uuid

# Site Management Models
class Block(BaseModel):
    name: str
    apartment_count: int

class Site(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    blocks: List[Block] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SiteCreate(BaseModel):
    name: str

class BlockCreate(BaseModel):
    site_id: str
    name: str
    apartment_count: int

# Plate Management Models
class PlateOwner(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    first_name: str
    last_name: str
    phone: str
    plates: List[str] = []  # Up to 5 plates
    site_id: str
    block_name: Optional[str] = None
    apartment_number: Optional[str] = None
    status: str = "authorized"  # authorized, banned
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PlateOwnerCreate(BaseModel):
    first_name: str
    last_name: str
    phone: str
    plates: List[str]
    site_id: str
    block_name: Optional[str] = None
    apartment_number: Optional[str] = None
    status: str = "authorized"

# Camera Management Models
class Camera(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    camera_type: str  # webcam, rtsp
    direction: str  # entrance, exit
    slot: int  # 1, 2, 3, 4
    source: str  # camera id or rtsp url
    username: Optional[str] = None
    password: Optional[str] = None
    door_id: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CameraCreate(BaseModel):
    name: str
    camera_type: str
    direction: str
    slot: int
    source: str
    username: Optional[str] = None
    password: Optional[str] = None
    door_id: Optional[str] = None

# Door Management Models
class Door(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    ip_address: str
    endpoint: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DoorCreate(BaseModel):
    name: str
    ip_address: str
    endpoint: str

# Plate Detection Models
class PlateDetection(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    plate_number: str
    confidence: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    camera_id: Optional[str] = None
    camera_name: str = "Webcam"
    owner_info: Optional[dict] = None
    status: str = "unknown"  # authorized, banned, guest, unknown

class PlateDetectionCreate(BaseModel):
    plate_number: str
    confidence: float
    camera_id: Optional[str] = None
    camera_name: str = "Webcam"
