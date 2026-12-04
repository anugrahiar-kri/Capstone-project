import React, { useEffect, useState } from 'react'
import { ApiProvider } from './context/ApiContext'
import { Dashboard } from './components/Dashboard'

export function App() {
  const [signedIn, setSignedIn] = useState(false)
  const [checking, setChecking] = useState(true)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    const expired = () => {
      setSignedIn(false)
      setError('Your session expired. Please log in again.')
    }
    window.addEventListener('netpulse-session-expired', expired)
    fetch('/api/auth/session')
      .then(response => {
        if (!active) return
        if (response.ok) setSignedIn(true)
        else if (response.status !== 401) setError('Unable to verify your session.')
      })
      .catch(() => { if (active) setError('Cannot connect to the API.') })
      .finally(() => { if (active) setChecking(false) })
    return () => {
      active = false
      window.removeEventListener('netpulse-session-expired', expired)
    }
  }, [])

  const login = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      })
      setPassword('')
      if (response.status === 401) setError('Invalid username or password.')
      else if (!response.ok) setError('Login is unavailable. Check the API configuration.')
      else setSignedIn(true)
    } catch {
      setError('Cannot connect to the API.')
    }
  }

  const logout = async () => {
    try {
      const response = await fetch('/api/auth/logout', { method: 'POST' })
      if (!response.ok) throw new Error('Logout failed')
      setSignedIn(false)
      setPassword('')
      setError('')
    } catch {
      setError('Unable to log out. Check the API connection.')
    }
  }

  if (checking) return <p>Checking login...</p>
  if (!signedIn) {
    return (
      <main style={{ maxWidth: 320, margin: '10vh auto', fontFamily: 'sans-serif' }}>
        <h1>NetPulse</h1>
        <form onSubmit={login}>
          <label>Username <input value={username} onChange={event => setUsername(event.target.value)} autoComplete="username" required /></label>
          <br />
          <label>Password <input type="password" value={password} onChange={event => setPassword(event.target.value)} autoComplete="current-password" required /></label>
          <br />
          <button type="submit">Log in</button>
        </form>
        {error && <p role="alert">{error}</p>}
      </main>
    )
  }
  return (
    <>
      <button onClick={logout}>Log out</button>
      {error && <p role="alert">{error}</p>}
      <ApiProvider><Dashboard /></ApiProvider>
    </>
  )
}
