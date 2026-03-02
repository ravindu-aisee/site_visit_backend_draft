from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from point_controller import router as point_router
from route_controller import router as route_router
from site_controller import router as site_router
from database_manager import DatabaseManager
from models import Point, Site

app = FastAPI()

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(point_router)
app.include_router(route_router)
app.include_router(site_router)

@app.on_event("startup")
def populate_demo_data():
    db = DatabaseManager()
    
    # Check if we have any sites, if not create Innovation 4 as default
    sites = db.get_sites()
    if not sites:
        default_site = Site(
            name="Innovation 4", 
            description="Default site for route planning", 
            location="University Campus"
        )
        db.add_site(default_site.model_dump())
        sites = db.get_sites()
    
    # Use the first site (Innovation 4) for demo points
    site_id = sites[0]["id"]
    
    # Add demo points if none exist
    if not db.get_points():
        demo_points = [
            Point(site_id=site_id, name="Demo Room", description="A room for demonstrations", tags=["demo"], summary="Demo Room", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1"),
            Point(site_id=site_id, name="Prof's Office", description="Professor's office", tags=["office"], summary="Prof's Office", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1"),
            Point(site_id=site_id, name="User Study Room", description="Room for user studies", tags=["study"], summary="User Study Room", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1")
        ]
        for point in demo_points:
            db.add_point(point.model_dump())

@app.get("/")
def read_root():
    return {"Hello": "World"}
