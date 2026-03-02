import { useEffect, useState } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { PointOfInterestPage } from './pages/PointOfInterestPage'
import { RoutesPage } from './pages/RoutesPage'
import { apiService, type Site } from './services/api'
import './App.css'

interface HomePageProps {
  selectedSiteName?: string
}

function HomePage({ selectedSiteName }: HomePageProps) {
  return (
    <div className="aisee-page">
      <div className="aisee-container">
        <div className="home-hero">
          <h1 className="aisee-heading-1">Route Planner</h1>
          <p>Create and manage your travel routes with custom points of interest. Plan your journeys efficiently and discover new places along the way.</p>
          {selectedSiteName && (
            <p className="home-selected-site">Current site: {selectedSiteName}</p>
          )}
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
  const location = useLocation()
  const [sites, setSites] = useState<Site[]>([])
  const [selectedSiteId, setSelectedSiteId] = useState<number | null>(null)

  useEffect(() => {
    const loadSites = async () => {
      try {
        const siteData = await apiService.getSites()
        setSites(siteData)
        if (siteData.length > 0) {
          setSelectedSiteId((current) => {
            if (current !== null && siteData.some((site) => site.id === current)) {
              return current
            }
            return siteData[0].id
          })
        }
      } catch (error) {
        console.error('Failed to load sites:', error)
      }
    }

    loadSites()
  }, [])

  const isActiveLink = (path: string) => {
    return location.pathname === path ? 'aisee-nav-link active' : 'aisee-nav-link'
  }

  const selectedSiteName = sites.find((site) => site.id === selectedSiteId)?.name

  return (
    <>
      <nav className="aisee-nav">
        <div className="aisee-container">
          <div className="aisee-nav-content">
            <Link to="/" className="aisee-nav-brand">
              Route Planner
            </Link>
            <div className="aisee-nav-links">
              <div className="aisee-site-picker">
                <label htmlFor="site-select" className="aisee-site-picker-label">
                  Site
                </label>
                <select
                  id="site-select"
                  className="aisee-input aisee-nav-select"
                  value={selectedSiteId ?? ''}
                  onChange={(e) => setSelectedSiteId(Number(e.target.value))}
                  disabled={sites.length === 0}
                >
                  {sites.length === 0 ? (
                    <option value="">No sites</option>
                  ) : (
                    sites.map((site) => (
                      <option key={site.id} value={site.id}>
                        {site.name}
                      </option>
                    ))
                  )}
                </select>
              </div>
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
          <Route path="/" element={<HomePage selectedSiteName={selectedSiteName} />} />
          <Route path="/poi" element={<PointOfInterestPage selectedSiteId={selectedSiteId} />} />
          <Route path="/poi/edit/:id" element={<PointOfInterestPage selectedSiteId={selectedSiteId} />} />
          <Route path="/routes" element={<RoutesPage selectedSiteId={selectedSiteId} />} />
          <Route path="/routes/edit/:id" element={<RoutesPage selectedSiteId={selectedSiteId} />} />
        </Routes>
      </main>
    </>
  )
}

export default App
