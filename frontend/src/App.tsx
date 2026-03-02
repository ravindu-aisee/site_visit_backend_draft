import { useEffect, useState } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { PointOfInterestPage } from './pages/PointOfInterestPage'
import { RoutesPage } from './pages/RoutesPage'
import { apiService, type Site, type SiteQuestion } from './services/api'
import './App.css'

interface HomePageProps {
  selectedSiteId: number | null
  selectedSiteName?: string
}

function HomePage({ selectedSiteId, selectedSiteName }: HomePageProps) {
  const [questions, setQuestions] = useState<SiteQuestion[]>([])
  const [questionsLoading, setQuestionsLoading] = useState(false)
  const [generatingQuestions, setGeneratingQuestions] = useState(false)
  const [savingQuestionId, setSavingQuestionId] = useState<number | null>(null)
  const [editingQuestionId, setEditingQuestionId] = useState<number | null>(null)
  const [editingQuestionText, setEditingQuestionText] = useState('')
  const [questionsError, setQuestionsError] = useState<string | null>(null)

  const loadSiteQuestions = async (siteId: number) => {
    try {
      setQuestionsLoading(true)
      setQuestionsError(null)
      const response = await apiService.getSiteQuestions(siteId)
      setQuestions(response.questions)
    } catch (error) {
      console.error('Failed to load site questions:', error)
      setQuestionsError('Failed to load questions for this site.')
      setQuestions([])
    } finally {
      setQuestionsLoading(false)
    }
  }

  useEffect(() => {
    if (selectedSiteId === null) {
      setQuestions([])
      setQuestionsError(null)
      setEditingQuestionId(null)
      setEditingQuestionText('')
      return
    }

    loadSiteQuestions(selectedSiteId)
  }, [selectedSiteId])

  const handleGenerateQuestions = async () => {
    if (selectedSiteId === null) return

    try {
      setGeneratingQuestions(true)
      setQuestionsError(null)
      await apiService.generateSiteQuestions(selectedSiteId)
      await loadSiteQuestions(selectedSiteId)
    } catch (error) {
      console.error('Failed to generate questions:', error)
      setQuestionsError('Failed to generate questions. Ensure this site has routes with descriptions.')
    } finally {
      setGeneratingQuestions(false)
    }
  }

  const startEditingQuestion = (question: SiteQuestion) => {
    setEditingQuestionId(question.id)
    setEditingQuestionText(question.question)
  }

  const cancelEditingQuestion = () => {
    setEditingQuestionId(null)
    setEditingQuestionText('')
  }

  const saveQuestionEdit = async () => {
    if (editingQuestionId === null) return
    const trimmedQuestion = editingQuestionText.trim()
    if (trimmedQuestion.length === 0) {
      setQuestionsError('Question cannot be empty.')
      return
    }

    try {
      setSavingQuestionId(editingQuestionId)
      setQuestionsError(null)
      const updatedQuestion = await apiService.updateQuestion(editingQuestionId, trimmedQuestion)

      setQuestions((prev) =>
        prev.map((question) =>
          question.id === updatedQuestion.id ? updatedQuestion : question
        )
      )
      cancelEditingQuestion()
    } catch (error) {
      console.error('Failed to update question:', error)
      setQuestionsError('Failed to update question. Please try again.')
    } finally {
      setSavingQuestionId(null)
    }
  }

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

        <div className="aisee-card home-questions-card">
          <div className="home-questions-header">
            <div>
              <h2 className="aisee-heading-2">Site Questions</h2>
              <p className="home-questions-subtitle">
                Questions used for route guidance for the selected site.
              </p>
            </div>
            <button
              className="aisee-button"
              onClick={handleGenerateQuestions}
              disabled={selectedSiteId === null || generatingQuestions}
            >
              {generatingQuestions ? 'Generating...' : 'Generate Questions'}
            </button>
          </div>

          {selectedSiteId === null && (
            <p className="home-questions-empty">Select a site from the navbar to view questions.</p>
          )}

          {selectedSiteId !== null && questionsLoading && (
            <p className="home-questions-empty">Loading questions...</p>
          )}

          {selectedSiteId !== null && !questionsLoading && questionsError && (
            <p className="home-questions-error">{questionsError}</p>
          )}

          {selectedSiteId !== null && !questionsLoading && !questionsError && questions.length === 0 && (
            <p className="home-questions-empty">No saved questions for this site yet.</p>
          )}

          {selectedSiteId !== null && !questionsLoading && questions.length > 0 && (
            <ol className="home-questions-list">
              {questions.map((question) => (
                <li key={question.id} className="home-question-item">
                  {editingQuestionId === question.id ? (
                    <div className="home-question-edit-row">
                      <input
                        type="text"
                        className="aisee-input"
                        value={editingQuestionText}
                        onChange={(e) => setEditingQuestionText(e.target.value)}
                      />
                      <button
                        className="aisee-button"
                        onClick={saveQuestionEdit}
                        disabled={savingQuestionId === question.id}
                      >
                        {savingQuestionId === question.id ? 'Saving...' : 'Save'}
                      </button>
                      <button
                        className="aisee-button aisee-button--secondary"
                        onClick={cancelEditingQuestion}
                        disabled={savingQuestionId === question.id}
                      >
                        Cancel
                      </button>
                    </div>
                  ) : (
                    <div className="home-question-row">
                      <span>{question.question}</span>
                      <button
                        className="aisee-button aisee-button--secondary"
                        onClick={() => startEditingQuestion(question)}
                        disabled={editingQuestionId !== null}
                      >
                        Edit
                      </button>
                    </div>
                  )}
                </li>
              ))}
            </ol>
          )}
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
          <Route path="/" element={<HomePage selectedSiteId={selectedSiteId} selectedSiteName={selectedSiteName} />} />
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
