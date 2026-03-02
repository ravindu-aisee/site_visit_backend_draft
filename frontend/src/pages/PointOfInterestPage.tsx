import { useState, useEffect } from 'react';
import { Modal } from '../components/Modal';
import { POIForm } from '../components/POIForm';
import { apiService } from '../services/api';
import type { Point, PointWithIndex } from '../services/api';

interface PointOfInterestPageProps {
  selectedSiteId: number | null;
}

export function PointOfInterestPage({ selectedSiteId }: PointOfInterestPageProps) {
  const [points, setPoints] = useState<PointWithIndex[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingPoint, setEditingPoint] = useState<PointWithIndex | undefined>(undefined);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    loadPoints();
  }, []);

  const loadPoints = async () => {
    try {
      setLoading(true);
      const data = await apiService.getPoints();
      const pointsWithIndex: PointWithIndex[] = data.map((point, index) => ({
        ...point,
        site_id: point.site_id ?? 1,
        index
      }));
      setPoints(pointsWithIndex);
      setError(null);
    } catch (err) {
      setError('Failed to load points. Please check if the server is running.');
      console.error('Error loading points:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePoint = async (pointData: Point) => {
    if (selectedSiteId === null) {
      alert('Please select a site first.');
      return;
    }

    try {
      setIsSubmitting(true);
      await apiService.createPoint({
        ...pointData,
        site_id: selectedSiteId
      });
      setIsModalOpen(false);
      setEditingPoint(undefined);
      await loadPoints();
    } catch (err) {
      console.error('Error creating point:', err);
      alert('Failed to create point');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleUpdatePoint = async (pointData: Point) => {
    if (editingPoint?.index === undefined) return;
    
    try {
      setIsSubmitting(true);
      await apiService.updatePoint(editingPoint.index, {
        ...pointData,
        site_id: editingPoint.site_id ?? selectedSiteId ?? 1
      });
      setIsModalOpen(false);
      setEditingPoint(undefined);
      await loadPoints();
    } catch (err) {
      console.error('Error updating point:', err);
      alert('Failed to update point');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDeletePoint = async (index: number) => {
    if (!confirm('Are you sure you want to delete this point?')) {
      return;
    }

    try {
      await apiService.deletePoint(index);
      await loadPoints();
    } catch (err) {
      console.error('Error deleting point:', err);
      alert('Failed to delete point');
    }
  };

  const openCreateModal = () => {
    setEditingPoint(undefined);
    setIsModalOpen(true);
  };

  const openEditModal = (point: PointWithIndex) => {
    setEditingPoint(point);
    setIsModalOpen(true);
  };

  const closeModal = () => {
    setIsModalOpen(false);
    setEditingPoint(undefined);
  };

  const handleFormSubmit = editingPoint ? handleUpdatePoint : handleCreatePoint;
  const filteredPoints = selectedSiteId === null
    ? []
    : points.filter((point) => (point.site_id ?? 1) === selectedSiteId);

  if (loading) {
    return (
      <div className="aisee-page">
        <div className="aisee-container">
          <h1 className="aisee-heading-1">Points of interest</h1>
          <div className="empty-state">
            <p>Loading points...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="aisee-page">
        <div className="aisee-container">
          <h1 className="aisee-heading-1">Points of interest</h1>
          <div className="empty-state">
            <h3>Error</h3>
            <p>{error}</p>
            <button className="aisee-button" onClick={loadPoints}>
              Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (selectedSiteId === null) {
    return (
      <div className="aisee-page">
        <div className="aisee-container">
          <h1 className="aisee-heading-1">Points of interest</h1>
          <div className="empty-state">
            <h3>No Site Selected</h3>
            <p>Select a site from the navigation bar to view points of interest.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <div className="page-header">
          <h1 className="aisee-heading-1">Points of interest</h1>
          <button className="aisee-button" onClick={openCreateModal}>
            Create New Point
          </button>
        </div>

        {filteredPoints.length === 0 ? (
          <div className="empty-state">
            <h3>No Points</h3>
            <p>This site has no points of interest yet.</p>
            <button className="aisee-button" onClick={openCreateModal}>
              Create Your First Point of Interest
            </button>
          </div>
        ) : (
          <div className="poi-cards-grid">
            {filteredPoints.map((point) => (
              <div key={point.index} className="poi-card">
                {point.image_url && (
                  <div className="poi-card-image">
                    <img 
                      src={point.image_url} 
                      alt={point.name}
                      onError={(e) => {
                        e.currentTarget.style.display = 'none';
                      }}
                    />
                  </div>
                )}
                
                <div className="poi-card-content">
                  <div className="poi-card-header">
                    <div>
                      <h3 className="poi-card-title">{point.name}</h3>
                      {/* <div className="poi-card-category">#{point.index}</div> */}
                    </div>
                  </div>
                  
                  <div className="poi-card-summary">{point.summary}</div>
                  {/* <p className="poi-card-description">{point.description}</p> */}
                  
                  {point.tags.length > 0 && (
                    <div className="poi-card-tags">
                      {point.tags.map((tag) => (
                        <span key={tag} className="poi-card-tag">
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                  
                  <div className="poi-card-actions">
                    <button 
                      className="aisee-button aisee-button--secondary"
                      onClick={() => openEditModal(point)}
                    >
                      Edit
                    </button>
                    <button 
                      className="aisee-button button-danger"
                      onClick={() => handleDeletePoint(point.index)}
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        <Modal
          isOpen={isModalOpen}
          onClose={closeModal}
          title={editingPoint ? 'Edit Point' : 'Create Point'}
          size="medium"
        >
          <POIForm
            point={editingPoint}
            onSubmit={handleFormSubmit}
            onCancel={closeModal}
            isLoading={isSubmitting}
          />
        </Modal>
      </div>
    </div>
  );
}
