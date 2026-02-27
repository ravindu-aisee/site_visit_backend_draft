import React, { useState, useEffect } from 'react';

interface RoutePoint {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  order: number;
  estimatedDuration?: number; // minutes to reach this point
  notes?: string;
}

interface Route {
  id?: string;
  name: string;
  description: string;
  points: RoutePoint[];
  totalDistance?: number; // in kilometers
  estimatedTime?: number; // in minutes
  difficulty?: 'easy' | 'moderate' | 'hard';
  tags: string[];
  isPublic: boolean;
  createdAt?: Date;
  updatedAt?: Date;
}

interface RoutesPageProps {
  routeId?: string;
  onSave?: (route: Route) => void;
  onCancel?: () => void;
}

export const RoutesPage: React.FC<RoutesPageProps> = ({
  routeId,
  onSave,
  onCancel
}) => {
  const [route, setRoute] = useState<Route>({
    name: '',
    description: '',
    points: [],
    difficulty: 'moderate',
    tags: [],
    isPublic: false
  });
  
  const [tagInput, setTagInput] = useState('');
  const [isEditing] = useState(!!routeId);
  const [newPoint, setNewPoint] = useState<Omit<RoutePoint, 'id' | 'order'>>({
    name: '',
    latitude: 0,
    longitude: 0,
    estimatedDuration: 0,
    notes: ''
  });

  useEffect(() => {
    if (routeId) {
      // In a real app, you'd fetch the route data from an API
      console.log('Loading route with ID:', routeId);
    }
  }, [routeId]);

  const handleInputChange = (field: keyof Route, value: string | number | boolean) => {
    setRoute(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handlePointInputChange = (field: keyof typeof newPoint, value: string | number) => {
    setNewPoint(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddPoint = () => {
    if (newPoint.name.trim() && newPoint.latitude !== 0 && newPoint.longitude !== 0) {
      const point: RoutePoint = {
        ...newPoint,
        id: Date.now().toString(),
        order: route.points.length + 1
      };
      
      setRoute(prev => ({
        ...prev,
        points: [...prev.points, point]
      }));
      
      setNewPoint({
        name: '',
        latitude: 0,
        longitude: 0,
        estimatedDuration: 0,
        notes: ''
      });
    }
  };

  const handleRemovePoint = (pointId: string) => {
    setRoute(prev => ({
      ...prev,
      points: prev.points
        .filter(point => point.id !== pointId)
        .map((point, index) => ({ ...point, order: index + 1 }))
    }));
  };

  const handleMovePoint = (pointId: string, direction: 'up' | 'down') => {
    setRoute(prev => {
      const points = [...prev.points];
      const currentIndex = points.findIndex(p => p.id === pointId);
      
      if (currentIndex === -1) return prev;
      
      const newIndex = direction === 'up' ? currentIndex - 1 : currentIndex + 1;
      
      if (newIndex < 0 || newIndex >= points.length) return prev;
      
      // Swap points
      [points[currentIndex], points[newIndex]] = [points[newIndex], points[currentIndex]];
      
      // Update order numbers
      return {
        ...prev,
        points: points.map((point, index) => ({ ...point, order: index + 1 }))
      };
    });
  };

  const handleAddTag = () => {
    if (tagInput.trim() && !route.tags.includes(tagInput.trim())) {
      setRoute(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const handleRemoveTag = (tagToRemove: string) => {
    setRoute(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (onSave) {
      onSave(route);
    }
  };

  const calculateTotalDistance = () => {
    // This would typically use a mapping service to calculate actual distances
    // For now, we'll use a simple approximation
    if (route.points.length < 2) return 0;
    
    let totalDistance = 0;
    for (let i = 0; i < route.points.length - 1; i++) {
      const point1 = route.points[i];
      const point2 = route.points[i + 1];
      
      // Simple distance calculation (not accurate for real-world use)
      const latDiff = point2.latitude - point1.latitude;
      const lonDiff = point2.longitude - point1.longitude;
      const distance = Math.sqrt(latDiff * latDiff + lonDiff * lonDiff) * 111; // Rough km conversion
      
      totalDistance += distance;
    }
    
    return Math.round(totalDistance * 10) / 10; // Round to 1 decimal place
  };

  const calculateTotalTime = () => {
    return route.points.reduce((total, point) => total + (point.estimatedDuration || 0), 0);
  };

  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <h1 className="aisee-heading-1">
          {isEditing ? 'Edit Route' : 'Create New Route'}
        </h1>
        
        <div className="aisee-card">
          <form onSubmit={handleSubmit}>
            <div className="aisee-grid aisee-grid--two">
              <div>
                <div className="aisee-form-group">
                  <label htmlFor="route-name" className="aisee-label">
                    Route Name *
                  </label>
                  <input
                    type="text"
                    id="route-name"
                    className="aisee-input"
                    value={route.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="Enter route name"
                    required
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="route-description" className="aisee-label">
                    Description
                  </label>
                  <textarea
                    id="route-description"
                    className="aisee-input aisee-textarea"
                    value={route.description}
                    onChange={(e) => handleInputChange('description', e.target.value)}
                    placeholder="Describe this route..."
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="difficulty" className="aisee-label">
                    Difficulty
                  </label>
                  <select
                    id="difficulty"
                    className="aisee-input"
                    value={route.difficulty}
                    onChange={(e) => handleInputChange('difficulty', e.target.value)}
                  >
                    <option value="easy">Easy</option>
                    <option value="moderate">Moderate</option>
                    <option value="hard">Hard</option>
                  </select>
                </div>

                <div className="aisee-form-group">
                  <label className="aisee-label">
                    <input
                      type="checkbox"
                      checked={route.isPublic}
                      onChange={(e) => handleInputChange('isPublic', e.target.checked)}
                      style={{ marginRight: '0.5rem' }}
                    />
                    Make this route public
                  </label>
                </div>
              </div>

              <div>
                <div className="aisee-form-group">
                  <label className="aisee-label">Route Statistics</label>
                  <div className="stats-box">
                    <p className="stats-item">
                      <strong>Points:</strong> {route.points.length}
                    </p>
                    <p className="stats-item">
                      <strong>Estimated Distance:</strong> {calculateTotalDistance()} km
                    </p>
                    <p className="stats-item">
                      <strong>Total Time:</strong> {Math.floor(calculateTotalTime() / 60)}h {calculateTotalTime() % 60}m
                    </p>
                  </div>
                </div>

                <div className="aisee-form-group">
                  <label className="aisee-label">
                    Tags
                  </label>
                  <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
                    <input
                      type="text"
                      className="aisee-input"
                      value={tagInput}
                      onChange={(e) => setTagInput(e.target.value)}
                      placeholder="Add a tag..."
                      onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), handleAddTag())}
                    />
                    <button
                      type="button"
                      className="aisee-button aisee-button--secondary"
                      onClick={handleAddTag}
                    >
                      Add Tag
                    </button>
                  </div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                    {route.tags.map(tag => (
                      <span key={tag} className="tag">
                        {tag}
                        <button
                          type="button"
                          onClick={() => handleRemoveTag(tag)}
                        >
                          ×
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            <div style={{ marginTop: 'var(--aisee-spacing-xl)' }}>
              <h2 className="aisee-heading-2">Route Points</h2>
              
              {/* Add new point form */}
              <div className="aisee-card" style={{ marginBottom: 'var(--aisee-spacing-lg)' }}>
                <h3 style={{ margin: '0 0 var(--aisee-spacing-lg)', fontSize: '1.125rem', fontWeight: '600' }}>
                  Add New Point
                </h3>
                <div className="aisee-grid aisee-grid--two">
                  <div>
                    <div className="aisee-form-group">
                      <label className="aisee-label">Point Name *</label>
                      <input
                        type="text"
                        className="aisee-input"
                        value={newPoint.name}
                        onChange={(e) => handlePointInputChange('name', e.target.value)}
                        placeholder="Enter point name"
                      />
                    </div>
                    <div className="aisee-grid">
                      <div className="aisee-form-group">
                        <label className="aisee-label">Latitude *</label>
                        <input
                          type="number"
                          className="aisee-input"
                          value={newPoint.latitude}
                          onChange={(e) => handlePointInputChange('latitude', parseFloat(e.target.value))}
                          step="any"
                          placeholder="0.000000"
                        />
                      </div>
                      <div className="aisee-form-group">
                        <label className="aisee-label">Longitude *</label>
                        <input
                          type="number"
                          className="aisee-input"
                          value={newPoint.longitude}
                          onChange={(e) => handlePointInputChange('longitude', parseFloat(e.target.value))}
                          step="any"
                          placeholder="0.000000"
                        />
                      </div>
                    </div>
                  </div>
                  <div>
                    <div className="aisee-form-group">
                      <label className="aisee-label">Estimated Duration (minutes)</label>
                      <input
                        type="number"
                        className="aisee-input"
                        value={newPoint.estimatedDuration}
                        onChange={(e) => handlePointInputChange('estimatedDuration', parseInt(e.target.value))}
                        placeholder="30"
                      />
                    </div>
                    <div className="aisee-form-group">
                      <label className="aisee-label">Notes</label>
                      <input
                        type="text"
                        className="aisee-input"
                        value={newPoint.notes}
                        onChange={(e) => handlePointInputChange('notes', e.target.value)}
                        placeholder="Additional notes..."
                      />
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  className="aisee-button aisee-button--accent"
                  onClick={handleAddPoint}
                >
                  Add Point to Route
                </button>
              </div>

              {/* Route points list */}
              {route.points.length > 0 && (
                <div>
                  <h3 style={{ margin: '0 0 var(--aisee-spacing-lg)', fontSize: '1.125rem', fontWeight: '600' }}>
                    Route Points ({route.points.length})
                  </h3>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--aisee-spacing-md)' }}>
                    {route.points.map((point, index) => (
                      <div key={point.id} className="route-point">
                        <div className="route-point-number">
                          {point.order}
                        </div>
                        <div className="route-point-content">
                          <h4 className="route-point-title">
                            {point.name}
                          </h4>
                          <p className="route-point-details">
                            {point.latitude}, {point.longitude}
                            {point.estimatedDuration && ` • ${point.estimatedDuration}min`}
                            {point.notes && ` • ${point.notes}`}
                          </p>
                        </div>
                        <div className="route-point-actions">
                          <button
                            type="button"
                            className="aisee-button aisee-button--secondary button-small"
                            onClick={() => handleMovePoint(point.id, 'up')}
                            disabled={index === 0}
                          >
                            ↑
                          </button>
                          <button
                            type="button"
                            className="aisee-button aisee-button--secondary button-small"
                            onClick={() => handleMovePoint(point.id, 'down')}
                            disabled={index === route.points.length - 1}
                          >
                            ↓
                          </button>
                          <button
                            type="button"
                            className="aisee-button aisee-button--secondary button-small text-error"
                            onClick={() => handleRemovePoint(point.id)}
                          >
                            ×
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="aisee-form-actions">
              <button type="submit" className="aisee-button">
                {isEditing ? 'Update Route' : 'Create Route'}
              </button>
              <button
                type="button"
                className="aisee-button aisee-button--secondary"
                onClick={onCancel}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};