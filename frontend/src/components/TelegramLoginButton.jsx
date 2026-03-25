import React, { useEffect, useRef, useState } from 'react'

function TelegramLoginButton({ botUsername, onAuth, buttonSize = 'large', requestAccess = 'write' }) {
  const containerRef = useRef(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!containerRef.current) return

    setError(null)

    // Validate bot username
    if (!botUsername || botUsername.trim() === '') {
      setError('Bot username is not configured')
      return
    }

    // Create script element
    const script = document.createElement('script')
    script.src = 'https://telegram.org/js/telegram-widget.js?22'
    script.async = true
    script.setAttribute('data-telegram-login', botUsername)
    script.setAttribute('data-size', buttonSize)
    script.setAttribute('data-onauth', 'onTelegramAuth(user)')
    script.setAttribute('data-request-access', requestAccess)

    // Handle script load errors
    script.onerror = () => {
      setError('Failed to load Telegram widget. Please check your internet connection.')
    }

    // Clear container and append script
    containerRef.current.innerHTML = ''
    containerRef.current.appendChild(script)

    // Set up global callback
    window.onTelegramAuth = onAuth

    return () => {
      if (containerRef.current) {
        containerRef.current.innerHTML = ''
      }
    }
  }, [botUsername, buttonSize, requestAccess, onAuth])

  if (error) {
    return (
      <div style={{
        padding: '10px',
        backgroundColor: '#fff3cd',
        border: '1px solid #ffc107',
        borderRadius: '4px',
        color: '#856404',
        fontSize: '14px'
      }}>
        ⚠️ {error}
      </div>
    )
  }

  return <div ref={containerRef}></div>
}

export default TelegramLoginButton
