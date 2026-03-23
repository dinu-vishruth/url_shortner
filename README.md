# Global Scale URL Shortener (Python Stack)

Moved to a modern Python stack using FastAPI, PostgreSQL, SQLAlchemy, JWT, Redis, Celery, and Docker.

## Prerequisites
1. **Docker & Docker Compose**: [Download & Install](https://docs.docker.com/get-docker/)

## Option 1: Installation & Usage (Using Docker - Recommended)
1. Open your terminal/command prompt.
2. Navigate to this folder:
    ```bash
    cd c:\Users\Dinu\Documents\url_shortner
    ```
3. Copy `.env.example` to `.env` (optional, for custom config).
4. Build and start the services:
    ```bash
    docker-compose up --build
    ```

## Option 2: Running Locally Without Docker
If you want to run the python app directly:
1. Ensure **PostgreSQL** and **Redis** are installed and running locally.
2. Update `.env.example` to `.env` and set your local database/redis connections.
3. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4. Run the Uvicorn server:
    ```bash
    uvicorn app.main:app --reload --port 3000
    ```
5. *(Optional)* Run the celery worker in another terminal:
    ```bash
    celery -A app.celery_worker.celery_app worker --loglevel=info
    ```

## Accessing the API
Once running, open your browser and visit:
- [http://localhost:3000](http://localhost:3000)
- [http://localhost:3000/docs](http://localhost:3000/docs) (Swagger UI for API endpoints)

## Features
- **FastAPI Backend**: High performance and automatic interactive API docs.
- **PostgreSQL Database**: Robust relational database for URLs, Users, and Analytics.
- **Redis Caching**: Caches redirected URLs to reduce database load.
- **Celery Background Tasks**: Processes detailed analytics logging asynchronously.
- **Authentication**: JWT-based user authentication.
