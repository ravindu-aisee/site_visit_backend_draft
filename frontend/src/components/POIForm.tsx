import React, { useState } from 'react';
import type { Point, PointWithIndex } from '../services/api';

interface POIFormProps {
  point?: PointWithIndex;
  onSubmit: (pointData: Point) => Promise<void>;
  onCancel: () => void;
  isLoading?: boolean;
}

export const POIForm: React.FC<POIFormProps> = ({ 
  point, 
  onSubmit, 
  onCancel, 
  isLoading = false 
}) => {
  const [formData, setFormData] = useState(() => {
    if (point) {
      return {
        name: point.name,
        summary: point.summary,
        description: point.description,
        image_url: point.image_url || '',
        tags: point.tags
      };
    }
    return {
      name: '',
      summary: '',
      description: '',
      image_url: '',
      tags: [] as string[]
    };
  });
  
  const [newTag, setNewTag] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await onSubmit(formData);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const addTag = () => {
    if (newTag.trim() && !formData.tags.includes(newTag.trim())) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, newTag.trim()]
      }));
      setNewTag('');
    }
  };

  const removeTag = (tagToRemove: string) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove)
    }));
  };

  const handleTagKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      addTag();
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="aisee-form-group">
        <label className="aisee-label" htmlFor="name">Name *</label>
        <input
          type="text"
          id="name"
          name="name"
          className="aisee-input"
          value={formData.name}
          onChange={handleInputChange}
          required
          placeholder="Enter point name"
        />
      </div>

      <div className="aisee-form-group">
        <label className="aisee-label" htmlFor="summary">Summary *</label>
        <input
          type="text"
          id="summary"
          name="summary"
          className="aisee-input"
          value={formData.summary}
          onChange={handleInputChange}
          required
          placeholder="Enter point summary"
        />
      </div>

      <div className="aisee-form-group">
        <label className="aisee-label" htmlFor="description">Description *</label>
        <textarea
          id="description"
          name="description"
          className="aisee-textarea"
          value={formData.description}
          onChange={handleInputChange}
          required
          placeholder="Enter detailed description"
          rows={4}
        />
      </div>

      <div className="aisee-form-group">
        <label className="aisee-label" htmlFor="image_url">Image URL</label>
        <input
          type="url"
          id="image_url"
          name="image_url"
          className="aisee-input"
          value={formData.image_url}
          onChange={handleInputChange}
          placeholder="https://example.com/image.jpg"
        />
      </div>

      <div className="aisee-form-group">
        <label className="aisee-label">Tags</label>
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <input
            type="text"
            className="aisee-input"
            value={newTag}
            onChange={(e) => setNewTag(e.target.value)}
            onKeyPress={handleTagKeyPress}
            placeholder="Add a tag"
            style={{ flex: 1 }}
          />
          <button
            type="button"
            className="aisee-button--secondary"
            onClick={addTag}
            disabled={!newTag.trim()}
          >
            Add
          </button>
        </div>
        {formData.tags.length > 0 && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.25rem' }}>
            {formData.tags.map(tag => (
              <span key={tag} className="tag">
                {tag}
                <button
                  type="button"
                  onClick={() => removeTag(tag)}
                  style={{ marginLeft: '0.25rem' }}
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="aisee-form-actions">
        <button 
          type="submit" 
          className="aisee-button"
          disabled={isLoading}
        >
          {isLoading ? 'Saving...' : point ? 'Update Point' : 'Create Point'}
        </button>
        <button 
          type="button" 
          className="aisee-button--secondary"
          onClick={onCancel}
          disabled={isLoading}
        >
          Cancel
        </button>
      </div>
    </form>
  );
};