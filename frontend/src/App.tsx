import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { PointOfInterestPage } from './pages/PointOfInterestPage'
import { RoutesPage } from './pages/RoutesPage'
import './App.css'

function HomePage() {
  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <div className="home-hero">
          <h1 className="aisee-heading-1">Route Planner</h1>
          <p>Create and manage your travel routes with custom points of interest. Plan your journeys efficiently and discover new places along the way.</p>
        </div>
        
        <div className="aisee-grid aisee-grid--two">
          <div className="aisee-card">
            <h2 className="aisee-heading-2">Points of Interest</h2>
            <p style={{ color: 'var(--aisee-text-secondary)', marginBottom: 'var(--aisee-spacing-lg)' }}>
              Manage and organize your favorite places and destinations. Add detailed information including coordinates, categories, and custom tags.
            </p>
            <Link to="/poi" className="aisee-button">
              Manage Points of Interest
            </Link>
          </div>
          <div className="aisee-card">
            <h2 className="aisee-heading-2">Routes</h2>
            <p style={{ color: 'var(--aisee-text-secondary)', marginBottom: 'var(--aisee-spacing-lg)' }}>
              Create and edit custom routes between your points of interest. Plan multi-stop journeys with estimated times and distances.
            </p>
            <Link to="/routes" className="aisee-button">
              Manage Routes
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}

function App() {
  const location = useLocation();

  const isActiveLink = (path: string) => {
    return location.pathname === path ? 'aisee-nav-link active' : 'aisee-nav-link';
  };

  return (
    <>
      <nav className="aisee-nav">
        <div className="aisee-container">
          <div className="aisee-nav-content">
            <Link to="/" className="aisee-nav-brand">
              Route Planner
            </Link>
            <div className="aisee-nav-links">
              <Link to="/" className={isActiveLink('/')}>
                Home
              </Link>
              <Link to="/poi" className={isActiveLink('/poi')}>
                Points of Interest
              </Link>
              <Link to="/routes" className={isActiveLink('/routes')}>
                Routes
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/poi" element={<PointOfInterestPage />} />
          <Route path="/poi/edit/:id" element={<PointOfInterestPage />} />
          <Route path="/routes" element={<RoutesPage />} />
          <Route path="/routes/edit/:id" element={<RoutesPage />} />
        </Routes>
      </main>
    </>
  )
}

export default App
