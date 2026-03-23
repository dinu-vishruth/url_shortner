from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, database, auth

router = APIRouter(tags=["stats"])

@router.get("/api/user/links", response_model=List[schemas.URLStats])
def get_user_links(db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    urls = db.query(models.URL).filter(models.URL.user_id == current_user.id).order_by(models.URL.created_at.desc()).all()
    return urls

@router.delete("/api/links/{id}")
def delete_link(id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    url = db.query(models.URL).filter(models.URL.id == id, models.URL.user_id == current_user.id).first()
    if not url:
        raise HTTPException(status_code=404, detail="Link not found or not authorized")
    
    db.delete(url)
    db.commit()
    return {"message": "Deleted successfully"}

@router.get("/api/links/{short_code}/analytics", response_model=List[schemas.ClickStat])
def get_link_analytics(short_code: str, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify ownership
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    if not url or url.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    clicks = db.query(models.ClickDetail).filter(models.ClickDetail.short_code == short_code).all()
    return clicks

@router.get("/api/stats/{short_code}", response_model=schemas.URLStats)
def get_public_stats(short_code: str, db: Session = Depends(database.get_db)):
    url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    if not url:
        raise HTTPException(status_code=404, detail="Not found")
    return url
