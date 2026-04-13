from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import auth_router, image_router
from app.db.session import engine, Base

# Automatically spin up DB tables (Use Alembic for migrations in true production)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Image Processing Service API",
    description="Production-ready API for async uploading, transforming, and face detection.",
    version="1.0.0"
)

# Standard permissive CORS 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Application Route Registration
app.include_router(auth_router)
app.include_router(image_router)

@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Image Processing Service is online"}
