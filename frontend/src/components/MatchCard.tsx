import { useState } from 'react'
import { Match } from '@/lib/api'
import SubmitResultModal from './SubmitResultModal'

interface MatchCardProps {
  match: Match
  championshipId: string
  canManage: boolean
}

export default function MatchCard({ match, championshipId, canManage }: MatchCardProps) {
  const [showModal, setShowModal] = useState(false)
  const isFinished = match.status === 'FINISHED'
  const hasResult = match.score_home !== null && match.score_away !== null

  return (
    <>
      <div
        className={`card min-w-[280px] cursor-pointer transition-all ${
          isFinished
            ? 'bg-green-50 dark:bg-green-900/20 border-2 border-green-500'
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
              <p className="font-medium text-gray-900 dark:text-white">
                {match.home_participant || 'TBD'}
              </p>
            </div>
            {hasResult && (
              <div className="px-4 text-2xl font-bold text-gray-900 dark:text-white">
                {match.score_home}
              </div>
            )}
          </div>
          <div className="border-t border-gray-200 dark:border-gray-700"></div>
          <div className="flex items-center justify-between">
            <div className="flex-1 text-left">
              <p className="font-medium text-gray-900 dark:text-white">
                {match.away_participant || 'TBD'}
              </p>
            </div>
            {hasResult && (
              <div className="px-4 text-2xl font-bold text-gray-900 dark:text-white">
                {match.score_away}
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

