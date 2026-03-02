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
        # Ensure all routes have a description field
        for route in routes:
            if "description" not in route:
                route["description"] = ""
        return routes

    def add_route(self, route):
        self.data["routes"].append(route)
        self.save()

    def update_route(self, idx, route):
        self.data["routes"][idx] = route
        self.save()

    def delete_route(self, idx):
        del self.data["routes"][idx]
        self.save()
