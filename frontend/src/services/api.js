import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add JWT token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  telegramLogin: (authData) => api.post('/auth/telegram-login', authData),
  getMe: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
}

// Keywords API
export const keywordsAPI = {
  getAll: () => api.get('/keywords'),
  create: (keyword) => api.post('/keywords', { keyword }),
  delete: (keywordId) => api.delete(`/keywords/${keywordId}`),
}

// Papers API
export const papersAPI = {
  getAll: (params) => api.get('/papers', { params }),
  getById: (paperId) => api.get(`/papers/${paperId}`),
  getStats: () => api.get('/papers/stats/summary'),
}

// Users API
export const usersAPI = {
  getSchedule: () => api.get('/users/schedule'),
  createSchedule: (scheduleData) => api.post('/users/schedule', scheduleData),
  deleteSchedule: () => api.delete('/users/schedule'),
}

// Admin API
export const adminAPI = {
  getUsers: (params) => api.get('/admin/users', { params }),
  getUserDetails: (userId) => api.get(`/admin/users/${userId}`),
  deleteUser: (userId) => api.delete(`/admin/users/${userId}`),
  toggleAdmin: (userId, isAdmin) => api.patch(`/admin/users/${userId}/admin`, null, { params: { is_admin: isAdmin } }),
  getActivityLogs: (params) => api.get('/admin/activity', { params }),
  getStats: () => api.get('/admin/stats'),
}

export default api
