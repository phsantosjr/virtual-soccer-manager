import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuth0 } from '@auth0/auth0-react'
import Layout from './components/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import ChampionshipList from './pages/ChampionshipList'
import ChampionshipDetail from './pages/ChampionshipDetail'
import CreateChampionship from './pages/CreateChampionship'
import TeamsList from './pages/TeamsList'
import Profile from './pages/Profile'
import LoadingSpinner from './components/LoadingSpinner'
import ProtectedRoute from './components/ProtectedRoute'
import AuthDebug from './components/AuthDebug'

function App() {
  const { isLoading, isAuthenticated } = useAuth0()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner />
      </div>
    )
  }

  return (
    <BrowserRouter>
      <AuthDebug />
      <Routes>
        <Route path="/login" element={!isAuthenticated ? <Login /> : <Navigate to="/" />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="championships" element={<ChampionshipList />} />
          <Route path="championships/new" element={<CreateChampionship />} />
          <Route path="championships/:id" element={<ChampionshipDetail />} />
          <Route path="teams" element={<TeamsList />} />
          <Route path="profile" element={<Profile />} />
        </Route>
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App

