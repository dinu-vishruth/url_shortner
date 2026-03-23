# Deployment Guide

## Option 1: Docker Compose (Local & Production Server)

1. **Build and Run the Containers**:
    ```bash
    docker-compose up -d --build
    ```
2. The API will be available at `http://localhost:3000`. This spins up FastAPI, PostgreSQL, Redis, and a Celery worker.

## Option 2: Render.com (Managed cloud)

Since this app uses multiple services (PostgreSQL, Redis, Web Service, Background Worker), Render is a great option.

1. **Database**: Create a "PostgreSQL" instance on Render.
2. **Redis**: Create a "Redis" instance on Render.
3. **Web Service**:
    - Connect GitHub repo.
    - Environment: `Docker` (or Node/Python depends, but since we have a Dockerfile, you can use Docker runtime).
    - Set environment variables: `DATABASE_URL`, `REDIS_URL`, `CELERY_BROKER_URL`, and `SECRET_KEY`.
4. **Background Worker** (Optional but needed for analytics logging):
    - Create a "Background Worker" service using the same repo.
    - Start Command: `celery -A app.celery_worker.celery_app worker --loglevel=info`
    - Provide the same environment variables.

## Option 3: AWS

1. Use **AWS RDS** for PostgreSQL.
2. Use **Amazon ElastiCache** for Redis.
3. Deploy the FastAPI app via **AWS App Runner** or **ECS**.
4. Run Celery workers on ECS or **EC2**.
