import os
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from ua_parser import user_agent_parser
import redis

from .. import models, schemas, database, auth
from ..redis_client import get_redis
from ..celery_worker import log_click_detailed

router = APIRouter(tags=["urls"])

PORT = os.getenv("PORT", "3000")

@router.post("/shorten", response_model=schemas.URLResponse)
def shorten_url(url_data: schemas.URLCreate, request: Request, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    user_id = current_user.id if current_user else None
    
    # Generate a simple 6 char code
    short_code = secrets.token_hex(3)
    
    new_url = models.URL(
        original_url=str(url_data.url),
        short_code=short_code,
        user_id=user_id
    )
    db.add(new_url)
    try:
        db.commit()
        db.refresh(new_url)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error")
        
    domain = os.getenv("DOMAIN", str(request.base_url).rstrip('/'))
        
    return {
        "original_url": new_url.original_url,
        "short_code": short_code,
        "short_url": f"{domain}/{short_code}"
    }

@router.get("/{short_code:[a-zA-Z0-9_-]+}")
def redirect_to_url(short_code: str, request: Request, db: Session = Depends(database.get_db)):
    # Analytics Parsing
    user_agent = request.headers.get("user-agent", "")
    parsed_ua = user_agent_parser.Parse(user_agent)
    
    browser = parsed_ua.get("user_agent", {}).get("family", "Unknown")
    os_name = parsed_ua.get("os", {}).get("family", "Unknown")
    device = parsed_ua.get("device", {}).get("family", "Desktop")
    if device == "Other":
        device = "Desktop"

    # Log detailed click asynchronously via Celery
    try:
        log_click_detailed.delay(short_code, browser, os_name, device)
    except Exception as e:
        print(f"Celery enqueue failed (Likely Redis is offline): {e}")

    # 1. Check Redis Cache
    redis_client = get_redis()
    try:
        cached_url = redis_client.get(short_code)
        if cached_url:
            print("Cache Hit")
            return RedirectResponse(url=cached_url)
    except Exception as e:
        print(f"Redis error: {e}")

    # 2. Check Database
    db_url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found")
        
    print("Cache Miss - DB Hit")
    
    # 3. Store in Redis
    try:
        redis_client.setex(short_code, 3600, db_url.original_url) # Expire in 1 hr
    except Exception as e:
        print(f"Redis error: {e}")

    return RedirectResponse(url=db_url.original_url)
