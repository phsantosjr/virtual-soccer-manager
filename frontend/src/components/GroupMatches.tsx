import { useState, useMemo } from 'react'
import { Match } from '@/lib/api'
import SubmitResultModal from './SubmitResultModal'
import { ChevronLeftIcon, ChevronRightIcon } from '@heroicons/react/24/outline'
import { useUserParticipant } from '@/hooks/useUserParticipant'

interface GroupMatchesProps {
  championshipId: string
  matches: Match[]
  canManage: boolean
}

export default function GroupMatches({
  championshipId,
  matches,
  canManage,
}: GroupMatchesProps) {
  // Filter only group stage matches
  const groupMatches = matches.filter(
    (match) => match.stage === 'GROUP_STAGE' && match.group_name
  )

  if (groupMatches.length === 0) {
    return (
      <p className="text-gray-600 dark:text-accent/80 text-center py-8">
        Nenhum jogo da fase de grupos encontrado.
      </p>
    )
  }

  // Get all unique rounds
  const rounds = useMemo(() => {
    const uniqueRounds = new Set<number>()
    groupMatches.forEach((match) => {
      const roundNum = parseInt(match.round, 10)
      if (!isNaN(roundNum)) {
        uniqueRounds.add(roundNum)
      }
    })
    return Array.from(uniqueRounds).sort((a, b) => a - b)
  }, [groupMatches])

  const [selectedRound, setSelectedRound] = useState<number>(rounds[0] || 1)

  // Filter matches by selected round
  const filteredMatches = useMemo(() => {
    return groupMatches.filter((match) => parseInt(match.round, 10) === selectedRound)
  }, [groupMatches, selectedRound])

  // Group matches by group_name
  const matchesByGroup: Record<string, Match[]> = {}

  filteredMatches.forEach((match) => {
    const groupName = match.group_name || 'Sem Grupo'
    if (!matchesByGroup[groupName]) {
      matchesByGroup[groupName] = []
    }
    matchesByGroup[groupName].push(match)
  })

  // Sort group names (A, B, C, etc.)
  const sortedGroupNames = Object.keys(matchesByGroup).sort()

  // Navigation functions
  const currentRoundIndex = rounds.indexOf(selectedRound)
  const hasPrevious = currentRoundIndex > 0
  const hasNext = currentRoundIndex < rounds.length - 1

  const goToPrevious = () => {
    if (hasPrevious) {
      setSelectedRound(rounds[currentRoundIndex - 1])
    }
  }

  const goToNext = () => {
    if (hasNext) {
      setSelectedRound(rounds[currentRoundIndex + 1])
    }
  }

  return (
    <div className="space-y-6">
      {/* Round Paginator */}
      <div className="flex items-center justify-center gap-4 mb-6">
        <button
          onClick={goToPrevious}
          disabled={!hasPrevious}
          className={`p-2 rounded-lg transition-colors ${
            hasPrevious
              ? 'text-green-600 hover:bg-green-50 dark:text-green-400 dark:hover:bg-green-900/20 cursor-pointer'
              : 'text-gray-300 dark:text-gray-600 cursor-not-allowed'
          }`}
        >
          <ChevronLeftIcon className="h-6 w-6" />
        </button>
        <div className="text-xl font-bold text-black dark:text-white min-w-[120px] text-center">
          {selectedRound}ª Rodada
        </div>
        <button
          onClick={goToNext}
          disabled={!hasNext}
          className={`p-2 rounded-lg transition-colors ${
            hasNext
              ? 'text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-700 cursor-pointer'
              : 'text-gray-300 dark:text-gray-600 cursor-not-allowed'
          }`}
        >
          <ChevronRightIcon className="h-6 w-6" />
        </button>
      </div>

      {/* Matches by Group */}
      {sortedGroupNames.length > 0 ? (
        sortedGroupNames.map((groupName) => {
          const groupMatches = matchesByGroup[groupName].sort((a, b) => {
            // Sort by scheduled_at if available, otherwise by match_number
            if (a.scheduled_at && b.scheduled_at) {
              return new Date(a.scheduled_at).getTime() - new Date(b.scheduled_at).getTime()
            }
            return a.match_number - b.match_number
          })

          // Group matches by date/time
          const matchesByDateTime: Record<string, Match[]> = {}
          groupMatches.forEach((match) => {
            const dateTimeKey = match.scheduled_at || match.finished_at || 'no-date'
            if (!matchesByDateTime[dateTimeKey]) {
              matchesByDateTime[dateTimeKey] = []
            }
            matchesByDateTime[dateTimeKey].push(match)
          })

          return (
            <div key={groupName} className="space-y-4">
              <h3 className="text-lg font-semibold text-black dark:text-white">
                Grupo {groupName}
              </h3>
              <div className="space-y-4">
                {Object.entries(matchesByDateTime).map(([dateTimeKey, dateMatches]) => (
                  <div key={dateTimeKey} className="space-y-2">
                    {dateTimeKey !== 'no-date' && (
                      <div className="text-xs text-gray-500 dark:text-gray-400 mb-2">
                        {formatDateTimeHeader(dateTimeKey)}
                      </div>
                    )}
                    {dateMatches.map((match) => (
                      <GroupMatchCard
                        key={match.id}
                        match={match}
                        championshipId={championshipId}
                        canManage={canManage}
                      />
                    ))}
                  </div>
                ))}
              </div>
            </div>
          )
        })
      ) : (
        <p className="text-gray-600 dark:text-accent/80 text-center py-8">
          Nenhum jogo encontrado para a rodada selecionada.
        </p>
      )}
    </div>
  )
}

// Helper function to format date/time header
function formatDateTimeHeader(dateString: string): string {
  const date = new Date(dateString)
  const dayOfWeek = new Intl.DateTimeFormat('pt-BR', { weekday: 'short' }).format(date).toUpperCase()
  const dateStr = new Intl.DateTimeFormat('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).format(date)
  const timeStr = new Intl.DateTimeFormat('pt-BR', {
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
  return `${dayOfWeek}, ${dateStr} - ${timeStr}`
}

interface GroupMatchCardProps {
  match: Match
  championshipId: string
  canManage: boolean
}

function GroupMatchCard({ match, championshipId, canManage }: GroupMatchCardProps) {
  const [showModal, setShowModal] = useState(false)
  const userParticipantId = useUserParticipant(championshipId)
  const hasResult = match.score_home !== null && match.score_away !== null

  // Check if match can be edited (not COMPLETED or CANCELED)
  // Status can be: 'SCHEDULED' | 'IN_PROGRESS' | 'FINISHED'
  // Backend maps both COMPLETED and CANCELED to FINISHED, so we check for FINISHED
  const canEdit = match.status !== 'FINISHED'

  // Get participant names (team_name from Player) - main display
  const homeParticipantName = match.home_participant_name || 'TBD'
  const awayParticipantName = match.away_participant_name || 'TBD'

  // Get team names (TeamFC25.name) - secondary display
  const homeTeamName = match.home_team_name || ''
  const awayTeamName = match.away_team_name || ''

  // Get team crests
  const homeTeamCrest = match.home_team_crest
  const awayTeamCrest = match.away_team_crest

  // Check if teams belong to the user
  // Ensure both are strings for comparison (participant IDs are UUID strings)
  const isHomeUserTeam = userParticipantId !== null && 
                         match.home_participant !== null && 
                         String(userParticipantId) === String(match.home_participant)
  const isAwayUserTeam = userParticipantId !== null && 
                         match.away_participant !== null && 
                         String(userParticipantId) === String(match.away_participant)

  // Get abbreviated names for placeholder
  const getAbbreviation = (name: string) => {
    if (!name || name === 'TBD') return 'TBD'
    const words = name.split(' ')
    if (words.length > 1) {
      return words.map((w) => w[0]).join('').toUpperCase().slice(0, 2)
    }
    return name.toUpperCase().slice(0, 2)
  }

  const homeAbbr = getAbbreviation(homeParticipantName)
  const awayAbbr = getAbbreviation(awayParticipantName)

  // Debug: Check if this is the user's team
  const isUserTeamInMatch = isHomeUserTeam || isAwayUserTeam
  
  return (
    <>
      <div className={`bg-white dark:bg-gray-800 border rounded-lg p-4 transition-all ${
        isUserTeamInMatch
          ? 'border-green-500 dark:border-green-400 bg-green-50 dark:bg-green-900/20' 
          : 'border-gray-200 dark:border-gray-700'
      }`}>
        {/* Match Layout: Logo - Team Info - Score - Team Info - Logo - Button */}
        <div className="flex items-center justify-between gap-4">
          {/* Home Team */}
          <div className="flex items-center gap-3 flex-1 min-w-0">
            {homeTeamCrest ? (
              <img
                src={homeTeamCrest}
                alt={homeParticipantName}
                className="w-10 h-10 object-contain flex-shrink-0"
              />
            ) : (
              <div className="w-10 h-10 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center flex-shrink-0">
                <span className="text-xs font-bold text-gray-600 dark:text-gray-300">
                  {homeAbbr}
                </span>
              </div>
            )}
            <div className="min-w-0 flex-1">
              <div className={`font-semibold text-sm truncate ${
                isHomeUserTeam 
                  ? 'text-green-600 dark:text-green-400' 
                  : 'text-gray-900 dark:text-white'
              }`}>
                {homeParticipantName}
              </div>
              {homeTeamName && (
                <div className={`text-xs truncate ${
                  isHomeUserTeam 
                    ? 'text-green-500 dark:text-green-400' 
                    : 'text-gray-500 dark:text-gray-400'
                }`}>
                  {homeTeamName}
                </div>
              )}
            </div>
          </div>

          {/* Score */}
          <div className="flex flex-col items-center gap-1 flex-shrink-0">
            {hasResult ? (
              <>
                <div className="flex items-center gap-2">
                  <span className={`text-2xl font-bold ${
                    isHomeUserTeam 
                      ? 'text-green-600 dark:text-green-400' 
                      : 'text-gray-900 dark:text-white'
                  }`}>
                    {match.score_home}
                  </span>
                  <span className="text-gray-400 dark:text-gray-500 text-sm">x</span>
                  <span className={`text-2xl font-bold ${
                    isAwayUserTeam 
                      ? 'text-green-600 dark:text-green-400' 
                      : 'text-gray-900 dark:text-white'
                  }`}>
                    {match.score_away}
                  </span>
                </div>
                {/* Show penalties if they exist */}
                {match.penalty_score_home !== null && match.penalty_score_away !== null && (
                  <div className="flex items-center gap-1 text-xs text-gray-500 dark:text-gray-400">
                    <span className="font-semibold">({match.penalty_score_home}</span>
                    <span>p</span>
                    <span className="text-gray-400 dark:text-gray-500">x</span>
                    <span className="font-semibold">{match.penalty_score_away}p)</span>
                  </div>
                )}
              </>
            ) : (
              <span className="text-gray-400 dark:text-gray-500 text-sm">vs</span>
            )}
          </div>

          {/* Away Team */}
          <div className="flex items-center gap-3 flex-1 min-w-0 justify-end">
            <div className="min-w-0 flex-1 text-right">
              <div className={`font-semibold text-sm truncate ${
                isAwayUserTeam 
                  ? 'text-green-600 dark:text-green-400' 
                  : 'text-gray-900 dark:text-white'
              }`}>
                {awayParticipantName}
              </div>
              {awayTeamName && (
                <div className={`text-xs truncate ${
                  isAwayUserTeam 
                    ? 'text-green-500 dark:text-green-400' 
                    : 'text-gray-500 dark:text-gray-400'
                }`}>
                  {awayTeamName}
                </div>
              )}
            </div>
            {awayTeamCrest ? (
              <img
                src={awayTeamCrest}
                alt={awayParticipantName}
                className="w-10 h-10 object-contain flex-shrink-0"
              />
            ) : (
              <div className="w-10 h-10 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center flex-shrink-0">
                <span className="text-xs font-bold text-gray-600 dark:text-gray-300">
                  {awayAbbr}
                </span>
              </div>
            )}
          </div>

          {/* Action Button - smaller, on the right */}
          {canManage && canEdit && (
            <div className="flex-shrink-0 ml-2">
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  setShowModal(true)
                }}
                className="bg-green-600 hover:bg-green-700 text-white font-medium py-1.5 px-3 rounded-lg transition-colors text-xs whitespace-nowrap"
              >
                Lançar Placar
              </button>
            </div>
          )}
        </div>
      </div>

      {showModal && (
        <SubmitResultModal
          match={match}
          championshipId={championshipId}
          onClose={() => setShowModal(false)}
          onSuccess={() => setShowModal(false)}
        />
      )}
    </>
  )
}
