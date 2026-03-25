import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { adminAPI } from '../services/api'

function Admin() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  // State
  const [users, setUsers] = useState([])
  const [activityLogs, setActivityLogs] = useState([])
  const [stats, setStats] = useState(null)
  const [selectedUser, setSelectedUser] = useState(null)

  // UI state
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [activeTab, setActiveTab] = useState('users') // users, activity, stats

  useEffect(() => {
    loadData()
  }, [activeTab])

  const loadData = async () => {
    setLoading(true)
    try {
      if (activeTab === 'users') {
        const [usersRes, statsRes] = await Promise.all([
          adminAPI.getUsers({ limit: 50 }),
          adminAPI.getStats()
        ])
        setUsers(usersRes.data)
        setStats(statsRes.data)
      } else if (activeTab === 'activity') {
        const activityRes = await adminAPI.getActivityLogs({ limit: 100 })
        setActivityLogs(activityRes.data)
      }
    } catch (err) {
      setError('Failed to load data')
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteUser = async (userId) => {
    if (!confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
      return
    }

    try {
      await adminAPI.deleteUser(userId)
      setSuccess('User deleted successfully!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete user')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleToggleAdmin = async (userId, currentStatus) => {
    const action = currentStatus ? 'remove admin status from' : 'grant admin status to'
    if (!confirm(`Are you sure you want to ${action} this user?`)) {
      return
    }

    try {
      await adminAPI.toggleAdmin(userId, !currentStatus)
      setSuccess('Admin status updated!')
      loadData()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update admin status')
      setTimeout(() => setError(''), 3000)
    }
  }

  const handleViewUserDetails = async (userId) => {
    try {
      const response = await adminAPI.getUserDetails(userId)
      setSelectedUser(response.data)
    } catch (err) {
      setError('Failed to load user details')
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
        <h1>🔧 Admin Panel</h1>
        <div className="navbar-right">
          <button className="btn btn-secondary" onClick={() => navigate('/dashboard')}>
            Back to Dashboard
          </button>
          <div className="user-info">
            <div className="user-avatar">
              {user?.first_name?.[0] || 'A'}
            </div>
            <span>{user?.first_name || 'Admin'}</span>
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
              <div className="stat-value">{stats.total_users}</div>
              <div className="stat-label">Total Users</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.active_users_today}</div>
              <div className="stat-label">Active Today</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.users_with_schedules}</div>
              <div className="stat-label">With Schedules</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.total_keywords}</div>
              <div className="stat-label">Total Keywords</div>
            </div>
          </div>
        )}

        {/* Tabs */}
        <div className="card">
          <div style={{ display: 'flex', gap: '10px', marginBottom: '20px', borderBottom: '1px solid #e0e0e0' }}>
            <button
              className={`btn ${activeTab === 'users' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('users')}
              style={{ borderRadius: '5px 5px 0 0' }}
            >
              Users
            </button>
            <button
              className={`btn ${activeTab === 'activity' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('activity')}
              style={{ borderRadius: '5px 5px 0 0' }}
            >
              Activity Logs
            </button>
          </div>

          {/* Users Tab */}
          {activeTab === 'users' && (
            <div>
              <h2>👥 Users ({users.length})</h2>

              {users.length > 0 ? (
                <table className="users-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Name</th>
                      <th>Username</th>
                      <th>Role</th>
                      <th>Keywords</th>
                      <th>Schedule</th>
                      <th>Last Login</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td>{u.id}</td>
                        <td>{u.first_name} {u.last_name}</td>
                        <td>@{u.username || 'N/A'}</td>
                        <td>
                          <span className={`badge ${u.is_admin ? 'badge-admin' : 'badge-user'}`}>
                            {u.is_admin ? 'Admin' : 'User'}
                          </span>
                        </td>
                        <td>{u.keyword_count}</td>
                        <td>{u.has_schedule ? '✅' : '❌'}</td>
                        <td>
                          {u.last_login
                            ? new Date(u.last_login).toLocaleDateString()
                            : 'Never'}
                        </td>
                        <td>
                          <div style={{ display: 'flex', gap: '5px' }}>
                            <button
                              className="btn btn-secondary"
                              style={{ fontSize: '12px', padding: '4px 8px' }}
                              onClick={() => handleViewUserDetails(u.id)}
                            >
                              View
                            </button>
                            <button
                              className="btn btn-secondary"
                              style={{ fontSize: '12px', padding: '4px 8px' }}
                              onClick={() => handleToggleAdmin(u.id, u.is_admin)}
                              disabled={u.id === user.id}
                            >
                              {u.is_admin ? 'Remove Admin' : 'Make Admin'}
                            </button>
                            <button
                              className="btn btn-danger"
                              style={{ fontSize: '12px', padding: '4px 8px' }}
                              onClick={() => handleDeleteUser(u.id)}
                              disabled={u.id === user.id}
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div className="empty-state">No users found</div>
              )}
            </div>
          )}

          {/* Activity Logs Tab */}
          {activeTab === 'activity' && (
            <div>
              <h2>📊 Activity Logs ({activityLogs.length})</h2>

              {activityLogs.length > 0 ? (
                <table className="users-table">
                  <thead>
                    <tr>
                      <th>Time</th>
                      <th>User</th>
                      <th>Action</th>
                      <th>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    {activityLogs.map((log) => (
                      <tr key={log.id}>
                        <td>{new Date(log.timestamp).toLocaleString()}</td>
                        <td>{log.username}</td>
                        <td>
                          <span className="tag">{log.action}</span>
                        </td>
                        <td style={{ fontSize: '12px', color: '#666' }}>
                          {log.details || '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div className="empty-state">No activity logs found</div>
              )}
            </div>
          )}
        </div>

        {/* User Details Modal */}
        {selectedUser && (
          <div
            style={{
              position: 'fixed',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              background: 'rgba(0,0,0,0.5)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              zIndex: 1000
            }}
            onClick={() => setSelectedUser(null)}
          >
            <div
              className="card"
              style={{ maxWidth: '600px', width: '90%', maxHeight: '80vh', overflow: 'auto' }}
              onClick={(e) => e.stopPropagation()}
            >
              <h2>User Details</h2>

              <div style={{ marginBottom: '20px' }}>
                <h3>Profile</h3>
                <p><strong>Name:</strong> {selectedUser.user.first_name} {selectedUser.user.last_name}</p>
                <p><strong>Username:</strong> @{selectedUser.user.username || 'N/A'}</p>
                <p><strong>Telegram ID:</strong> {selectedUser.user.telegram_chat_id}</p>
                <p><strong>Role:</strong> {selectedUser.user.is_admin ? 'Admin' : 'User'}</p>
                <p><strong>Created:</strong> {new Date(selectedUser.user.created_at).toLocaleString()}</p>
              </div>

              <div style={{ marginBottom: '20px' }}>
                <h3>Keywords ({selectedUser.keywords.length})</h3>
                <div className="keywords-list">
                  {selectedUser.keywords.map((kw) => (
                    <div key={kw.id} className="keyword-tag">{kw.keyword}</div>
                  ))}
                </div>
              </div>

              {selectedUser.schedule && (
                <div style={{ marginBottom: '20px' }}>
                  <h3>Schedule</h3>
                  <p><strong>Time:</strong> {selectedUser.schedule.time}</p>
                  <p><strong>Paper Limit:</strong> {selectedUser.schedule.paper_limit}</p>
                  <p><strong>Status:</strong> {selectedUser.schedule.is_active ? 'Active' : 'Inactive'}</p>
                </div>
              )}

              <div style={{ marginBottom: '20px' }}>
                <h3>Recent Activity</h3>
                {selectedUser.recent_activities.map((act, idx) => (
                  <div key={idx} style={{ fontSize: '14px', marginBottom: '5px' }}>
                    <span className="tag">{act.action}</span> - {new Date(act.timestamp).toLocaleString()}
                  </div>
                ))}
              </div>

              <button className="btn btn-secondary" onClick={() => setSelectedUser(null)}>
                Close
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Admin
