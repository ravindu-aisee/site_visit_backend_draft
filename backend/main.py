from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from point_controller import router as point_router
from route_controller import router as route_router
from database_manager import DatabaseManager
from models import Point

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

@app.on_event("startup")
def populate_demo_points():
    db = DatabaseManager()
    if not db.get_points():
        demo_points = [
            Point(name="Demo Room", description="A room for demonstrations", tags=["demo"], summary="Demo Room", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1"),
            Point(name="Prof's Office", description="Professor's office", tags=["office"], summary="Prof's Office", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1"),
            Point(name="User Study Room", description="Room for user studies", tags=["study"], summary="User Study Room", image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1")
        ]
        for point in demo_points:
            # Use model_dump() if available (Pydantic v2), otherwise fall back to dict() (Pydantic v1)
            try:
                db.add_point(point.model_dump())
            except AttributeError:
                db.add_point(point.dict())

@app.get("/")
def read_root():
    return {"Hello": "World"}
