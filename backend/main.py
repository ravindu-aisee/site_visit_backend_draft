from fastapi import FastAPI
from .point_controller import router as point_router
from .route_controller import router as route_router

app = FastAPI()

app.include_router(point_router)
app.include_router(route_router)

@app.get("/")
def read_root():
    return {"Hello": "World"}
