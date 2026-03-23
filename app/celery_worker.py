import os
from .database import SessionLocal
from .models import ClickDetail, URL

# Vercel's AWS Lambda environment restricts multiprocessing/shared memory.
# Importing celery directly will crash the serverless function.
IS_VERCEL = os.getenv("VERCEL") == "1"

if not IS_VERCEL:
    from celery import Celery
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    celery_app = Celery("url_shortener", broker=CELERY_BROKER_URL)
else:
    class DummyCelery:
        def task(self, *args, **kwargs):
            def decorator(func):
                func.delay = lambda *a, **kw: print("Celery ignored on Vercel")
                return func
            return decorator
    celery_app = DummyCelery()

@celery_app.task(name="log_click_detailed")
def log_click_detailed(short_code: str, browser: str, os_name: str, device: str):
    # This task logs the detailed click asynchronously
    db = SessionLocal()
    try:
        # Create click details record
        click_detail = ClickDetail(
            short_code=short_code,
            browser=browser,
            os=os_name,
            device=device
        )
        db.add(click_detail)
        
        # Also increment the overall click count for the URL
        db_url = db.query(URL).filter(URL.short_code == short_code).first()
        if db_url:
            db_url.clicks += 1
            
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error logging click details: {e}")
    finally:
        db.close()
