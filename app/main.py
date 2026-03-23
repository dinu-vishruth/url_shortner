from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from . import models
from .database import engine
from .routers import auth, urls, stats

# Create all tables in DB (for simple dev flow, matching previous behavior).
# In production, use Alembic for migrations.
# We skip this on Vercel because synchronous DB connections on boot can exceed the 10s timeout.
if os.getenv("VERCEL") != "1":
    try:
        models.Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Warning: Database connection failed on startup: {e}")
app = FastAPI(title="URL Shortener API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(stats.router)
app.include_router(urls.router)

# Mount frontend public static directory if it exists
# Use abspath to resolve correctly in both local and Vercel environments
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
public_dir = os.path.join(_project_root, "public")
if os.path.exists(public_dir):
    app.mount("/", StaticFiles(directory=public_dir, html=True), name="public")
