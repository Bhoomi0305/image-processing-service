import requests
from celery import Celery
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.domain import Image, ImageVersion
from app.services.image_processor import apply_transformations
from app.services.storage import storage_service

celery_app = Celery("image_worker", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

@celery_app.task(name="process_image_task")
def process_image_task(image_id: int, params: dict):
    db = SessionLocal()
    try:
        # Fetch initial record
        image = db.query(Image).filter(Image.id == image_id).first()
        if not image:
            return "Image not found"

        image.status = "processing"
        db.commit()

        # Resolve output destination
        output_format = params.get("format", "JPEG")
        output_path = storage_service.get_processed_path(output_format)

        # Run Heavy IO/Compute transformations
        apply_transformations(image.filepath, output_path, params)

        # Log new version generated
        version = ImageVersion(
            image_id=image.id,
            filepath=output_path,
            format=output_format,
            parameters=params
        )
        db.add(version)
        image.status = "completed"
        db.commit()
        db.refresh(version)

        # Optional Webhook feature
        webhook_url = params.get("webhook_url")
        if webhook_url:
            try:
                requests.post(webhook_url, json={
                    "image_id": image.id,
                    "version_id": version.id,
                    "status": "completed",
                    "format": output_format
                }, timeout=5)
            except Exception as e:
                print(f"Webhook delivery failed: {e}")

        return f"Successfully processed image {image_id}"
    except Exception as e:
        image.status = "failed"
        db.commit()
        raise e
    finally:
        db.close()
