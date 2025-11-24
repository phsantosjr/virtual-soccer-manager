import { useEffect } from 'react'
import { useAuth0 } from '@auth0/auth0-react'
import { setTokenGetter } from '@/lib/api'

/**
 * Componente de debug para verificar autenticação
 * Este componente deve ser usado apenas em desenvolvimento
 */
export default function AuthDebug() {
  const { isAuthenticated, user, isLoading, getAccessTokenSilently, error } = useAuth0()

  useEffect(() => {
    // Configurar o token getter para o apiClient
    const setupTokenGetter = async () => {
      setTokenGetter(async () => {
        try {
          const token = await getAccessTokenSilently()
          return token
        } catch (err) {
          console.error('Erro ao obter token:', err)
          return null
        }
      })
    }

    if (isAuthenticated) {
      setupTokenGetter()
    }
  }, [isAuthenticated, getAccessTokenSilently])

  // Log de debug (apenas em desenvolvimento)
  useEffect(() => {
    if (import.meta.env.DEV) {
      console.log('🔐 Auth Debug Info:')
      console.log('  - isAuthenticated:', isAuthenticated)
      console.log('  - isLoading:', isLoading)
      console.log('  - user:', user)
      console.log('  - error:', error)
      
      if (isAuthenticated && user) {
        getAccessTokenSilently()
          .then((token) => {
            console.log('  - token (primeiros 30 chars):', token.substring(0, 30) + '...')
            console.log('  - token length:', token.length)
            
            // Decodificar token JWT (apenas para debug)
            try {
              const parts = token.split('.')
              if (parts.length === 3) {
                const header = JSON.parse(atob(parts[0]))
                const payload = JSON.parse(atob(parts[1]))
                
                console.log('  - token header:', header)
                console.log('  - token payload:', payload)
                console.log('  - roles no token:', payload['https://vsm.app/roles'] || 'Nenhuma role encontrada')
                
                // Verificar algoritmo
                if (header.alg === 'dir') {
                  console.error('  ❌ PROBLEMA: Token usa algoritmo "dir"!')
                  console.error('  📋 Solução:')
                  console.error('     1. Verifique se VITE_AUTH0_AUDIENCE está configurado no .env')
                  console.error('     2. Verifique se uma API foi criada no Auth0')
                  console.error('     3. Limpe o cache: localStorage.clear(); window.location.reload()')
                  console.error('     4. Faça logout e login novamente')
                } else if (header.alg === 'RS256') {
                  console.log('  ✅ Token usa algoritmo RS256 (correto)')
                  if (header.kid) {
                    console.log('  ✅ Token tem kid:', header.kid)
                  } else {
                    console.warn('  ⚠️ Token não tem kid')
                  }
                }
                
                // Verificar audience
                if (payload.aud) {
                  console.log('  ✅ Token tem audience:', payload.aud)
                } else {
                  console.warn('  ⚠️ Token não tem audience - configure VITE_AUTH0_AUDIENCE')
                }
              }
            } catch (e) {
              console.warn('  - não foi possível decodificar o token:', e)
            }
          })
          .catch((err) => {
            console.error('  - erro ao obter token:', err)
          })
      }
    }
  }, [isAuthenticated, user, isLoading, error, getAccessTokenSilently])

  // Não renderiza nada, apenas faz debug
  return null
}

