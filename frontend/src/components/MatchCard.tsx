import { useState } from 'react'
import { Match } from '@/lib/api'
import SubmitResultModal from './SubmitResultModal'
import { useUserParticipant } from '@/hooks/useUserParticipant'

interface MatchCardProps {
  match: Match
  championshipId: string
  canManage: boolean
}

export default function MatchCard({ match, championshipId, canManage }: MatchCardProps) {
  const [showModal, setShowModal] = useState(false)
  const userParticipantId = useUserParticipant(championshipId)
  const isFinished = match.status === 'FINISHED'
  const hasResult = match.score_home !== null && match.score_away !== null
  
  // Check if teams belong to the user
  const isHomeUserTeam = userParticipantId === match.home_participant
  const isAwayUserTeam = userParticipantId === match.away_participant

  return (
    <>
      <div
        className={`card min-w-[280px] cursor-pointer transition-all ${
          isFinished
            ? 'bg-green-50 dark:bg-green-900/20 border-2 border-green-500'
            : isHomeUserTeam || isAwayUserTeam
            ? 'border-green-500 dark:border-green-400 bg-green-50 dark:bg-green-900/20'
            : 'hover:shadow-lg'
        }`}
        onClick={() => canManage && !isFinished && setShowModal(true)}
      >
        <div className="text-center mb-2">
          <span className="text-xs text-gray-500 dark:text-gray-400">
            Partida {match.match_number}
          </span>
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex-1 text-right">
              <p className={`font-medium ${
                isHomeUserTeam 
                  ? 'text-green-600 dark:text-green-400' 
                  : 'text-gray-900 dark:text-white'
              }`}>
                {match.home_participant_name || match.home_participant || 'TBD'}
              </p>
            </div>
            {hasResult && (
              <div className="px-4 flex flex-col items-end">
                <span className={`text-2xl font-bold ${
                  isHomeUserTeam 
                    ? 'text-green-600 dark:text-green-400' 
                    : 'text-gray-900 dark:text-white'
                }`}>
                  {match.score_home}
                </span>
                {match.penalty_score_home !== null && match.penalty_score_away !== null && (
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    ({match.penalty_score_home}p)
                  </span>
                )}
              </div>
            )}
          </div>
          <div className="border-t border-gray-200 dark:border-gray-700"></div>
          <div className="flex items-center justify-between">
            <div className="flex-1 text-left">
              <p className={`font-medium ${
                isAwayUserTeam 
                  ? 'text-green-600 dark:text-green-400' 
                  : 'text-gray-900 dark:text-white'
              }`}>
                {match.away_participant_name || match.away_participant || 'TBD'}
              </p>
            </div>
            {hasResult && (
              <div className="px-4 flex flex-col items-end">
                <span className={`text-2xl font-bold ${
                  isAwayUserTeam 
                    ? 'text-green-600 dark:text-green-400' 
                    : 'text-gray-900 dark:text-white'
                }`}>
                  {match.score_away}
                </span>
                {match.penalty_score_home !== null && match.penalty_score_away !== null && (
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    ({match.penalty_score_away}p)
                  </span>
                )}
              </div>
            )}
          </div>
        </div>
        {isFinished && (
          <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
            <span className="text-xs text-green-600 dark:text-green-400 font-medium">
              Finalizada
            </span>
          </div>
        )}
        {canManage && !isFinished && (
          <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
            <button className="w-full btn-primary text-sm py-1.5">
              Lançar Placar
            </button>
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

