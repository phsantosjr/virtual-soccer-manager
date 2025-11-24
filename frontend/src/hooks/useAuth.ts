import { useAuth0 } from '@auth0/auth0-react'
import { useQuery } from '@tanstack/react-query'
import { profileApi } from '@/lib/api'

export const useAuth = () => {
  const { user, isAuthenticated, isLoading: auth0Loading, getAccessTokenSilently } = useAuth0()

  // Fetch user profile from backend to get the role
  const { data: profile, isLoading: profileLoading } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const response = await profileApi.get()
      return response.data
    },
    enabled: isAuthenticated, // Only fetch when authenticated
    staleTime: 5 * 60 * 1000, // Cache for 5 minutes
  })

  // Get role from backend profile, fallback to Auth0 if not available
  const role = profile?.role || (() => {
    if (!user) return null
    // Fallback: Extract role from Auth0 token claims
    const roles = (user as any)['https://vsm.app/roles'] || []
    return roles[0] || 'PLAYER'
  })()

  const isAdmin = role === 'ADMIN'
  const isModerator = role === 'MODERATOR' || role === 'ADMIN'
  const isPlayer = role === 'PLAYER'

  return {
    user: profile || user, // Prefer backend profile data
    isAuthenticated,
    isLoading: auth0Loading || profileLoading,
    role,
    isAdmin,
    isModerator,
    isPlayer,
    getAccessTokenSilently,
  }
}

