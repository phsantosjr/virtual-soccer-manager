import { useEffect } from 'react'
import { useAuth0 } from '@auth0/auth0-react'
import { TrophyIcon } from '@heroicons/react/24/outline'
import { initTheme } from '@/lib/theme'
import toast from 'react-hot-toast'

export default function Login() {
  const { loginWithRedirect, isLoading, error } = useAuth0()

  useEffect(() => {
    initTheme()
  }, [])

  useEffect(() => {
    if (error) {
      console.error('Auth0 Error:', error)
      toast.error(`Erro de autenticação: ${error.message || 'Erro desconhecido'}`)
    }
  }, [error])

  const handleLogin = async () => {
    try {
      console.log('🔐 Iniciando login com Auth0...')
      console.log('Domain:', import.meta.env.VITE_AUTH0_DOMAIN)
      console.log('Client ID:', import.meta.env.VITE_AUTH0_CLIENT_ID)
      console.log('Audience:', import.meta.env.VITE_AUTH0_AUDIENCE || '(vazio)')
      
      await loginWithRedirect({
        authorizationParams: {
          screen_hint: 'signup',
        },
      })
    } catch (err: any) {
      console.error('❌ Login error:', err)
      toast.error(`Erro ao fazer login: ${err.message || 'Erro desconhecido'}`)
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100 dark:from-gray-900 dark:to-gray-800 px-4">
      <div className="max-w-md w-full">
        <div className="card text-center">
          <div className="flex justify-center mb-6">
            <div className="bg-primary-100 dark:bg-primary-900 p-4 rounded-full">
              <TrophyIcon className="h-12 w-12 text-primary-600 dark:text-primary-400" />
            </div>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Virtual Soccer Manager
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mb-8">
            Gerencie seus campeonatos de futebol virtual
          </p>
          <button onClick={handleLogin} className="btn-primary w-full">
            Entrar com Google
          </button>
        </div>
      </div>
    </div>
  )
}

