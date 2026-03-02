const API_BASE_URL = 'http://localhost:8000';

export interface Site {
  id: number;
  name: string;
  description: string;
  location: string;
}

export interface Point {
  site_id?: number;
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
  site_id: number;
  route_name: string;
  stops: Stop[];
  description?: string;
}

export interface RouteOutput {
  id: number;
  site_id?: number;
  route_name: string;
  stops: Stop[];
  description?: string;
}

export interface SiteQuestion {
  id: number;
  site_id: number;
  question: string;
}

export interface SiteQuestionsResponse {
  site_id: number;
  questions: SiteQuestion[];
}

export interface GenerateQuestionsResponse extends SiteQuestionsResponse {
  total_routes: number;
  routes_with_descriptions: number;
  questions_saved: number;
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
  async getSites(): Promise<Site[]> {
    return this.request<Site[]>('/sites');
  }

  async getPoints(siteId?: number): Promise<Point[]> {
    const query = siteId !== undefined ? `?site_id=${siteId}` : '';
    return this.request<Point[]>(`/points${query}`);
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
  async getRoutes(siteId?: number): Promise<RouteOutput[]> {
    const query = siteId !== undefined ? `?site_id=${siteId}` : '';
    return this.request<RouteOutput[]>(`/routes${query}`);
  }

  async getSiteQuestions(siteId: number): Promise<SiteQuestionsResponse> {
    return this.request<SiteQuestionsResponse>(`/sites/${siteId}/questions`);
  }

  async generateSiteQuestions(siteId: number): Promise<GenerateQuestionsResponse> {
    return this.request<GenerateQuestionsResponse>(`/sites/${siteId}/route-questions`);
  }

  async updateQuestion(questionId: number, question: string): Promise<SiteQuestion> {
    return this.request<SiteQuestion>(`/questions/${questionId}`, {
      method: 'PUT',
      body: JSON.stringify({ question }),
    });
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
