import React from 'react'
import ReactDOM from 'react-dom/client'
import { Auth0Provider } from '@auth0/auth0-react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Toaster } from 'react-hot-toast'
import App from './App'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
})

const auth0Domain = import.meta.env.VITE_AUTH0_DOMAIN || ''
const auth0ClientId = import.meta.env.VITE_AUTH0_CLIENT_ID || ''
const auth0Audience = import.meta.env.VITE_AUTH0_AUDIENCE || ''

// Validação das variáveis de ambiente
if (!auth0Domain || !auth0ClientId) {
  console.error('❌ Variáveis de ambiente do Auth0 não configuradas!')
  console.error('VITE_AUTH0_DOMAIN:', auth0Domain || 'NÃO DEFINIDO')
  console.error('VITE_AUTH0_CLIENT_ID:', auth0ClientId || 'NÃO DEFINIDO')
}

// Aviso sobre audience
if (!auth0Audience) {
  console.warn('⚠️ VITE_AUTH0_AUDIENCE não está configurado!')
  console.warn('   Isso fará o Auth0 retornar tokens com algoritmo "dir" (não suportado).')
  console.warn('   Para corrigir:')
  console.warn('   1. Crie uma API no Auth0 Dashboard')
  console.warn('   2. Configure VITE_AUTH0_AUDIENCE com o identifier da API')
  console.warn('   3. Reinicie o servidor e limpe o cache')
} else {
  console.log('✅ VITE_AUTH0_AUDIENCE configurado:', auth0Audience)
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Auth0Provider
      domain={auth0Domain}
      clientId={auth0ClientId}
      authorizationParams={{
        ...(auth0Audience && { audience: auth0Audience }),
        redirect_uri: window.location.origin,
        scope: 'openid profile email',
      }}
      cacheLocation="localstorage"
      useRefreshTokens={true}
      useRefreshTokensFallback={false}
    >
      <QueryClientProvider client={queryClient}>
        <App />
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: 'var(--toast-bg)',
              color: 'var(--toast-color)',
            },
          }}
        />
      </QueryClientProvider>
    </Auth0Provider>
  </React.StrictMode>,
)

