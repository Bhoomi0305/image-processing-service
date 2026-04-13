from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.models.domain import User, Image, ImageVersion
from app.schemas.dto import UserCreate, UserResponse, Token, ImageResponse, ProcessParams
from app.core.security import get_password_hash, verify_password, create_access_token, get_current_user
from app.services.storage import storage_service
from app.workers.tasks import process_image_task

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication"])
image_router = APIRouter(prefix="/api/images", tags=["Images"])

@auth_router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = get_password_hash(user.password)
    new_user = User(email=user.email, hashed_password=hashed_pwd)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@auth_router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@image_router.post("/upload", response_model=ImageResponse)
def upload_image(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image")
    
    filepath = storage_service.save_upload(file)
    
    image = Image(user_id=current_user.id, original_filename=file.filename, filepath=filepath)
    db.add(image)
    db.commit()
    db.refresh(image)
    return image

@image_router.post("/{image_id}/process")
def process_image(image_id: int, params: ProcessParams, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    image = db.query(Image).filter(Image.id == image_id, Image.user_id == current_user.id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Enqueue background Celery task
    process_image_task.delay(image.id, params.model_dump())
    return {"message": "Image processing task queued successfully", "image_id": image.id}

@image_router.get("/", response_model=List[ImageResponse])
def list_images(skip: int = 0, limit: int = 10, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Image).filter(Image.user_id == current_user.id).offset(skip).limit(limit).all()

@image_router.get("/{image_id}", response_model=ImageResponse)
def get_image(image_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    image = db.query(Image).filter(Image.id == image_id, Image.user_id == current_user.id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    return image

@image_router.get("/download/{version_id}")
def download_image_version(version_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    version = db.query(ImageVersion).join(Image).filter(
        ImageVersion.id == version_id, 
        Image.user_id == current_user.id
    ).first()
    
    if not version:
        raise HTTPException(status_code=404, detail="Image version not found")
    
    return FileResponse(version.filepath, media_type=f"image/{version.format.lower()}")
