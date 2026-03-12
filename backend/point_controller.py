from fastapi import APIRouter, HTTPException, Query
from models import Point, PointWithId
from database_manager import DatabaseManager
from typing import List, Optional
from logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/points", response_model=List[PointWithId])
def get_points(
    site_id: Optional[int] = Query(None, description="Filter points by site ID"),
):
    logger.info(f"[GET /points] site_id={site_id}")
    db = DatabaseManager()
    points = db.get_points(site_id)
    logger.info(f"[GET /points] Returning {len(points)} point(s)")
    return points


@router.post("/points", response_model=PointWithId)
def add_point(point: Point):
    logger.info(f"[POST /points] Input: {point.model_dump()}")
    db = DatabaseManager()
    result = db.add_point(point.model_dump())
    if result is None:
        logger.error("[POST /points] DB returned None — failed to create point")
        raise HTTPException(status_code=500, detail="Failed to create point")
    logger.info(f"[POST /points] Created point id={result.get('id')}")
    return result


@router.put("/points/{idx}", response_model=PointWithId)
def update_point(idx: int, point: Point):
    logger.info(f"[PUT /points/{idx}] Input: {point.model_dump()}")
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        logger.warning(f"[PUT /points/{idx}] Not found (total={len(points)})")
        raise HTTPException(status_code=404, detail="Point not found")
    result = db.update_point(idx, point.model_dump())
    if result is None:
        logger.error(f"[PUT /points/{idx}] DB returned None — failed to update")
        raise HTTPException(status_code=500, detail="Failed to update point")
    logger.info(f"[PUT /points/{idx}] Updated successfully")
    return result


@router.delete("/points/{idx}")
def delete_point(idx: int):
    logger.info(f"[DELETE /points/{idx}]")
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        logger.warning(f"[DELETE /points/{idx}] Not found (total={len(points)})")
        raise HTTPException(status_code=404, detail="Point not found")
    db.delete_point(idx)
    logger.info(f"[DELETE /points/{idx}] Deleted successfully")
    return {"message": "Point deleted"}
