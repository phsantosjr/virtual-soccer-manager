import { useEffect } from 'react'
import { useAuth0 } from '@auth0/auth0-react'
import { 
  ShieldCheckIcon,
  ArrowRightIcon
} from '@heroicons/react/24/outline'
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
      <div className="min-h-screen flex items-center justify-center bg-gray-900">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex">
      {/* Painel Esquerdo - Background Escuro */}
      <div className="hidden lg:flex lg:w-1/2 bg-gray-900 relative overflow-hidden">
        {/* Placeholder para imagem de background */}
        <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-gray-800 to-gray-900">
          <div className="text-center text-gray-500 p-8">
            <p className="text-lg mb-2">Background Image</p>
            <p className="text-sm">A imagem será adicionada aqui</p>
          </div>
        </div>
        
        {/* Conteúdo sobreposto */}
        <div className="relative z-10 flex flex-col justify-between p-12 text-white h-full">
          <div>
            {/* Logo */}
            <div className="flex items-center mb-12">
              <div className="flex items-center space-x-1 mr-2">
                <ArrowRightIcon className="h-5 w-5" />
                <ArrowRightIcon className="h-5 w-5" />
                <ArrowRightIcon className="h-5 w-5" />
              </div>
              <span className="text-xl font-semibold">VIRTUAL SOCCER MANAGER</span>
            </div>
            
            {/* Título Principal */}
            <h1 className="text-4xl font-bold mb-6 leading-tight">
              Você está entrando no melhor gerenciador de futebol virtual
            </h1>
            
            {/* Subtítulo */}
            <p className="text-lg text-gray-300 leading-relaxed">
              Se surpreenda com o poder de nossa ferramenta e a qualidade de nossos serviços
            </p>
          </div>
          
          {/* Copyright */}
          <div className="text-sm text-gray-400">
            Copyright © 2025 Virtual Soccer Manager
          </div>
        </div>
      </div>

      {/* Painel Direito - Formulário de Login */}
      <div className="w-full lg:w-1/2 flex items-center justify-center bg-white p-8">
        <div className="w-full max-w-md">
          {/* Header do Formulário */}
          <div className="mb-8">
            <div className="flex items-center mb-4">
              <div className="bg-blue-600 p-2 rounded-lg mr-3">
                <ShieldCheckIcon className="h-6 w-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900 dark:text-white">Virtual Soccer Manager</h2>
            </div>
            <p className="text-gray-600 dark:text-white/80 text-sm">
              Faça login usando sua conta do Google de forma segura
            </p>
          </div>

          {/* Botão de Login */}
          <div className="mt-8">
            <button
              onClick={handleLogin}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              Entrar com conta do Google
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

