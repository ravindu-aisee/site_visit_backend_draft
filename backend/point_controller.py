from fastapi import APIRouter, HTTPException
from models import Point
from database_manager import DatabaseManager
from typing import List

router = APIRouter()

@router.get("/points", response_model=List[Point])
def get_points():
    db = DatabaseManager()
    return db.get_points()

@router.post("/points", response_model=Point)
def add_point(point: Point):
    db = DatabaseManager()
    db.add_point(point.dict())
    return point

@router.put("/points/{idx}", response_model=Point)
def update_point(idx: int, point: Point):
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        raise HTTPException(status_code=404, detail="Point not found")
    db.update_point(idx, point.dict())
    return point

@router.delete("/points/{idx}")
def delete_point(idx: int):
    db = DatabaseManager()
    points = db.get_points()
    if idx < 0 or idx >= len(points):
        raise HTTPException(status_code=404, detail="Point not found")
    db.delete_point(idx)
    return {"message": "Point deleted"}
