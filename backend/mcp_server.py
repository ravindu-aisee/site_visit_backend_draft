"""
MCP (Model Context Protocol) server for the RoutePlanner backend.

Exposes read-only data tools for the AI agent layer.
The agent uses these tools to retrieve real routes, points, and sites
instead of hallucinating data.

Mounted into the main FastAPI app at /mcp via streamable HTTP transport.
"""

from mcp.server.fastmcp import FastMCP
from database_manager import DatabaseManager
from logger import get_logger

logger = get_logger(__name__)

mcp = FastMCP("RoutePlanner")


@mcp.tool()
def get_routes(site_id: int) -> str:
    """Retrieve all routes and their stops for a given site_id.

    Returns route IDs (use EXACT values), names, descriptions, and stop names.
    Always call this before recommending a route — never invent IDs or names.
    """
    logger.info(f"[MCP] get_routes called | site_id={site_id}")
    db = DatabaseManager()
    routes = db.get_routes(site_id=site_id)

    if not routes:
        logger.warning(f"[MCP] get_routes | No routes found for site_id={site_id}")
        return f"No routes found for site_id={site_id}"

    logger.info(
        f"[MCP] get_routes | Returning {len(routes)} route(s) for site_id={site_id}"
    )
    lines: list[str] = []
    for route in routes:
        lines.append(f"EXACT Route ID: {route['id']}")
        lines.append(f"EXACT Route Name: {route['route_name']}")
        lines.append(
            f"Description: {route.get('description') or 'No description available'}"
        )
        stops = route.get("stops", [])
        if stops:
            stop_names = [s["point"]["name"] for s in stops if "point" in s]
            lines.append(f"Stops ({len(stops)}): {', '.join(stop_names)}")
        lines.append("---")

    result = "\n".join(lines)
    logger.debug(f"[MCP] get_routes output:\n{result}")
    return result


@mcp.tool()
def get_points(site_id: int) -> str:
    """Retrieve all points of interest (POIs) for a given site_id.

    Returns POI IDs, names, descriptions, tags, and summaries.
    """
    logger.info(f"[MCP] get_points called | site_id={site_id}")
    db = DatabaseManager()
    points = db.get_points(site_id=site_id)

    if not points:
        logger.warning(f"[MCP] get_points | No POIs found for site_id={site_id}")
        return f"No points of interest found for site_id={site_id}"

    logger.info(
        f"[MCP] get_points | Returning {len(points)} POI(s) for site_id={site_id}"
    )
    lines: list[str] = []
    for p in points:
        lines.append(f"ID: {p['id']} | Name: {p['name']}")
        lines.append(f"Description: {p.get('description', '')}")
        lines.append(f"Tags: {', '.join(p.get('tags', []))}")
        lines.append(f"Summary: {p.get('summary', '')}")
        lines.append("---")

    return "\n".join(lines)


@mcp.tool()
def get_sites() -> str:
    """Retrieve all available sites."""
    logger.info("[MCP] get_sites called")
    db = DatabaseManager()
    sites = db.get_sites()

    if not sites:
        logger.warning("[MCP] get_sites | No sites found")
        return "No sites found"

    logger.info(f"[MCP] get_sites | Returning {len(sites)} site(s)")
    lines = [
        f"ID: {s['id']} | Name: {s['name']} | Location: {s.get('location', 'N/A')}"
        for s in sites
    ]
    return "\n".join(lines)
