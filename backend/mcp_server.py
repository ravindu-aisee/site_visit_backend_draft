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


@mcp.tool()
def get_site_details(site_id: int) -> str:
    """Retrieve detailed information about a specific site by its ID.

    Returns the site name, description, and location.
    Call this when you need context about the garden before generating
    onboarding questions or answering general garden questions.
    """
    logger.info(f"[MCP] get_site_details called | site_id={site_id}")
    db = DatabaseManager()
    sites = db.get_sites()

    site = next((s for s in sites if s.get("id") == site_id), None)
    if not site:
        logger.warning(f"[MCP] get_site_details | No site found for site_id={site_id}")
        return f"No site found with site_id={site_id}"

    logger.info(f"[MCP] get_site_details | Found site: {site['name']}")
    return (
        f"Site ID: {site['id']}\n"
        f"Name: {site['name']}\n"
        f"Location: {site.get('location', 'Unknown')}\n"
        f"Description: {site.get('description', 'No description available')}"
    )


@mcp.tool()
def get_facilities(site_id: int, facility_type: str = "") -> str:
    """Retrieve facilities (toilets, rest areas, etc.) available at a site.

    Returns facility IDs, labels, types, coordinates, and descriptions.
    Optionally filter by type: 'toilet' or 'rest'.
    Note: for computing the NEAREST facility from a GPS position, the
    guide agent should use the local find_nearest_facility tool instead.
    """
    logger.info(f"[MCP] get_facilities called | site_id={site_id} type={facility_type!r}")
    db = DatabaseManager()
    facilities = db.get_facilities(site_id=site_id)

    if not facilities:
        logger.warning(f"[MCP] get_facilities | No facilities for site_id={site_id}")
        return f"No facilities found for site_id={site_id}"

    if facility_type:
        facilities = [f for f in facilities if f.get("type", "").lower() == facility_type.lower()]

    if not facilities:
        return f"No facilities of type '{facility_type}' found for site_id={site_id}"

    logger.info(f"[MCP] get_facilities | Returning {len(facilities)} facilit(y/ies)")
    lines: list[str] = []
    for f in facilities:
        lines.append(
            f"ID: {f['id']} | Type: {f['type']} | Label: {f['label']} "
            f"| lat: {f['lat']} lng: {f['lng']}"
        )
        if f.get("description"):
            lines.append(f"  Description: {f['description']}")
        lines.append("---")
    return "\n".join(lines)
