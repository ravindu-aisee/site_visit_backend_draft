const API_BASE_URL = 'http://localhost:8000';

export interface Point {
  name: string;
  description: string;
  tags: string[];
  summary: string;
  image_url?: string;
}

export interface PointWithIndex extends Point {
  index: number;
}

export interface Stop {
  point: Point;
  priority: string;
}

export interface RouteInput {
  route_name: string;
  stops: Stop[];
}

export interface RouteOutput {
  route_name: string;
  stops: Stop[];
}

class ApiService {
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  // Points API methods
  async getPoints(): Promise<Point[]> {
    return this.request<Point[]>('/points');
  }

  async createPoint(point: Point): Promise<Point> {
    return this.request<Point>('/points', {
      method: 'POST',
      body: JSON.stringify(point),
    });
  }

  async updatePoint(index: number, point: Point): Promise<Point> {
    return this.request<Point>(`/points/${index}`, {
      method: 'PUT',
      body: JSON.stringify(point),
    });
  }

  async deletePoint(index: number): Promise<void> {
    return this.request<void>(`/points/${index}`, {
      method: 'DELETE',
    });
  }

  // Routes API methods
  async getRoutes(): Promise<RouteOutput[]> {
    return this.request<RouteOutput[]>('/routes');
  }

  async createRoute(route: RouteInput): Promise<RouteOutput> {
    return this.request<RouteOutput>('/routes', {
      method: 'POST',
      body: JSON.stringify(route),
    });
  }

  async updateRoute(index: number, route: RouteInput): Promise<RouteOutput> {
    return this.request<RouteOutput>(`/routes/${index}`, {
      method: 'PUT',
      body: JSON.stringify(route),
    });
  }

  async deleteRoute(index: number): Promise<void> {
    return this.request<void>(`/routes/${index}`, {
      method: 'DELETE',
    });
  }
}

export const apiService = new ApiService();