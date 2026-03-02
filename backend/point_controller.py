from fastapi import APIRouter, HTTPException, Query
from models import Point, PointWithId
from database_manager import DatabaseManager
from typing import List, Optional

router = APIRouter()

@router.get("/points", response_model=List[PointWithId])
def get_points(site_id: Optional[int] = Query(None, description="Filter points by site ID")):
    db = DatabaseManager()
    return db.get_points(site_id)

@router.post("/points", response_model=PointWithId)
def add_point(point: Point):
    db = DatabaseManager()
    result = db.add_point(point.model_dump())
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to create point")
    return result

@router.put("/points/{idx}", response_model=PointWithId)
def update_point(idx: int, point: Point):
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        raise HTTPException(status_code=404, detail="Point not found")
    result = db.update_point(idx, point.model_dump())
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to update point")
    return result

@router.delete("/points/{idx}")
def delete_point(idx: int):
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        raise HTTPException(status_code=404, detail="Point not found")
    db.delete_point(idx)
    return {"message": "Point deleted"}
