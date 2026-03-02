import React, { useState, useEffect } from 'react';
import { apiService, type Point } from '../services/api';

interface RoutePoint {
  point: Point;
  priority: string;
}

interface Route {
  site_id: number;
  route_name: string;
  stops: RoutePoint[];
}

interface RouteFormProps {
  selectedSiteId: number;
  initialRoute?: Route;
  onSave: (route: Route) => Promise<void> | void;
  onCancel: () => void;
}

export const RouteForm: React.FC<RouteFormProps> = ({
  selectedSiteId,
  initialRoute,
  onSave,
  onCancel
}) => {
  const [route, setRoute] = useState<Route>({
    site_id: selectedSiteId,
    route_name: '',
    stops: []
  });
  const [availablePoints, setAvailablePoints] = useState<Point[]>([]);
  const [selectedPoint, setSelectedPoint] = useState<string>('');
  const [selectedPriority, setSelectedPriority] = useState<string>('medium');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (initialRoute) {
      setRoute(initialRoute);
    }
  }, [initialRoute]);

  useEffect(() => {
    if (!initialRoute) {
      setRoute((prev) => ({
        ...prev,
        site_id: selectedSiteId
      }));
    }
  }, [initialRoute, selectedSiteId]);

  useEffect(() => {
    loadAvailablePoints();
  }, [selectedSiteId]);

  const loadAvailablePoints = async () => {
    try {
      const points = await apiService.getPoints();
      setAvailablePoints(
        points
          .filter((point) => (point.site_id ?? 1) === selectedSiteId)
          .map((point) => ({
            ...point,
            site_id: point.site_id ?? selectedSiteId
          }))
      );
    } catch (error) {
      console.error('Failed to load points:', error);
    }
  };

  const handleInputChange = (field: keyof Route, value: string) => {
    setRoute(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddStop = () => {
    if (!selectedPoint) return;
    
    const point = availablePoints.find(p => p.name === selectedPoint);
    if (!point) return;

    const isAlreadyAdded = route.stops.some(stop => stop.point.name === point.name);
    if (isAlreadyAdded) {
      alert('This point is already added to the route');
      return;
    }

    const newStop: RoutePoint = {
      point,
      priority: selectedPriority
    };

    setRoute(prev => ({
      ...prev,
      stops: [...prev.stops, newStop]
    }));

    setSelectedPoint('');
    setSelectedPriority('medium');
  };

  const handleRemoveStop = (pointName: string) => {
    setRoute(prev => ({
      ...prev,
      stops: prev.stops.filter(stop => stop.point.name !== pointName)
    }));
  };

  const handleMoveStop = (index: number, direction: 'up' | 'down') => {
    const newIndex = direction === 'up' ? index - 1 : index + 1;
    if (newIndex < 0 || newIndex >= route.stops.length) return;

    setRoute(prev => {
      const stops = [...prev.stops];
      [stops[index], stops[newIndex]] = [stops[newIndex], stops[index]];
      return { ...prev, stops };
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (route.route_name.trim() === '' || route.stops.length === 0) {
      alert('Please provide a route name and add at least one stop');
      return;
    }
    
    setIsLoading(true);
    try {
      await onSave({
        ...route,
        site_id: route.site_id ?? selectedSiteId
      });
    } catch (error) {
      console.error('Failed to save route:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="aisee-form-group">
        <label htmlFor="route-name" className="aisee-label">
          Route Name *
        </label>
        <input
          type="text"
          id="route-name"
          className="aisee-input"
          value={route.route_name}
          onChange={(e) => handleInputChange('route_name', e.target.value)}
          placeholder="Enter route name"
          required
        />
      </div>

      <div className="aisee-form-group">
        <label className="aisee-label">Add Stop to Route</label>
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <select
            className="aisee-input"
            value={selectedPoint}
            onChange={(e) => setSelectedPoint(e.target.value)}
            style={{ flex: 2 }}
          >
            <option value="">Select a point...</option>
            {availablePoints.map(point => (
              <option key={point.name} value={point.name}>
                {point.name}
              </option>
            ))}
          </select>
          <select
            className="aisee-input"
            value={selectedPriority}
            onChange={(e) => setSelectedPriority(e.target.value)}
            style={{ flex: '0 0 120px' }}
          >
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <button
            type="button"
                    className="aisee-button"
            onClick={handleAddStop}
            disabled={!selectedPoint}
          >
            Add Stop
          </button>
        </div>
      </div>

      {route.stops.length > 0 && (
        <div className="aisee-form-group">
          <label className="aisee-label">
            Route Stops ({route.stops.length})
          </label>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--aisee-spacing-md)' }}>
            {route.stops.map((stop, index) => (
              <div key={stop.point.name} className="route-point">
                <div className="route-point-number">
                  {index + 1}
                </div>
                <div className="route-point-content">
                  <h4 className="route-point-title">
                    {stop.point.name}
                  </h4>
                  <p className="route-point-details">
                    {stop.point.description} • Priority: {stop.priority}
                  </p>
                  {stop.point.tags.length > 0 && (
                    <div style={{ display: 'flex', gap: '0.25rem', marginTop: '0.25rem' }}>
                      {stop.point.tags.map(tag => (
                        <span key={tag} className="tag">
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
                <div className="route-point-actions">
                  <button
                    type="button"
                    className="aisee-button aisee-button--secondary button-small"
                    onClick={() => handleMoveStop(index, 'up')}
                    disabled={index === 0}
                  >
                    ↑
                  </button>
                  <button
                    type="button"
                    className="aisee-button aisee-button--secondary button-small"
                    onClick={() => handleMoveStop(index, 'down')}
                    disabled={index === route.stops.length - 1}
                  >
                    ↓
                  </button>
                  <button
                    type="button"
                    className="aisee-button aisee-button--secondary button-small text-error"
                    onClick={() => handleRemoveStop(stop.point.name)}
                  >
                    ×
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="aisee-form-actions">
        <button 
          type="submit" 
          className="aisee-button"
          disabled={isLoading}
        >
          {isLoading ? 'Saving...' : (initialRoute ? 'Update Route' : 'Create Route')}
        </button>
        <button
          type="button"
          className="aisee-button aisee-button--secondary"
          onClick={onCancel}
          disabled={isLoading}
        >
          Cancel
        </button>
      </div>
    </form>
  );
};
