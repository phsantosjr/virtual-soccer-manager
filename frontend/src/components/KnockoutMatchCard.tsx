import { useState } from 'react'
import { Match } from '@/lib/api'
import SubmitResultModal from './SubmitResultModal'
import { useUserParticipant } from '@/hooks/useUserParticipant'
import { PencilSquareIcon } from '@heroicons/react/24/outline'

interface KnockoutMatchCardProps {
  match: Match
  championshipId: string
  canManage: boolean
}

export default function KnockoutMatchCard({ 
  match, 
  championshipId, 
  canManage 
}: KnockoutMatchCardProps) {
  const [showModal, setShowModal] = useState(false)
  const userParticipantId = useUserParticipant(championshipId)
  const isFinished = match.status === 'FINISHED'
  const hasResult = match.score_home !== null && match.score_away !== null
  
  // Check if teams belong to the user
  const isHomeUserTeam = userParticipantId !== null && 
                         match.home_participant !== null && 
                         String(userParticipantId) === String(match.home_participant)
  const isAwayUserTeam = userParticipantId !== null && 
                         match.away_participant !== null && 
                         String(userParticipantId) === String(match.away_participant)

  // Get participant names (team_name from Player) - main display
  const homeParticipantName = match.home_participant_name || 'TBD'
  const awayParticipantName = match.away_participant_name || 'TBD'

  // Get team names (TeamFC25.name) - secondary display
  const homeTeamName = match.home_team_name || ''
  const awayTeamName = match.away_team_name || ''

  // Get team crests
  const homeTeamCrest = match.home_team_crest
  const awayTeamCrest = match.away_team_crest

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

  return (
    <>
      <div className={`bg-white dark:bg-gray-800 border rounded-xl p-5 min-w-[320px] transition-all ${
        (isHomeUserTeam || isAwayUserTeam)
          ? 'border-green-500 dark:border-green-400 bg-green-50 dark:bg-green-900/20' 
          : 'border-gray-200 dark:border-gray-700'
      }`}>
        {/* Partida label */}
        <div className="text-center mb-4">
          <span className="text-xs text-gray-500 dark:text-gray-400">
            Partida {match.match_number}
          </span>
        </div>

        {/* Match Layout: Logo - Team Info - Score - Team Info - Logo - Button */}
        <div className="space-y-3">
          {/* Home Team */}
          <div className="flex items-center justify-between gap-3">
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
            {hasResult && (
              <div className="px-2 flex-shrink-0">
                <span className={`text-xl font-bold ${
                  isHomeUserTeam 
                    ? 'text-green-600 dark:text-green-400' 
                    : 'text-gray-900 dark:text-white'
                }`}>
                  {match.score_home}
                </span>
              </div>
            )}
          </div>

          {/* Divider */}
          <div className="border-t border-gray-200 dark:border-gray-700"></div>

          {/* Away Team */}
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-3 flex-1 min-w-0">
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
              <div className="min-w-0 flex-1">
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
            </div>
            {hasResult && (
              <div className="px-2 flex-shrink-0">
                <span className={`text-xl font-bold ${
                  isAwayUserTeam 
                    ? 'text-green-600 dark:text-green-400' 
                    : 'text-gray-900 dark:text-white'
                }`}>
                  {match.score_away}
                </span>
              </div>
            )}
          </div>

          {/* Penalty scores if exists */}
          {hasResult && match.penalty_score_home !== null && match.penalty_score_away !== null && (
            <div className="text-center pt-2 border-t border-gray-200 dark:border-gray-700">
              <span className="text-xs text-gray-500 dark:text-gray-400">
                Pênaltis: {match.penalty_score_home} x {match.penalty_score_away}
              </span>
            </div>
          )}
        </div>

        {/* Action Button - Icon only */}
        {canManage && !isFinished && (
          <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700 flex justify-center">
            <button
              onClick={() => setShowModal(true)}
              className="bg-green-600 hover:bg-green-700 text-white p-2 rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
              title="Lançar Placar"
            >
              <PencilSquareIcon className="h-5 w-5" />
            </button>
          </div>
        )}

        {isFinished && (
          <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700 text-center">
            <span className="text-xs text-green-600 dark:text-green-400 font-medium">
              Finalizada
            </span>
          </div>
        )}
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
