from fastapi import APIRouter, HTTPException
from typing import List
from models import Site, SiteWithId
from database_manager import DatabaseManager
from logger import get_logger

logger = get_logger(__name__)

router = APIRouter()
db = DatabaseManager()


@router.get("/sites", response_model=List[SiteWithId])
def get_sites():
    logger.info("[GET /sites]")
    sites = db.get_sites()
    logger.info(f"[GET /sites] Returning {len(sites)} site(s)")
    return sites


@router.post("/sites", response_model=SiteWithId)
def create_site(site: Site):
    logger.info(f"[POST /sites] Input: {site.model_dump()}")
    site_data = site.model_dump()
    result = db.add_site(site_data)
    if result is None:
        logger.error("[POST /sites] DB returned None — failed to create site")
        raise HTTPException(status_code=500, detail="Failed to create site")
    logger.info(f"[POST /sites] Created site id={result.get('id')}")
    return result


@router.put("/sites/{site_id}", response_model=SiteWithId)
def update_site(site_id: int, site: Site):
    logger.info(f"[PUT /sites/{site_id}] Input: {site.model_dump()}")
    site_data = site.model_dump()
    result = db.update_site(site_id, site_data)
    if result is None:
        logger.warning(f"[PUT /sites/{site_id}] Not found")
        raise HTTPException(status_code=404, detail="Site not found")
    logger.info(f"[PUT /sites/{site_id}] Updated successfully")
    return result


@router.delete("/sites/{site_id}")
def delete_site(site_id: int):
    logger.info(f"[DELETE /sites/{site_id}]")
    result = db.delete_site(site_id)
    if result is None:
        logger.warning(f"[DELETE /sites/{site_id}] Not found")
        raise HTTPException(status_code=404, detail="Site not found")
    logger.info(f"[DELETE /sites/{site_id}] Deleted successfully")
    return {"message": "Site deleted successfully"}
