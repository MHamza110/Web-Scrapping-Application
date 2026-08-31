from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import FileResponse, StreamingResponse
from typing import List
from sqlalchemy.orm import Session

from ..db import SessionLocal
from .. import models
from ..schemas import TaskOut
from ..scrapers.base import BaseScraper

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/tasks", response_model=List[TaskOut])
def list_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    results = db.query(models.Task).order_by(models.Task.created_at.desc()).offset(skip).limit(limit).all()
    return results


@router.get("/download/{filename}")
def download_csv(filename: str, db=Depends(get_db)):
    try:
        filepath = BaseScraper.resolve(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return FileResponse(filepath, media_type="text/csv", filename=filename)
