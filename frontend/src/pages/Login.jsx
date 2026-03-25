import React, { useState, useCallback } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { authAPI } from '../services/api'
import TelegramLoginButton from '../components/TelegramLoginButton'
import config from '../config'

function Login() {
  const { login } = useAuth()
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [loginKey, setLoginKey] = useState(Date.now()) // Force re-render of Telegram widget

  const handleTelegramAuth = useCallback(async (user) => {
    setLoading(true)
    setError('')

    try {
      const response = await authAPI.telegramLogin(user)
      login(response.data.access_token, response.data.user)
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }, [login])

  return (
    <div className="login-container">
      <div className="login-box">
        <h1>📚 PaperMonitorSite</h1>
        <p>Stay updated with the latest research papers</p>

        {error && <div className="error-message">{error}</div>}

        {/* Telegram Login Widget */}
        <div style={{ marginBottom: '15px' }}>
          <TelegramLoginButton
            key={loginKey}
            botUsername={config.telegramBotUsername}
            onAuth={handleTelegramAuth}
            buttonSize="large"
          />
        </div>

        {/* Switch Account Button */}
        <div style={{ marginTop: '15px', textAlign: 'center' }}>
          <button
            className="btn btn-link"
            onClick={() => {
              // Clear Telegram auth data and reload widget
              if (window.Telegram) {
                delete window.Telegram
              }
              // Clear any Telegram cookies/storage
              document.cookie.split(";").forEach((c) => {
                if (c.includes('telegram')) {
                  document.cookie = c.replace(/^ +/, "").replace(/=.*/, "=;expires=" + new Date().toUTCString() + ";path=/");
                }
              })
              setLoginKey(Date.now())
            }}
            style={{
              fontSize: '12px',
              color: '#666',
              textDecoration: 'underline',
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              padding: '5px'
            }}
          >
            🔄 重新加载登录按钮
          </button>

          <div style={{
            fontSize: '11px',
            color: '#999',
            marginTop: '10px',
            padding: '10px',
            backgroundColor: '#f8f9fa',
            borderRadius: '4px'
          }}>
            <p style={{ margin: '0 0 8px 0' }}>
              <strong>如何切换 Telegram 账号：</strong>
            </p>
            <ol style={{ margin: '0', paddingLeft: '20px', textAlign: 'left' }}>
              <li>在Telegram中 Terminate session & Disconnect</li>
              <li>返回此页面点击"重新加载登录按钮"</li>
            </ol>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Login
