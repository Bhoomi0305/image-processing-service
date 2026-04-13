from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any, List
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class ProcessParams(BaseModel):
    resize: Optional[Dict[str, int]] = None  # Example: {"width": 800, "height": 600}
    crop: Optional[Dict[str, int]] = None    # Example: {"left": 0, "top": 0, "right": 200, "bottom": 200}
    rotate: Optional[int] = None             # Degrees (e.g., 90, 180)
    filter: Optional[str] = None             # Options: grayscale, blur, edge
    detect_faces: Optional[bool] = False     # Triggers OpenCV AI detection
    format: Optional[str] = "JPEG"           # Output format: JPEG, PNG, WEBP
    webhook_url: Optional[str] = None        # Fires upon completion

class ImageVersionResponse(BaseModel):
    id: int
    format: str
    parameters: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ImageResponse(BaseModel):
    id: int
    original_filename: str
    status: str
    created_at: datetime
    versions: List[ImageVersionResponse] = []
    
    class Config:
        from_attributes = True
