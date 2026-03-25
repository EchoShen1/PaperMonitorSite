import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { keywordsAPI, papersAPI, usersAPI } from '../services/api'

function Dashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  // State
  const [keywords, setKeywords] = useState([])
  const [papers, setPapers] = useState([])
  const [schedule, setSchedule] = useState(null)
  const [stats, setStats] = useState(null)

  // Form state
  const [newKeyword, setNewKeyword] = useState('')
  const [scheduleTime, setScheduleTime] = useState('09:00')
  const [paperLimit, setPaperLimit] = useState(5)

  // UI state
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const [keywordsRes, papersRes, scheduleRes, statsRes] = await Promise.all([
        keywordsAPI.getAll(),
        papersAPI.getAll({ limit: 10 }),
        usersAPI.getSchedule(),
        papersAPI.getStats()
      ])

      setKeywords(keywordsRes.data)
      setPapers(papersRes.data)
      setSchedule(scheduleRes.data)
      setStats(statsRes.data)

      if (scheduleRes.data) {
        setScheduleTime(scheduleRes.data.time)
        setPaperLimit(scheduleRes.data.paper_limit)
      }
    } catch (err) {
      setError('Failed to load data')
    } finally {
      setLoading(false)
    }
  }

  const handleAddKeyword = async (e) => {
    e.preventDefault()
    if (!newKeyword.trim()) return

    try {
      await keywordsAPI.create(newKeyword.trim())
      setNewKeyword('')
      setSuccess('Keyword added successfully!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add keyword')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleDeleteKeyword = async (keywordId) => {
    if (!confirm('Delete this keyword?')) return

    try {
      await keywordsAPI.delete(keywordId)
      setSuccess('Keyword deleted!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError('Failed to delete keyword')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleSaveSchedule = async (e) => {
    e.preventDefault()

    try {
      await usersAPI.createSchedule({
        time: scheduleTime,
        paper_limit: parseInt(paperLimit),
        timezone: 'UTC'
      })
      setSuccess('Schedule saved successfully!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save schedule')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleDeleteSchedule = async () => {
    if (!confirm('Remove notification schedule?')) return

    try {
      await usersAPI.deleteSchedule()
      setSuccess('Schedule removed!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError('Failed to remove schedule')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleLogout = async () => {
    await logout()
    navigate('/')
  }

  if (loading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <div className="dashboard-container">
      {/* Navbar */}
      <nav className="navbar">
        <h1>📚 PaperMonitorSite</h1>
        <div className="navbar-right">
          {user?.is_admin && (
            <button className="btn btn-primary" onClick={() => navigate('/admin')}>
              Admin Panel
            </button>
          )}
          <div className="user-info">
            <div className="user-avatar">
              {user?.first_name?.[0] || 'U'}
            </div>
            <span>{user?.first_name || 'User'}</span>
          </div>
          <button className="btn btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </nav>

      {/* Main Content */}
      <div className="main-content">
        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        {/* Stats */}
        {stats && (
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{stats.total_papers}</div>
              <div className="stat-label">Total Papers</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.unnotified_papers}</div>
              <div className="stat-label">New Papers</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{keywords.length}</div>
              <div className="stat-label">Keywords</div>
            </div>
          </div>
        )}

        {/* Keywords */}
        <div className="card">
          <h2>🔑 My Keywords</h2>

          {keywords.length > 0 ? (
            <div className="keywords-list">
              {keywords.map((kw) => (
                <div key={kw.id} className="keyword-tag">
                  {kw.keyword}
                  <button onClick={() => handleDeleteKeyword(kw.id)}>×</button>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">No keywords yet. Add your first keyword below!</p>
          )}

          <form className="keyword-form" onSubmit={handleAddKeyword}>
            <input
              type="text"
              placeholder="Enter keyword (e.g., machine learning)"
              value={newKeyword}
              onChange={(e) => setNewKeyword(e.target.value)}
            />
            <button type="submit" className="btn btn-primary">
              Add Keyword
            </button>
          </form>
        </div>

        {/* Schedule */}
        <div className="card">
          <h2>⏰ Notification Schedule</h2>

          {schedule && (
            <div className="schedule-info">
              <p><strong>Current Schedule:</strong></p>
              <p>Time: {schedule.time} ({schedule.timezone})</p>
              <p>Papers per day: {schedule.paper_limit}</p>
              <p>Status: {schedule.is_active ? '✅ Active' : '❌ Inactive'}</p>
              {schedule.last_sent_at && (
                <p>Last sent: {new Date(schedule.last_sent_at).toLocaleString()}</p>
              )}
            </div>
          )}

          <form className="schedule-form" onSubmit={handleSaveSchedule}>
            <div className="form-group">
              <label>Notification Time (UTC)</label>
              <input
                type="time"
                value={scheduleTime}
                onChange={(e) => setScheduleTime(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>Papers per Day (1-20)</label>
              <input
                type="number"
                min="1"
                max="20"
                value={paperLimit}
                onChange={(e) => setPaperLimit(e.target.value)}
                required
              />
            </div>

            <div style={{ display: 'flex', gap: '10px' }}>
              <button type="submit" className="btn btn-primary">
                {schedule ? 'Update Schedule' : 'Create Schedule'}
              </button>
              {schedule && (
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={handleDeleteSchedule}
                >
                  Remove Schedule
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Recent Papers */}
        <div className="card">
          <h2>📄 Recent Papers</h2>

          {papers.length > 0 ? (
            <div className="papers-list">
              {papers.map((paper) => (
                <div key={paper.id} className="paper-item">
                  <div className="paper-title">{paper.title}</div>

                  {paper.authors && (
                    <div className="paper-meta">👥 {paper.authors}</div>
                  )}

                  <div className="paper-meta">
                    📍 {paper.source} •
                    {paper.published_date && ` ${new Date(paper.published_date).toLocaleDateString()}`}
                  </div>

                  {paper.matched_keywords && paper.matched_keywords.length > 0 && (
                    <div className="paper-tags">
                      {paper.matched_keywords.map((kw, idx) => (
                        <span key={idx} className="tag">{kw}</span>
                      ))}
                    </div>
                  )}

                  {paper.abstract && (
                    <div className="paper-abstract">
                      {paper.abstract.length > 200
                        ? paper.abstract.substring(0, 200) + '...'
                        : paper.abstract}
                    </div>
                  )}

                  <a
                    href={paper.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="paper-link"
                  >
                    🔗 Read Paper
                  </a>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <p>No papers yet!</p>
              <p>Add keywords above and papers will appear here automatically.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
