from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from ..db import SessionLocal
from ..schemas import (
    PreviewRequest,
    PreviewResult,
    ScrapeRequest,
    ScrapeResult,
    ScholarshipRequest,
)
from ..scrapers import get_scraper

router = APIRouter()


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/preview/{scraper_type}", response_model=PreviewResult)
async def preview(scraper_type: str, payload: PreviewRequest, db: Session = Depends(get_db)):
    scraper = get_scraper(scraper_type)
    try:
        async with scraper:
            if scraper_type == "scholarships":
                result = await scraper.preview(
                    payload.url,
                    selectors=payload.selectors.model_dump() if payload.selectors else None,
                )
            else:
                result = await scraper.preview(
                    payload.url,
                    selectors=payload.selectors.model_dump() if payload.selectors else None,
                )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scraper type")
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@router.post("/scrape/{scraper_type}", response_model=ScrapeResult)
async def scrape(scraper_type: str, payload: ScrapeRequest, db: Session = Depends(get_db)):
    scraper = get_scraper(scraper_type)
    try:
        async with scraper:
            if scraper_type == "scholarships":
                scholarship_payload = payload
                result = await scraper.scrape(
                    payload.url,
                    payload.limit,
                    db_session=db,
                    selectors=payload.selectors.model_dump() if payload.selectors else None,
                )
            else:
                result = await scraper.scrape(
                    payload.url,
                    payload.limit,
                    db_session=db,
                    selectors=payload.selectors.model_dump() if payload.selectors else None,
                )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scraper type")
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@router.post("/scrape/scholarships/advanced", response_model=ScrapeResult)
async def scrape_scholarships_advanced(payload: ScholarshipRequest, db: Session = Depends(get_db)):
    scraper = get_scraper("scholarships")
    try:
        async with scraper:
            result = await scraper.scrape(
                payload.url,
                payload.limit,
                db_session=db,
                selectors=payload.selectors.model_dump() if payload.selectors else None,
                keywords=payload.keywords,
                min_score=payload.min_score,
                use_browser=payload.use_browser,
            )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scraper type")
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result
