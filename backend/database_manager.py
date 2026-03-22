import os
import time as _time
from dotenv import load_dotenv
from database import InMemoryDatabase
from typing import Dict, Any, List, Optional

# Load environment variables
load_dotenv()

try:
    from supabase import create_client, Client
    SUPABASE_SDK_AVAILABLE = True
except ImportError:
    print("⚠️ Supabase SDK not available")
    SUPABASE_SDK_AVAILABLE = False

# Supabase configuration from environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")

# ── Module-level timed cache (60 s TTL) ──────────────────────────────────────
_CACHE_TTL = 60.0
_cache: Dict[str, Dict[str, Any]] = {}


def _cache_get(key: str):
    entry = _cache.get(key)
    if entry and (_time.monotonic() - entry["ts"]) < _CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(key: str, data) -> None:
    _cache[key] = {"data": data, "ts": _time.monotonic()}

class SupabaseClient:
    def __init__(self):
        if not SUPABASE_SDK_AVAILABLE:
            self.connected = False
            return
            
        # Check if we have the required environment variables
        if not SUPABASE_URL or not (SUPABASE_ANON_KEY or SUPABASE_SERVICE_KEY):
            print("⚠️ Missing Supabase credentials. Please check your .env file.")
            self.connected = False
            return
            
        try:
            # Use service role key for backend operations (has more permissions)
            # If you don't have service role key, use the anon key
            self.client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY or SUPABASE_ANON_KEY)
            
            # Test connection by trying to access tables
            response = self.client.table('points').select('count', count='exact').execute()
            self.connected = True
            print("✅ Connected to Supabase via client SDK")
            
        except Exception as e:
            print(f"⚠️ Failed to connect to Supabase: {e}")
            self.connected = False

    def get_sites(self) -> List[Dict[str, Any]]:
        if not self.connected:
            return []
        
        try:
            response = self.client.table('sites').select('*').execute()
            return response.data
        except Exception as e:
            print(f"Error getting sites: {e}")
            return []

    def add_site(self, site_data: Dict[str, Any]):
        if not self.connected:
            return
        
        try:
            response = self.client.table('sites').insert(site_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error adding site: {e}")

    def update_site(self, site_id: int, site_data: Dict[str, Any]):
        if not self.connected:
            return
        
        try:
            response = self.client.table('sites').update(site_data).eq('id', site_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating site: {e}")

    def delete_site(self, site_id: int):
        if not self.connected:
            return
        
        try:
            response = self.client.table('sites').delete().eq('id', site_id).execute()
            return response.data
        except Exception as e:
            print(f"Error deleting site: {e}")

    def get_points(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.connected:
            return []

        cache_key = f"points_{site_id}"
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

        try:
            query = self.client.table('points').select(
                'id, site_id, name, description, tags, summary, image_url, '
                'lat, lng, beacon_radius_m, beacon_announcement'
            )
            if site_id is not None:
                query = query.eq('site_id', site_id)
            response = query.execute()
            result = [
                {
                    "id": point["id"],
                    "site_id": point.get("site_id", 1),
                    "name": point["name"],
                    "description": point.get("description") or "",
                    "tags": point.get("tags") or [],
                    "summary": point.get("summary") or "",
                    "image_url": point.get("image_url") or "",
                    "lat": point.get("lat"),
                    "lng": point.get("lng"),
                    "beacon_radius_m": point.get("beacon_radius_m") or 20.0,
                    "beacon_announcement": point.get("beacon_announcement") or "",
                }
                for point in response.data
            ]
            _cache_set(cache_key, result)
            return result
        except Exception as e:
            print(f"Error getting points: {e}")
            return []

    def get_facilities(self, site_id: int) -> List[Dict[str, Any]]:
        if not self.connected:
            return []

        cache_key = f"facilities_{site_id}"
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

        try:
            response = (
                self.client.table('facilities')
                .select('id, site_id, type, label, lat, lng, description')
                .eq('site_id', site_id)
                .execute()
            )
            result = [
                {
                    "id": f["id"],
                    "site_id": f.get("site_id", site_id),
                    "type": f["type"],
                    "label": f["label"],
                    "lat": float(f["lat"]),
                    "lng": float(f["lng"]),
                    "description": f.get("description") or "",
                }
                for f in response.data
            ]
            _cache_set(cache_key, result)
            return result
        except Exception as e:
            print(f"Error getting facilities: {e}")
            return []

    def get_demo_routes(self, site_id: int) -> List[Dict[str, Any]]:
        """Return routes with ordered waypoints (lat/lng/beacon data) for the demo app."""
        if not self.connected:
            return []

        cache_key = f"demo_routes_{site_id}"
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

        try:
            routes_resp = (
                self.client.table('routes')
                .select('id, route_name, description, route_order')
                .eq('site_id', site_id)
                .execute()
            )
            if not routes_resp.data:
                return []

            points = self.get_points(site_id)
            points_by_id = {p["id"]: p for p in points}

            result = []
            for route in routes_resp.data:
                route_order = route.get("route_order") or []
                waypoints = []
                for pid in route_order:
                    pt = points_by_id.get(int(pid))
                    if pt and pt.get("lat") is not None and pt.get("lng") is not None:
                        waypoints.append({
                            "id": str(pt["id"]),
                            "label": pt["name"],
                            "lat": float(pt["lat"]),
                            "lng": float(pt["lng"]),
                            "beacon_radius_m": float(pt.get("beacon_radius_m") or 20.0),
                            "beacon_announcement": pt.get("beacon_announcement") or "",
                            "description": pt.get("description") or "",
                        })
                result.append({
                    "id": route["id"],
                    "route_name": route["route_name"],
                    "description": route.get("description") or "",
                    "waypoints": waypoints,
                })

            _cache_set(cache_key, result)
            return result
        except Exception as e:
            print(f"Error getting demo routes: {e}")
            return []

    def add_point(self, point_data: Dict[str, Any]):
        if not self.connected:
            return

        try:
            response = self.client.table('points').insert(point_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error adding point: {e}")

    def update_point(self, idx: int, point_data: Dict[str, Any]):
        if not self.connected:
            return
        
        try:
            # Get all points to find the one at index idx
            all_points_response = self.client.table('points').select('*').execute()
            if 0 <= idx < len(all_points_response.data):
                point_id = all_points_response.data[idx]['id']
                response = self.client.table('points').update(point_data).eq('id', point_id).execute()
                return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating point: {e}")

    def delete_point(self, idx: int):
        if not self.connected:
            return
        
        try:
            all_points_response = self.client.table('points').select('*').execute()
            if 0 <= idx < len(all_points_response.data):
                point_id = all_points_response.data[idx]['id']
                response = self.client.table('points').delete().eq('id', point_id).execute()
                return response.data
        except Exception as e:
            print(f"Error deleting point: {e}")

    def get_routes(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.connected:
            return []
        
        try:
            # Get routes with their stops
            query = self.client.table('routes').select('*')
            # Only filter by site_id if the column exists in the database
            if site_id is not None:
                try:
                    query = query.eq('site_id', site_id)
                except Exception as e:
                    # If site_id column doesn't exist, ignore filtering
                    if 'does not exist' in str(e):
                        pass
                    else:
                        raise
            routes_response = query.execute()
            
            # Get all points for expanding point IDs
            points_query = self.client.table('points').select('*')
            # Don't filter points by site_id for route expansion since we might need points from any site
            points_response = points_query.execute()
            points_by_id = {point['id']: point for point in points_response.data}
            
            expanded_routes = []
            for route in routes_response.data:
                stops = route["stops"] or []
                expanded_stops = []
                
                for stop in stops:
                    if 'point_id' in stop:
                        # New format with point_id
                        point_id = stop['point_id']
                        if point_id in points_by_id:
                            point_data = points_by_id[point_id]
                            expanded_stop = {
                                "point": {
                                    "site_id": point_data.get("site_id", 1),  # Default to site 1 for backward compatibility
                                    "name": point_data["name"],
                                    "description": point_data["description"],
                                    "tags": point_data["tags"] or [],
                                    "summary": point_data["summary"],
                                    "image_url": point_data["image_url"]
                                },
                                "priority": stop.get("priority", "medium")
                            }
                            expanded_stops.append(expanded_stop)
                    else:
                        # Old format (for backward compatibility)
                        expanded_stops.append(stop)
                
                expanded_routes.append({
                    "id": route["id"],
                    "site_id": route.get("site_id", 1),  # Default to site 1 for backward compatibility
                    "route_name": route["route_name"],
                    "stops": expanded_stops,
                    "description": route.get("description", "")
                })
            
            return expanded_routes
            
        except Exception as e:
            print(f"Error getting routes: {e}")
            return []

    def add_route(self, route_data: Dict[str, Any]):
        if not self.connected:
            return
        
        try:
            # Convert route data to use point IDs if it contains full point objects
            converted_route = self._convert_route_to_ids(route_data)
            response = self.client.table('routes').insert(converted_route).execute()
            
            # Return the expanded route data (like get_route_by_id does)
            if response.data:
                route_id = response.data[0]['id']
                return self.get_route_by_id(route_id)
            return None
        except Exception as e:
            print(f"Error adding route: {e}")
            return None

    def _convert_route_to_ids(self, route_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert route data from full point objects to point IDs"""
        if 'stops' not in route_data:
            return route_data
        
        # Get all points to create name -> ID mapping
        points_response = self.client.table('points').select('id, name').execute()
        point_name_to_id = {point['name']: point['id'] for point in points_response.data}
        
        converted_stops = []
        for stop in route_data['stops']:
            if 'point' in stop and isinstance(stop['point'], dict):
                # Convert from full point object to point ID
                point_name = stop['point']['name']
                point_id = point_name_to_id.get(point_name)
                if point_id:
                    converted_stops.append({
                        'point_id': point_id,
                        'priority': stop.get('priority', 'medium')
                    })
            elif 'point_id' in stop:
                # Already in correct format
                converted_stops.append(stop)
        
        return {
            **route_data,
            'stops': converted_stops
        }

    def update_route(self, idx: int, route_data: Dict[str, Any]):
        if not self.connected:
            return
        
        try:
            all_routes_response = self.client.table('routes').select('*').execute()
            if 0 <= idx < len(all_routes_response.data):
                route_id = all_routes_response.data[idx]['id']
                # Convert route data to use point IDs if it contains full point objects
                converted_route = self._convert_route_to_ids(route_data)
                response = self.client.table('routes').update(converted_route).eq('id', route_id).execute()
                
                # Return the expanded route data (like get_route_by_id does)
                if response.data:
                    return self.get_route_by_id(route_id)
                return None
        except Exception as e:
            print(f"Error updating route: {e}")
            return None

    def delete_route(self, idx: int):
        if not self.connected:
            return
        
        try:
            all_routes_response = self.client.table('routes').select('*').execute()
            if 0 <= idx < len(all_routes_response.data):
                route_id = all_routes_response.data[idx]['id']
                response = self.client.table('routes').delete().eq('id', route_id).execute()
                return response.data
        except Exception as e:
            print(f"Error deleting route: {e}")

    def update_route_description_by_id(self, route_id: int, description: str):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('routes').update({"description": description}).eq('id', route_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating route description: {e}")
            return None

    def get_route_by_id(self, route_id: int):
        if not self.connected:
            return None
        
        try:
            # Get the specific route
            route_response = self.client.table('routes').select('*').eq('id', route_id).execute()
            if not route_response.data:
                return None
            
            route = route_response.data[0]
            
            # Get all points for expanding point IDs
            points_response = self.client.table('points').select('*').execute()
            points_by_id = {point['id']: point for point in points_response.data}
            
            stops = route["stops"] or []
            expanded_stops = []
            
            for stop in stops:
                if 'point_id' in stop:
                    # New format with point_id
                    point_id = stop['point_id']
                    if point_id in points_by_id:
                        point_data = points_by_id[point_id]
                        expanded_stop = {
                            "point": {
                                "site_id": point_data.get("site_id", 1),  # Default to site 1 for backward compatibility
                                "name": point_data["name"],
                                "description": point_data["description"],
                                "tags": point_data["tags"] or [],
                                "summary": point_data["summary"],
                                "image_url": point_data["image_url"]
                            },
                            "priority": stop.get("priority", "medium")
                        }
                        expanded_stops.append(expanded_stop)
                else:
                    # Old format (for backward compatibility)
                    expanded_stops.append(stop)
            
            return {
                "id": route["id"],
                "site_id": route.get("site_id", 1),  # Default to site 1 for backward compatibility
                "route_name": route["route_name"],
                "stops": expanded_stops,
                "description": route.get("description", "")
            }
            
        except Exception as e:
            print(f"Error getting route by ID: {e}")
            return None

    def get_questions(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.connected:
            return []
        
        try:
            query = self.client.table('questions').select('*')
            if site_id is not None:
                query = query.eq('site_id', site_id)
            response = query.execute()
            return response.data
        except Exception as e:
            print(f"Error getting questions: {e}")
            return []

    def add_question(self, question_data: Dict[str, Any]):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('questions').insert(question_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error adding question: {e}")
            return None

    def update_question(self, question_id: int, question_data: Dict[str, Any]):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('questions').update(question_data).eq('id', question_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating question: {e}")
            return None

    def delete_question(self, question_id: int):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('questions').delete().eq('id', question_id).execute()
            return response.data
        except Exception as e:
            print(f"Error deleting question: {e}")
            return None

    def delete_questions_by_site(self, site_id: int):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('questions').delete().eq('site_id', site_id).execute()
            return response.data
        except Exception as e:
            print(f"Error deleting questions by site: {e}")
            return None

    def get_question_by_id(self, question_id: int):
        if not self.connected:
            return None
        
        try:
            response = self.client.table('questions').select('*').eq('id', question_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting question by ID: {e}")
            return None

class DatabaseManager:
    def __init__(self):
        # Try Supabase client first
        if SUPABASE_SDK_AVAILABLE:
            self.supabase_client = SupabaseClient()
            self.use_supabase = self.supabase_client.connected
        else:
            self.use_supabase = False
        
        if not self.use_supabase:
            print("⚠️ Falling back to local JSON database")
            self.fallback_db = InMemoryDatabase()

    def get_sites(self) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_sites()
        else:
            # Fallback - return default Innovation 4 site
            return [{"id": 1, "name": "Innovation 4", "description": "Default site", "location": ""}]

    def add_site(self, site_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.add_site(site_data)
        else:
            # Sites are not supported in fallback mode
            print("⚠️ Sites management is not supported in JSON mode")
            return None

    def update_site(self, site_id: int, site_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.update_site(site_id, site_data)
        else:
            print("⚠️ Sites management is not supported in JSON mode")
            return None

    def delete_site(self, site_id: int):
        if self.use_supabase:
            return self.supabase_client.delete_site(site_id)
        else:
            print("⚠️ Sites management is not supported in JSON mode")
            return None

    def get_points(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_points(site_id)
        else:
            # In fallback mode, ignore site filtering and return all points
            return self.fallback_db.get_points()

    def get_facilities(self, site_id: int) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_facilities(site_id)
        else:
            return []

    def get_demo_routes(self, site_id: int) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_demo_routes(site_id)
        else:
            return []

    def add_point(self, point_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.add_point(point_data)
        else:
            return self.fallback_db.add_point(point_data)

    def update_point(self, idx: int, point_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.update_point(idx, point_data)
        else:
            return self.fallback_db.update_point(idx, point_data)

    def delete_point(self, idx: int):
        if self.use_supabase:
            return self.supabase_client.delete_point(idx)
        else:
            return self.fallback_db.delete_point(idx)

    def get_routes(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_routes(site_id)
        else:
            # In fallback mode, ignore site filtering and return all routes
            return self.fallback_db.get_routes()

    def add_route(self, route_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.add_route(route_data)
        else:
            return self.fallback_db.add_route(route_data)

    def update_route(self, idx: int, route_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.update_route(idx, route_data)
        else:
            return self.fallback_db.update_route(idx, route_data)

    def delete_route(self, idx: int):
        if self.use_supabase:
            return self.supabase_client.delete_route(idx)
        else:
            return self.fallback_db.delete_route(idx)

    def update_route_description_by_id(self, route_id: int, description: str):
        if self.use_supabase:
            return self.supabase_client.update_route_description_by_id(route_id, description)
        else:
            return self.fallback_db.update_route_description_by_id(route_id, description)

    def get_route_by_id(self, route_id: int):
        if self.use_supabase:
            return self.supabase_client.get_route_by_id(route_id)
        else:
            return self.fallback_db.get_route_by_id(route_id)

    def get_questions(self, site_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_questions(site_id)
        else:
            # Fallback mode doesn't support questions
            print("⚠️ Questions are not supported in JSON mode")
            return []

    def add_question(self, question_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.add_question(question_data)
        else:
            print("⚠️ Questions are not supported in JSON mode")
            return None

    def update_question(self, question_id: int, question_data: Dict[str, Any]):
        if self.use_supabase:
            return self.supabase_client.update_question(question_id, question_data)
        else:
            print("⚠️ Questions are not supported in JSON mode")
            return None

    def delete_question(self, question_id: int):
        if self.use_supabase:
            return self.supabase_client.delete_question(question_id)
        else:
            print("⚠️ Questions are not supported in JSON mode")
            return None

    def delete_questions_by_site(self, site_id: int):
        if self.use_supabase:
            return self.supabase_client.delete_questions_by_site(site_id)
        else:
            print("⚠️ Questions are not supported in JSON mode")
            return None

    def get_question_by_id(self, question_id: int):
        if self.use_supabase:
            return self.supabase_client.get_question_by_id(question_id)
        else:
            print("⚠️ Questions are not supported in JSON mode")
            return None

# Create alias for backward compatibility
SupabaseDatabase = DatabaseManager