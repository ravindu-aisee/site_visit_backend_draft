import asyncio
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket

# Suppress the harmless WinError 10054 that asyncio logs when an MCP HTTP/2 client
# disconnects abruptly (ProactorEventLoop pipe cleanup). The requests succeed fine;
# this is purely cosmetic noise. uvicorn owns the event loop so we cannot switch
# loop policies from inside main.py — the logging filter is the reliable fix.
class _SuppressConnectionReset(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        exc = record.exc_info[1] if record.exc_info else None
        if isinstance(exc, ConnectionResetError):
            return False
        if "_ProactorBasePipeTransport" in record.getMessage():
            return False
        return True

logging.getLogger("asyncio").addFilter(_SuppressConnectionReset())
from fastapi.middleware.cors import CORSMiddleware
from point_controller import router as point_router
from route_controller import router as route_router
from site_controller import router as site_router
from agent_controller import router as agent_router
from location_controller import router as location_router
from demo_controller import router as demo_router
from ask_controller import router as ask_router
from database_manager import DatabaseManager
from models import Point, Site
from mcp_server import mcp
import websockets

AGENT_WS_URL = (
    os.getenv("AGENT_URL", "http://localhost:8001")
    .replace("http://", "ws://")
    .replace("https://", "wss://")
)

# Build the MCP ASGI app once — its lifespan_context is what we need below.
_mcp_asgi = mcp.streamable_http_app()


def _populate_demo_data() -> None:
    db = DatabaseManager()
    sites = db.get_sites()
    if not sites:
        db.add_site(
            Site(
                name="Innovation 4",
                description="Default site for route planning",
                location="University Campus",
            ).model_dump()
        )
        sites = db.get_sites()
    site_id = sites[0]["id"]
    if not db.get_points():
        demo_points = [
            Point(
                site_id=site_id,
                name="Demo Room",
                description="A room for demonstrations",
                tags=["demo"],
                summary="Demo Room",
                image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1",
            ),
            Point(
                site_id=site_id,
                name="Prof's Office",
                description="Professor's office",
                tags=["office"],
                summary="Prof's Office",
                image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1",
            ),
            Point(
                site_id=site_id,
                name="User Study Room",
                description="Room for user studies",
                tags=["study"],
                summary="User Study Room",
                image_url="https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1",
            ),
        ]
        for point in demo_points:
            db.add_point(point.model_dump())


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Starlette does NOT propagate lifespan events to mounted sub-apps.
    # We must manually run the MCP sub-app's lifespan so its internal
    # anyio task group (StreamableHTTPSessionManager) gets initialised
    # before any requests arrive at /mcp.
    async with _mcp_asgi.router.lifespan_context(_mcp_asgi):
        _populate_demo_data()
        yield


app = FastAPI(title="RoutePlanner Backend", version="1.0.0", lifespan=lifespan)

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
app.include_router(agent_router)
app.include_router(location_router)
app.include_router(demo_router)
app.include_router(ask_router)

# MCP endpoint: http://localhost:8000/mcp/mcp
app.mount("/mcp", _mcp_asgi)


@app.websocket("/workflows/ws")
async def ws_proxy(client_ws: WebSocket):
    """Proxy /workflows/ws → agent:8001/workflows/ws so the AgentOS playground
    works through the backend URL without port-switching."""
    await client_ws.accept()
    qs = client_ws.scope.get("query_string", b"").decode()
    upstream_url = f"{AGENT_WS_URL}/workflows/ws"
    if qs:
        upstream_url += f"?{qs}"
    try:
        async with websockets.connect(upstream_url) as upstream:

            async def _to_upstream():
                try:
                    while True:
                        msg = await client_ws.receive()
                        if msg["type"] == "websocket.disconnect":
                            break
                        if "text" in msg:
                            await upstream.send(msg["text"])
                        elif "bytes" in msg:
                            await upstream.send(msg["bytes"])
                except Exception:
                    pass

            async def _to_client():
                try:
                    async for msg in upstream:
                        if isinstance(msg, str):
                            await client_ws.send_text(msg)
                        else:
                            await client_ws.send_bytes(msg)
                except Exception:
                    pass

            done, pending = await asyncio.wait(
                [
                    asyncio.create_task(_to_upstream()),
                    asyncio.create_task(_to_client()),
                ],
                return_when=asyncio.FIRST_COMPLETED,
            )
            for task in pending:
                task.cancel()
    except Exception:
        pass
    finally:
        try:
            await client_ws.close()
        except Exception:
            pass


@app.get("/")
def read_root():
    return {"Hello": "World"}
