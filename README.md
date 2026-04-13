# Image Processing & AI Service Backend

A highly scalable, production-ready REST API that handles image manipulation pipelines asynchronously. Built on the modern Python stack including FastAPI, Celery, OpenCV, and SQLite.

## 🚀 Quick Setup (Docker)

Ensure Docker and Docker Compose are installed.
1. Build and boot the stack:
   ```bash
   docker-compose up --build
   ```
2. The service is immediately live at: `http://localhost:8000`
3. Swagger Auto-Documentation is available at: `http://localhost:8000/docs`

## 🐍 Local Setup (Without Docker)

1. Install Python 3.11+ and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

4. The service is live at: `http://localhost:8000`
5. Swagger Auto-Documentation is available at: `http://localhost:8000/docs`

## 📋 Features

- User authentication with JWT
- Image upload and processing
- Asynchronous task processing with Celery
- SQLite database for simplicity
- OpenCV for image manipulations
- RESTful API with FastAPI

## 🔧 Configuration

Update `app/core/config.py` for your environment settings. For production, use environment variables or .env file.

Note: This version uses SQLite instead of PostgreSQL for local development. Change `DATABASE_URL` in `config.py` to use PostgreSQL if needed.
