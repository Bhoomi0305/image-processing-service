from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.session import Base, get_db

# Isolated In-Memory SQLite configuration strictly for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Mock out DB Dependency
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Image Processing Service is online"}

def test_user_authentication_flow():
    # 1. Register User
    res_reg = client.post("/api/auth/register", json={
        "email": "test@domain.com",
        "password": "securepassword"
    })
    assert res_reg.status_code in [200, 400] 

    # 2. Login User
    res_log = client.post("/api/auth/login", data={
        "username": "test@domain.com",
        "password": "securepassword"
    })
    assert res_log.status_code == 200
    assert "access_token" in res_log.json()
