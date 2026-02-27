import React, { useState, useEffect } from 'react';

interface PointOfInterest {
  id?: string;
  name: string;
  description: string;
  latitude: number;
  longitude: number;
  category: string;
  tags: string[];
  address?: string;
  website?: string;
  phoneNumber?: string;
  openingHours?: string;
  rating?: number;
}

interface PointOfInterestPageProps {
  poiId?: string;
  onSave?: (poi: PointOfInterest) => void;
  onCancel?: () => void;
}

export const PointOfInterestPage: React.FC<PointOfInterestPageProps> = ({
  poiId,
  onSave,
  onCancel
}) => {
  const [poi, setPoi] = useState<PointOfInterest>({
    name: '',
    description: '',
    latitude: 0,
    longitude: 0,
    category: 'general',
    tags: [],
    address: '',
    website: '',
    phoneNumber: '',
    openingHours: '',
    rating: 0
  });
  
  const [tagInput, setTagInput] = useState('');
  const [isEditing] = useState(!!poiId);

  useEffect(() => {
    if (poiId) {
      // In a real app, you'd fetch the POI data from an API
      // For now, we'll simulate loading data
      console.log('Loading POI with ID:', poiId);
    }
  }, [poiId]);

  const handleInputChange = (field: keyof PointOfInterest, value: string | number) => {
    setPoi(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddTag = () => {
    if (tagInput.trim() && !poi.tags.includes(tagInput.trim())) {
      setPoi(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const handleRemoveTag = (tagToRemove: string) => {
    setPoi(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (onSave) {
      onSave(poi);
    }
  };

  const categories = [
    'general',
    'restaurant',
    'hotel',
    'attraction',
    'shopping',
    'transportation',
    'healthcare',
    'education',
    'entertainment',
    'outdoor'
  ];

  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <h1 className="aisee-heading-1">
          {isEditing ? 'Edit Point of Interest' : 'Add New Point of Interest'}
        </h1>
        
        <div className="aisee-card">
          <form onSubmit={handleSubmit}>
            <div className="aisee-grid aisee-grid--two">
              <div>
                <div className="aisee-form-group">
                  <label htmlFor="name" className="aisee-label">
                    Name *
                  </label>
                  <input
                    type="text"
                    id="name"
                    className="aisee-input"
                    value={poi.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="Enter point of interest name"
                    required
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="description" className="aisee-label">
                    Description
                  </label>
                  <textarea
                    id="description"
                    className="aisee-input aisee-textarea"
                    value={poi.description}
                    onChange={(e) => handleInputChange('description', e.target.value)}
                    placeholder="Describe this point of interest..."
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="category" className="aisee-label">
                    Category
                  </label>
                  <select
                    id="category"
                    className="aisee-input"
                    value={poi.category}
                    onChange={(e) => handleInputChange('category', e.target.value)}
                  >
                    {categories.map(category => (
                      <option key={category} value={category}>
                        {category.charAt(0).toUpperCase() + category.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="address" className="aisee-label">
                    Address
                  </label>
                  <input
                    type="text"
                    id="address"
                    className="aisee-input"
                    value={poi.address}
                    onChange={(e) => handleInputChange('address', e.target.value)}
                    placeholder="Street address"
                  />
                </div>
              </div>

              <div>
                <div className="aisee-grid">
                  <div className="aisee-form-group">
                    <label htmlFor="latitude" className="aisee-label">
                      Latitude *
                    </label>
                    <input
                      type="number"
                      id="latitude"
                      className="aisee-input"
                      value={poi.latitude}
                      onChange={(e) => handleInputChange('latitude', parseFloat(e.target.value))}
                      step="any"
                      placeholder="0.000000"
                      required
                    />
                  </div>

                  <div className="aisee-form-group">
                    <label htmlFor="longitude" className="aisee-label">
                      Longitude *
                    </label>
                    <input
                      type="number"
                      id="longitude"
                      className="aisee-input"
                      value={poi.longitude}
                      onChange={(e) => handleInputChange('longitude', parseFloat(e.target.value))}
                      step="any"
                      placeholder="0.000000"
                      required
                    />
                  </div>
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="website" className="aisee-label">
                    Website
                  </label>
                  <input
                    type="url"
                    id="website"
                    className="aisee-input"
                    value={poi.website}
                    onChange={(e) => handleInputChange('website', e.target.value)}
                    placeholder="https://example.com"
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="phoneNumber" className="aisee-label">
                    Phone Number
                  </label>
                  <input
                    type="tel"
                    id="phoneNumber"
                    className="aisee-input"
                    value={poi.phoneNumber}
                    onChange={(e) => handleInputChange('phoneNumber', e.target.value)}
                    placeholder="+1 (555) 123-4567"
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="openingHours" className="aisee-label">
                    Opening Hours
                  </label>
                  <input
                    type="text"
                    id="openingHours"
                    className="aisee-input"
                    value={poi.openingHours}
                    onChange={(e) => handleInputChange('openingHours', e.target.value)}
                    placeholder="Mon-Fri: 9AM-5PM"
                  />
                </div>

                <div className="aisee-form-group">
                  <label htmlFor="rating" className="aisee-label">
                    Rating (1-5)
                  </label>
                  <input
                    type="number"
                    id="rating"
                    className="aisee-input"
                    value={poi.rating}
                    onChange={(e) => handleInputChange('rating', parseFloat(e.target.value))}
                    min="1"
                    max="5"
                    step="0.1"
                    placeholder="4.5"
                  />
                </div>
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
                {poi.tags.map(tag => (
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

            <div className="aisee-form-actions">
              <button type="submit" className="aisee-button">
                {isEditing ? 'Update Point of Interest' : 'Create Point of Interest'}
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