import React, { useState, useEffect } from 'react';
import { apiService, type RouteOutput } from '../services/api';
import { Modal } from '../components/Modal';
import { RouteForm } from '../components/RouteForm';

interface RouteForForm {
  site_id: number;
  route_name: string;
  stops: Array<{
    point: {
      site_id?: number;
      name: string;
      description: string;
      tags: string[];
      summary: string;
      image_url?: string;
    };
    priority: string;
  }>;
}

interface RoutesPageProps {
  selectedSiteId: number | null;
}

export const RoutesPage: React.FC<RoutesPageProps> = ({ selectedSiteId }) => {
  const [routes, setRoutes] = useState<RouteOutput[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingRoute, setEditingRoute] = useState<{ route: RouteForForm; index: number } | null>(null);
  const [expandedRoutes, setExpandedRoutes] = useState<Set<number>>(new Set());

  useEffect(() => {
    loadRoutes();
  }, []);

  const loadRoutes = async () => {
    try {
      setIsLoading(true);
      const routesData = await apiService.getRoutes();
      setRoutes(
        routesData.map((route) => ({
          ...route,
          site_id: route.site_id ?? 1
        }))
      );
    } catch (error) {
      console.error('Failed to load routes:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateRoute = async (route: RouteForForm) => {
    if (selectedSiteId === null) {
      alert('Please select a site first.');
      return;
    }

    try {
      await apiService.createRoute({
        site_id: selectedSiteId,
        route_name: route.route_name,
        stops: route.stops.map((stop) => ({
          point: {
            ...stop.point,
            site_id: stop.point.site_id ?? selectedSiteId
          },
          priority: stop.priority
        }))
      });
      setIsModalOpen(false);
      await loadRoutes();
    } catch (error) {
      console.error('Failed to create route:', error);
      alert('Failed to create route. Please try again.');
    }
  };

  const handleEditRoute = async (route: RouteForForm) => {
    if (!editingRoute) return;

    try {
      await apiService.updateRoute(editingRoute.index, {
        site_id: editingRoute.route.site_id,
        route_name: route.route_name,
        stops: route.stops.map((stop) => ({
          point: {
            ...stop.point,
            site_id: stop.point.site_id ?? editingRoute.route.site_id
          },
          priority: stop.priority
        }))
      });
      setEditingRoute(null);
      await loadRoutes();
    } catch (error) {
      console.error('Failed to update route:', error);
      alert('Failed to update route. Please try again.');
    }
  };

  const handleDeleteRoute = async (index: number, routeName: string) => {
    if (!confirm(`Are you sure you want to delete the route "${routeName}"?`)) {
      return;
    }

    try {
      await apiService.deleteRoute(index);
      await loadRoutes();
    } catch (error) {
      console.error('Failed to delete route:', error);
      alert('Failed to delete route. Please try again.');
    }
  };

  const openEditModal = (route: RouteOutput, index: number) => {
    setEditingRoute({
      route: {
        site_id: route.site_id ?? selectedSiteId ?? 1,
        route_name: route.route_name,
        stops: route.stops.map((stop) => ({
          ...stop,
          point: {
            ...stop.point,
            site_id: stop.point.site_id ?? route.site_id ?? selectedSiteId ?? 1
          }
        }))
      },
      index
    });
  };

  const closeModal = () => {
    setIsModalOpen(false);
    setEditingRoute(null);
  };

  const toggleRouteExpansion = (index: number) => {
    setExpandedRoutes((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(index)) {
        newSet.delete(index);
      } else {
        newSet.add(index);
      }
      return newSet;
    });
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const filteredRoutes = selectedSiteId === null
    ? []
    : routes
        .map((route, index) => ({ route, index }))
        .filter(({ route }) => (route.site_id ?? 1) === selectedSiteId);

  if (isLoading) {
    return (
      <div className="aisee-page">
        <div className="aisee-container">
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <p>Loading routes...</p>
          </div>
        </div>
      </div>
    );
  }

  if (selectedSiteId === null) {
    return (
      <div className="aisee-page">
        <div className="aisee-container">
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <h1 className="aisee-heading-1">Routes</h1>
            <p>Select a site from the navigation bar to view routes.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--aisee-spacing-xl)' }}>
          <h1 className="aisee-heading-1">Routes</h1>
          <button
            className="aisee-button"
            onClick={() => setIsModalOpen(true)}
          >
            Create New Route
          </button>
        </div>

        {filteredRoutes.length === 0 ? (
          <div className="aisee-card" style={{ textAlign: 'center', padding: '3rem' }}>
            <h2 style={{ marginBottom: '1rem', color: 'var(--aisee-text-muted)' }}>No routes found</h2>
            <p style={{ marginBottom: '2rem', color: 'var(--aisee-text-muted)' }}>
              This site has no routes yet
            </p>
            <button
              className="aisee-button"
              onClick={() => setIsModalOpen(true)}
            >
              Create Your First Route
            </button>
          </div>
        ) : (
          <div style={{ display: 'grid', gap: 'var(--aisee-spacing-lg)' }}>
            {filteredRoutes.map(({ route, index }) => (
              <div key={`${route.id}-${index}`} className="aisee-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: expandedRoutes.has(index) ? 'var(--aisee-spacing-md)' : 'var(--aisee-spacing-sm)' }}>
                  <div style={{ flex: 1 }}>
                    <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.25rem', fontWeight: '500', color: 'var(--aisee-text-primary)' }}>
                      {route.route_name}
                    </h3>
                    <p style={{ margin: 0, color: 'var(--aisee-text-muted)', fontSize: '0.875rem' }}>
                      <strong>{route.stops.length}</strong> {route.stops.length === 1 ? 'stop' : 'stops'}
                    </p>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <button
                      className="aisee-button aisee-button--secondary button-small"
                      onClick={() => openEditModal(route, index)}
                    >
                      Edit
                    </button>
                    <button
                      className="aisee-button aisee-button--secondary button-small text-error"
                      onClick={() => handleDeleteRoute(index, route.route_name)}
                    >
                      Delete
                    </button>
                  </div>
                </div>

                {route.stops.length > 0 && expandedRoutes.has(index) && (
                  <div style={{ marginBottom: 'var(--aisee-spacing-sm)' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--aisee-spacing-sm)' }}>
                      {route.stops.map((stop, stopIndex) => (
                        <div
                          key={stopIndex}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            padding: 'var(--aisee-spacing-sm)',
                            backgroundColor: 'var(--aisee-bg-subtle)',
                            borderRadius: 'var(--aisee-border-radius)',
                            border: '1px solid var(--aisee-border-light)'
                          }}
                        >
                          <div
                            style={{
                              minWidth: '24px',
                              height: '24px',
                              borderRadius: '50%',
                              backgroundColor: 'var(--aisee-primary)',
                              color: 'white',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                              fontSize: '0.75rem',
                              fontWeight: 'bold',
                              marginRight: 'var(--aisee-spacing-sm)'
                            }}
                          >
                            {stopIndex + 1}
                          </div>
                          <div style={{ flex: 1 }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                              <span style={{ fontWeight: '500' }}>{stop.point.name}</span>
                              <span
                                style={{
                                  padding: '0.125rem 0.5rem',
                                  fontSize: '0.75rem',
                                  borderRadius: '0.25rem',
                                  backgroundColor: getPriorityColor(stop.priority),
                                  color: 'white',
                                  textTransform: 'capitalize'
                                }}
                              >
                                {stop.priority}
                              </span>
                            </div>
                            {stop.point.description && (
                              <p style={{
                                margin: '0.25rem 0 0 0',
                                fontSize: '0.875rem',
                                color: 'var(--aisee-text-muted)'
                              }}>
                                {stop.point.description}
                              </p>
                            )}
                            {stop.point.tags.length > 0 && (
                              <div style={{ display: 'flex', gap: '0.25rem', marginTop: '0.25rem' }}>
                                {stop.point.tags.map((tag) => (
                                  <span key={tag} className="tag">
                                    {tag}
                                  </span>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {route.stops.length > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                    <button
                      onClick={() => toggleRouteExpansion(index)}
                      style={{
                        background: 'none',
                        border: 'none',
                        color: 'var(--aisee-primary)',
                        cursor: 'pointer',
                        fontSize: '0.875rem',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '0.25rem',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.25rem'
                      }}
                    >
                      {expandedRoutes.has(index) ? 'Hide stops' : 'Show stops'}
                      <span style={{ fontSize: '0.75rem' }}>
                        {expandedRoutes.has(index) ? '▲' : '▼'}
                      </span>
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        <Modal
          isOpen={isModalOpen}
          onClose={closeModal}
          title="Create New Route"
          size="large"
        >
          <RouteForm
            selectedSiteId={selectedSiteId}
            onSave={handleCreateRoute}
            onCancel={closeModal}
          />
        </Modal>

        <Modal
          isOpen={!!editingRoute}
          onClose={closeModal}
          title="Edit Route"
          size="large"
        >
          {editingRoute && (
            <RouteForm
              selectedSiteId={editingRoute.route.site_id}
              initialRoute={editingRoute.route}
              onSave={handleEditRoute}
              onCancel={closeModal}
            />
          )}
        </Modal>
      </div>
    </div>
  );
};
