import os
from dotenv import load_dotenv
from database import InMemoryDatabase
from typing import Dict, Any, List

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

    def get_points(self) -> List[Dict[str, Any]]:
        if not self.connected:
            return []
        
        try:
            response = self.client.table('points').select('*').execute()
            return [
                {
                    "name": point["name"],
                    "description": point["description"],
                    "tags": point["tags"] or [],
                    "summary": point["summary"],
                    "image_url": point["image_url"]
                }
                for point in response.data
            ]
        except Exception as e:
            print(f"Error getting points: {e}")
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

    def get_routes(self) -> List[Dict[str, Any]]:
        if not self.connected:
            return []
        
        try:
            # Get routes with their stops
            routes_response = self.client.table('routes').select('*').execute()
            
            # Get all points for expanding point IDs
            points_response = self.client.table('points').select('*').execute()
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
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error adding route: {e}")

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
                return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating route: {e}")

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
                "route_name": route["route_name"],
                "stops": expanded_stops,
                "description": route.get("description", "")
            }
            
        except Exception as e:
            print(f"Error getting route by ID: {e}")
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

    def get_points(self) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_points()
        else:
            return self.fallback_db.get_points()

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

    def get_routes(self) -> List[Dict[str, Any]]:
        if self.use_supabase:
            return self.supabase_client.get_routes()
        else:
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

# Create alias for backward compatibility
SupabaseDatabase = DatabaseManager