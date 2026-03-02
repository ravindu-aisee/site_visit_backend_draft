import json
from typing import Dict, Any

DATABASE_FILE = "database.json"

class InMemoryDatabase:
    def __init__(self):
        self.data = self.load()

    def load(self) -> Dict[str, Any]:
        try:
            with open(DATABASE_FILE, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"points": [], "routes": []}

    def save(self):
        with open(DATABASE_FILE, "w") as f:
            json.dump(self.data, f, indent=4)

    # Point CRUD
    def get_points(self):
        return self.data["points"]

    def add_point(self, point):
        self.data["points"].append(point)
        self.save()

    def update_point(self, idx, point):
        self.data["points"][idx] = point
        self.save()

    def delete_point(self, idx):
        del self.data["points"][idx]
        self.save()

    # Route CRUD
    def get_routes(self):
        routes = self.data["routes"]
        # Ensure all routes have a description field and an ID field
        for i, route in enumerate(routes):
            if "description" not in route:
                route["description"] = ""
            if "id" not in route:
                route["id"] = i  # Use index as ID for in-memory database
        return routes

    def add_route(self, route):
        # Add an ID based on current length
        route["id"] = len(self.data["routes"])
        self.data["routes"].append(route)
        self.save()

    def update_route(self, idx, route):
        # Preserve the ID when updating
        if "id" not in route:
            route["id"] = idx
        self.data["routes"][idx] = route
        self.save()

    def delete_route(self, idx):
        del self.data["routes"][idx]
        # Re-assign IDs after deletion to maintain consistency
        for i, route in enumerate(self.data["routes"]):
            route["id"] = i
        self.save()

    def update_route_description_by_id(self, route_id: int, description: str):
        """Update route description by ID"""
        try:
            # Find route by ID
            for route in self.data["routes"]:
                if route.get("id") == route_id:
                    route["description"] = description
                    self.save()
                    return route
            return None
        except Exception as e:
            print(f"Error updating route description: {e}")
            return None

    def get_route_by_id(self, route_id: int):
        """Get a specific route by ID"""
        try:
            # Find route by ID
            for route in self.data["routes"]:
                if route.get("id") == route_id:
                    # Ensure it has a description field
                    if "description" not in route:
                        route["description"] = ""
                    return route
            return None
        except Exception as e:
            print(f"Error getting route by ID: {e}")
            return None
