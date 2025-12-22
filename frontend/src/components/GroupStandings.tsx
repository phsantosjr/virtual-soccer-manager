import { useQuery } from '@tanstack/react-query'
import { championshipsApi, GroupStanding } from '@/lib/api'
import LoadingSpinner from './LoadingSpinner'
import { useUserParticipant } from '@/hooks/useUserParticipant'

interface GroupStandingsProps {
  championshipId: string
  groups: any
}

export default function GroupStandings({ championshipId, groups }: GroupStandingsProps) {
  const groupNames = groups ? Object.keys(groups) : []

  return (
    <div className="space-y-6">
      {groupNames.length > 0 ? (
        groupNames.map((groupName) => (
          <GroupTable
            key={groupName}
            championshipId={championshipId}
            groupName={groupName}
          />
        ))
      ) : (
        <p className="text-gray-600 dark:text-accent/80 text-center py-8">
          Nenhum grupo criado ainda.
        </p>
      )}
    </div>
  )
}

function GroupTable({ championshipId, groupName }: { championshipId: string; groupName: string }) {
  const userParticipantId = useUserParticipant(championshipId)
  const { data: standings, isLoading } = useQuery({
    queryKey: ['group-standings', championshipId, groupName],
    queryFn: async () => {
      const response = await championshipsApi.getGroupStandings(championshipId, groupName)
      return response.data
    },
    refetchInterval: 30000, // Poll every 30 seconds
  })

  if (isLoading) {
    return <LoadingSpinner />
  }

  if (!standings || standings.length === 0) {
    return null
  }

  // Sort by points, goal difference, goals for
  const sortedStandings = [...standings].sort((a, b) => {
    if (b.points !== a.points) return b.points - a.points
    if (b.goal_difference !== a.goal_difference) return b.goal_difference - a.goal_difference
    return b.goals_for - a.goals_for
  })

  return (
    <div className="overflow-x-auto">
      <h3 className="text-lg font-semibold text-black dark:text-white mb-4">
        Grupo {groupName}
      </h3>
      <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
        <thead className="bg-gray-50 dark:bg-gray-800">
          <tr>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              Pos
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              Time
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider bg-accent/30 dark:bg-accent/30">
              Pts
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider bg-accent/20 dark:bg-accent/20">
              SG
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider bg-accent/20 dark:bg-accent/20">
              GP
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              J
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              V
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              E
            </th>
            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
              D
            </th>
          </tr>
        </thead>
        <tbody className="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
          {sortedStandings.map((standing, index) => {
            // Ensure both are strings for comparison (participant_id is UUID string)
            const isUserTeam = userParticipantId !== null && 
                              standing.participant_id !== null && 
                              String(userParticipantId) === String(standing.participant_id)
            
            return (
              <tr 
                key={standing.participant_id} 
                className={`hover:bg-gray-50 dark:hover:bg-gray-700 ${isUserTeam ? 'bg-green-50 dark:bg-green-900/20' : ''}`}
              >
                <td className={`px-4 py-3 whitespace-nowrap text-sm font-medium ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {index + 1}
                </td>
                <td className="px-4 py-3 whitespace-nowrap">
                  <div className="flex items-center space-x-3">
                    {standing.team_crest_url && (
                      <img
                        src={standing.team_crest_url}
                        alt={standing.team_name}
                        className="w-8 h-8 object-contain"
                      />
                    )}
                    {standing.player_avatar_url && (
                      <img
                        src={standing.player_avatar_url}
                        alt={standing.player_name}
                        className="w-6 h-6 rounded-full"
                      />
                    )}
                    <div>
                      <div className={`text-sm font-semibold ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                        {standing.player_name}
                      </div>
                      <div className={`text-xs ${isUserTeam ? 'text-green-500 dark:text-green-400' : 'text-gray-500 dark:text-accent/80'}`}>
                        {standing.team_name}
                      </div>
                    </div>
                  </div>
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm font-semibold bg-accent/30 dark:bg-accent/30 ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.points}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm bg-accent/20 dark:bg-accent/20 ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.goal_difference > 0 ? '+' : ''}
                  {standing.goal_difference}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm bg-accent/20 dark:bg-accent/20 ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.goals_for}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.matches_played}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.wins}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.draws}
                </td>
                <td className={`px-4 py-3 whitespace-nowrap text-center text-sm ${isUserTeam ? 'text-green-600 dark:text-green-400' : 'text-black dark:text-white'}`}>
                  {standing.losses}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

