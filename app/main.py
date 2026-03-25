from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from . import models
from .database import engine
from .routers import auth, urls, stats

_tables_created = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (works for both local and Vercel)
    global _tables_created
    if not _tables_created:
        try:
            models.Base.metadata.create_all(bind=engine)
            _tables_created = True
            print("Database tables ensured.")
        except Exception as e:
            print(f"Warning: Database table creation failed: {e}")
    yield

app = FastAPI(title="URL Shortener API", lifespan=lifespan)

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
