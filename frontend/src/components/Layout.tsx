import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth0 } from '@auth0/auth0-react'
import { useAuth } from '@/hooks/useAuth'
import ThemeToggle from './ThemeToggle'
import {
  HomeIcon,
  TrophyIcon,
  UserIcon,
  PlusIcon,
  ArrowRightOnRectangleIcon,
  UserGroupIcon,
} from '@heroicons/react/24/outline'
import { initTheme } from '@/lib/theme'
import { useEffect } from 'react'

export default function Layout() {
  const { logout } = useAuth0()
  const { user, isAdmin, isModerator } = useAuth()
  const location = useLocation()

  useEffect(() => {
    initTheme()
  }, [])

  const handleLogout = () => {
    // Construir URL de retorno
    const returnTo = `${window.location.origin}/login`
    
    // Limpar cache local antes do logout (garantir limpeza mesmo se Auth0 falhar)
    try {
      const auth0Keys = Object.keys(localStorage).filter(key => 
        key.startsWith('@@auth0spajs@@')
      )
      auth0Keys.forEach(key => localStorage.removeItem(key))
      sessionStorage.clear()
    } catch (error) {
      console.warn('Erro ao limpar cache local:', error)
    }
    
    // Fazer logout no Auth0
    // Nota: A URL de retorno deve estar nas "Allowed Logout URLs" do Auth0 Dashboard
    // Se a URL não estiver configurada, o Auth0 mostrará um erro
    // Nesse caso, o cache já foi limpo acima, então o usuário será redirecionado
    try {
      logout({
        logoutParams: {
          returnTo,
        },
      }).catch((error: any) => {
        console.error('Erro ao fazer logout no Auth0:', error)
        // Se o logout do Auth0 falhar, redirecionar manualmente
        // O cache já foi limpo acima
        window.location.href = '/login'
      })
    } catch (error: any) {
      console.error('Erro ao chamar logout do Auth0:', error)
      // Fallback: redirecionar manualmente
      window.location.href = '/login'
    }
  }

  const isActive = (path: string) => location.pathname === path

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-8">
              <Link to="/" className="flex items-center space-x-2">
                <TrophyIcon className="h-8 w-8 text-primary-600" />
                <span className="text-xl font-bold text-gray-900 dark:text-white">
                  VSM
                </span>
              </Link>
              <nav className="hidden md:flex space-x-4">
                <Link
                  to="/"
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive('/')
                      ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                      : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  Dashboard
                </Link>
                <Link
                  to="/championships"
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive('/championships')
                      ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                      : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  Campeonatos
                </Link>
                <Link
                  to="/teams"
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive('/teams')
                      ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                      : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  Times
                </Link>
                {(isAdmin || isModerator) && (
                  <Link
                    to="/championships/new"
                    className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                      isActive('/championships/new')
                        ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                        : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                    }`}
                  >
                    Novo Campeonato
                  </Link>
                )}
              </nav>
            </div>
            <div className="flex items-center space-x-4">
              <ThemeToggle />
              <Link
                to="/profile"
                className="flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              >
                <UserIcon className="h-5 w-5" />
                <span className="hidden sm:inline">{user?.name || user?.email}</span>
              </Link>
              <button
                onClick={handleLogout}
                className="flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              >
                <ArrowRightOnRectangleIcon className="h-5 w-5" />
                <span className="hidden sm:inline">Sair</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Mobile Navigation */}
      <nav className="md:hidden bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <div className="px-4 py-2 space-y-1">
          <Link
            to="/"
            className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium ${
              isActive('/')
                ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                : 'text-gray-700 dark:text-gray-300'
            }`}
          >
            <HomeIcon className="h-5 w-5" />
            <span>Dashboard</span>
          </Link>
          <Link
            to="/championships"
            className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium ${
              isActive('/championships')
                ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                : 'text-gray-700 dark:text-gray-300'
            }`}
          >
            <TrophyIcon className="h-5 w-5" />
            <span>Campeonatos</span>
          </Link>
          <Link
            to="/teams"
            className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium ${
              isActive('/teams')
                ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                : 'text-gray-700 dark:text-gray-300'
            }`}
          >
            <UserGroupIcon className="h-5 w-5" />
            <span>Times</span>
          </Link>
          {(isAdmin || isModerator) && (
            <Link
              to="/championships/new"
              className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium ${
                isActive('/championships/new')
                  ? 'bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                  : 'text-gray-700 dark:text-gray-300'
              }`}
            >
              <PlusIcon className="h-5 w-5" />
              <span>Novo Campeonato</span>
            </Link>
          )}
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>
    </div>
  )
}

