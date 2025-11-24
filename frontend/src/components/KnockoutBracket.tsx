import { Match } from '@/lib/api'
import MatchCard from './MatchCard'

interface KnockoutBracketProps {
  championshipId: string
  matches: Match[]
  canManage: boolean
}

export default function KnockoutBracket({
  championshipId,
  matches,
  canManage,
}: KnockoutBracketProps) {
  // Group matches by round
  const matchesByRound: Record<string, Match[]> = {}
  
  matches.forEach((match) => {
    if (!matchesByRound[match.round]) {
      matchesByRound[match.round] = []
    }
    matchesByRound[match.round].push(match)
  })

  const rounds = Object.keys(matchesByRound).sort()

  return (
    <div className="overflow-x-auto">
      <div className="flex space-x-8 min-w-max pb-4">
        {rounds.map((round) => (
          <div key={round} className="flex-shrink-0">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 text-center">
              {round}
            </h3>
            <div className="space-y-4">
              {matchesByRound[round]
                .sort((a, b) => a.match_number - b.match_number)
                .map((match) => (
                  <MatchCard
                    key={match.id}
                    match={match}
                    championshipId={championshipId}
                    canManage={canManage}
                  />
                ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

