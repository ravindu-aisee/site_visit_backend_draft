from fastapi import APIRouter, HTTPException
from typing import List
from models import Site, SiteWithId
from database_manager import DatabaseManager

router = APIRouter()
db = DatabaseManager()

@router.get("/sites", response_model=List[SiteWithId])
def get_sites():
    sites = db.get_sites()
    return sites

@router.post("/sites", response_model=SiteWithId)
def create_site(site: Site):
    site_data = site.model_dump()
    result = db.add_site(site_data)
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to create site")
    return result

@router.put("/sites/{site_id}", response_model=SiteWithId)
def update_site(site_id: int, site: Site):
    site_data = site.model_dump()
    result = db.update_site(site_id, site_data)
    if result is None:
        raise HTTPException(status_code=404, detail="Site not found")
    return result

@router.delete("/sites/{site_id}")
def delete_site(site_id: int):
    result = db.delete_site(site_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Site not found")
    return {"message": "Site deleted successfully"}