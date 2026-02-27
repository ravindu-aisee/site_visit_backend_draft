from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .point_controller import router as point_router
from .route_controller import router as route_router
from .database import InMemoryDatabase
from .models import Point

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
    db = InMemoryDatabase()
    if not db.get_points():
        demo_points = [
            Point(name="Demo Room", description="A room for demonstrations", tags=["demo"], summary="Demo Room"),
            Point(name="Prof's Office", description="Professor's office", tags=["office"], summary="Prof's Office"),
            Point(name="User Study Room", description="Room for user studies", tags=["study"], summary="User Study Room")
        ]
        for point in demo_points:
            db.add_point(point.dict())

@app.get("/")
def read_root():
    return {"Hello": "World"}
