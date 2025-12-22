import { useQuery } from '@tanstack/react-query'
import { participantsApi } from '@/lib/api'
import { useAuth } from './useAuth'

/**
 * Hook to get the current user's participant ID in a championship.
 * Returns the participant ID if the user is a participant, null otherwise.
 */
export const useUserParticipant = (championshipId: string | undefined) => {
  const { user, isAuthenticated, isLoading } = useAuth()

  const { data: userParticipantId } = useQuery({
    queryKey: ['user-participant', championshipId, user?.id],
    queryFn: async () => {
      if (!championshipId || !isAuthenticated || !user || isLoading) {
        return null
      }

      // Ensure we have user.id (from backend profile, not Auth0 user)
      // The backend profile has 'id' field, Auth0 user might not
      const userId = (user as any).id
      if (!userId || typeof userId !== 'number') {
        return null
      }

      // Get all participants of the championship
      const response = await participantsApi.list(championshipId)
      const participants = response.data

      // Find the participant that belongs to the current user
      // Ensure we compare numbers correctly (user.id is number, participant.user_id is number | null)
      const userParticipant = participants.find(
        (participant) => participant.user_id !== null && participant.user_id === userId
      )

      return userParticipant ? userParticipant.id : null
    },
    enabled: !!championshipId && isAuthenticated && !isLoading && !!user && !!(user as any).id,
    staleTime: 5 * 60 * 1000, // Cache for 5 minutes
  })

  return userParticipantId
}

