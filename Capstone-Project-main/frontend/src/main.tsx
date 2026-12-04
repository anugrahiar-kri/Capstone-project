import React from 'react'
import ReactDOM from 'react-dom/client'
import { ApiProvider } from './context/ApiContext'
import { Dashboard } from './components/Dashboard'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ApiProvider>
      <Dashboard />
    </ApiProvider>
  </React.StrictMode>,
)
