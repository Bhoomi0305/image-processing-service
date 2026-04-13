from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    images = relationship("Image", back_populates="owner")

class Image(Base):
    __tablename__ = 'images'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    original_filename = Column(String)
    filepath = Column(String)
    status = Column(String, default="uploaded") # uploaded, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", back_populates="images")
    versions = relationship("ImageVersion", back_populates="image", cascade="all, delete-orphan")

class ImageVersion(Base):
    __tablename__ = 'image_versions'
    id = Column(Integer, primary_key=True, index=True)
    image_id = Column(Integer, ForeignKey('images.id'))
    filepath = Column(String)
    format = Column(String)
    parameters = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    image = relationship("Image", back_populates="versions")
