import os
import shutil
import uuid
from fastapi import UploadFile
from app.core.config import settings

class StorageService:
    """
    Abstracts local file storage operations.
    In a true production environment, this class could be inherited to implement S3 (boto3) storage.
    """
    def __init__(self):
        self.base_dir = settings.STORAGE_DIR
        self.uploads_dir = os.path.join(self.base_dir, "uploads")
        self.processed_dir = os.path.join(self.base_dir, "processed")
        
        os.makedirs(self.uploads_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def save_upload(self, file: UploadFile) -> str:
        ext = file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{ext}"
        filepath = os.path.join(self.uploads_dir, unique_filename)
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return filepath
    
    def get_processed_path(self, format: str) -> str:
        unique_filename = f"{uuid.uuid4()}.{format.lower()}"
        return os.path.join(self.processed_dir, unique_filename)

storage_service = StorageService()
