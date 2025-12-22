import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Dialog } from '@headlessui/react'
import { XMarkIcon } from '@heroicons/react/24/outline'
import { matchesApi, Match } from '@/lib/api'
import toast from 'react-hot-toast'

interface SubmitResultModalProps {
  match: Match
  championshipId: string
  onClose: () => void
  onSuccess: () => void
}

export default function SubmitResultModal({
  match,
  championshipId,
  onSuccess,
  onClose,
}: SubmitResultModalProps) {
  const [scoreHome, setScoreHome] = useState(match.score_home?.toString() || '')
  const [scoreAway, setScoreAway] = useState(match.score_away?.toString() || '')
  const [penaltyScoreHome, setPenaltyScoreHome] = useState(match.penalty_score_home?.toString() || '')
  const [penaltyScoreAway, setPenaltyScoreAway] = useState(match.penalty_score_away?.toString() || '')
  const [isWalkover, setIsWalkover] = useState(false)
  const queryClient = useQueryClient()
  
  // Check if this is a knockout match (not group stage)
  const isKnockout = match.stage && match.stage !== 'GROUP_STAGE'

  const submitMutation = useMutation({
    mutationFn: (data: { score_home: number; score_away: number; penalty_score_home?: number | null; penalty_score_away?: number | null; is_walkover?: boolean }) => {
      console.log('Calling submitResult API', { matchId: match.id, data })
      return matchesApi.submitResult(match.id, data)
    },
    onSuccess: (response) => {
      console.log('Result submitted successfully', response)
      // Invalidate all related queries
      queryClient.invalidateQueries({ queryKey: ['matches', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['group-standings'] })
      queryClient.invalidateQueries({ queryKey: ['groups', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['championship', championshipId] })
      // Force refetch group standings for the specific group
      if (match.group_name) {
        queryClient.invalidateQueries({ 
          queryKey: ['group-standings', championshipId, match.group_name] 
        })
      }
      toast.success('Placar lançado com sucesso!')
      onSuccess()
    },
    onError: (error: any) => {
      console.error('Error submitting result', error)
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          'Erro ao lançar placar'
      toast.error(errorMessage)
    },
  })

  const updateMutation = useMutation({
    mutationFn: (data: { score_home: number; score_away: number; penalty_score_home?: number | null; penalty_score_away?: number | null; is_walkover?: boolean }) =>
      matchesApi.updateResult(match.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['matches', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['group-standings'] })
      queryClient.invalidateQueries({ queryKey: ['groups', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['championship', championshipId] })
      toast.success('Placar atualizado com sucesso!')
      onSuccess()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.response?.data?.message || 'Erro ao atualizar placar')
    },
  })

  const handleSubmit = (e?: React.MouseEvent<HTMLButtonElement>) => {
    e?.preventDefault()
    e?.stopPropagation()
    
    console.log('handleSubmit called', { scoreHome, scoreAway, matchStatus: match.status })
    
    // Validate that scores are provided (including zero)
    if (scoreHome === '' || scoreAway === '') {
      toast.error('Por favor, informe os placares de ambos os times')
      return
    }

    const home = parseInt(scoreHome, 10)
    const away = parseInt(scoreAway, 10)

    // Check if parsing was successful (not NaN)
    if (isNaN(home) || isNaN(away)) {
      toast.error('Por favor, informe números válidos para os placares')
      return
    }

    // Validate that scores are not negative
    if (home < 0 || away < 0) {
      toast.error('Os placares não podem ser negativos')
      return
    }

    // For knockout matches, check if scores are tied and penalties are needed
    const isTied = home === away
    const needsPenalties = isKnockout && isTied && !isWalkover
    
    let penaltyHome: number | null = null
    let penaltyAway: number | null = null
    
    if (needsPenalties) {
      const penaltyHomeParsed = penaltyScoreHome ? parseInt(penaltyScoreHome, 10) : null
      const penaltyAwayParsed = penaltyScoreAway ? parseInt(penaltyScoreAway, 10) : null
      
      if (penaltyHomeParsed === null || penaltyAwayParsed === null) {
        toast.error('Para partidas empatadas em mata-mata, é necessário informar os gols nos pênaltis')
        return
      }
      
      if (penaltyHomeParsed < 0 || penaltyAwayParsed < 0) {
        toast.error('Os gols nos pênaltis não podem ser negativos')
        return
      }
      
      if (penaltyHomeParsed === penaltyAwayParsed) {
        toast.error('Os pênaltis não podem estar empatados. Um time deve vencer.')
        return
      }
      
      penaltyHome = penaltyHomeParsed
      penaltyAway = penaltyAwayParsed
    } else if (penaltyScoreHome || penaltyScoreAway) {
      // If penalties are provided but not needed, clear them
      penaltyHome = null
      penaltyAway = null
    }

    console.log('Submitting result', { home, away, penaltyHome, penaltyAway, isWalkover, matchId: match.id })

    const resultData: { score_home: number; score_away: number; penalty_score_home?: number | null; penalty_score_away?: number | null; is_walkover?: boolean } = {
      score_home: home,
      score_away: away,
      is_walkover: isWalkover,
    }
    
    if (penaltyHome !== null && penaltyAway !== null) {
      resultData.penalty_score_home = penaltyHome
      resultData.penalty_score_away = penaltyAway
    }

    if (match.status === 'FINISHED') {
      updateMutation.mutate(resultData)
    } else {
      submitMutation.mutate(resultData)
    }
  }

  const isLoading = submitMutation.isPending || updateMutation.isPending

  return (
    <Dialog open={true} onClose={onClose} className="relative z-50">
      <div className="fixed inset-0 bg-black/30" aria-hidden="true" />
      <div className="fixed inset-0 flex items-center justify-center p-4">
        <Dialog.Panel 
          className="card max-w-md w-full"
          onClick={(e) => e.stopPropagation()}
        >
          <div className="flex justify-between items-center mb-6">
            <Dialog.Title className="text-2xl font-semibold text-black dark:text-white">
              {match.status === 'FINISHED' ? 'Editar Placar' : 'Lançar Placar'}
            </Dialog.Title>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
            >
              <XMarkIcon className="h-6 w-6" />
            </button>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault()
              handleSubmit()
            }}
            className="space-y-6"
          >
            <div>
              <p className="text-sm text-gray-600 dark:text-accent/80 mb-4">
                Partida {match.match_number} - {match.round}
              </p>
              <div className="space-y-4">
                {/* Home Team */}
                <div>
                  <label className="label">
                    <div>
                      {/* Nome do time do player (TeamFC25.name) - principal */}
                      <div className="font-semibold text-gray-900 dark:text-white">
                        {match.home_team_name || 'Time Casa'}
                      </div>
                      {/* Nome do player (team_name do Player) - secundário */}
                      {match.home_participant_name && (
                        <div className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                          {match.home_participant_name}
                        </div>
                      )}
                    </div>
                  </label>
                  <input
                    type="number"
                    min="0"
                    className="input text-center text-2xl font-bold"
                    value={scoreHome}
                    onChange={(e) => setScoreHome(e.target.value)}
                    disabled={isWalkover}
                  />
                </div>
                <div className="text-center text-gray-500 dark:text-accent/80 text-xl">x</div>
                {/* Away Team */}
                <div>
                  <label className="label">
                    <div>
                      {/* Nome do time do player (TeamFC25.name) - principal */}
                      <div className="font-semibold text-gray-900 dark:text-white">
                        {match.away_team_name || 'Time Visitante'}
                      </div>
                      {/* Nome do player (team_name do Player) - secundário */}
                      {match.away_participant_name && (
                        <div className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                          {match.away_participant_name}
                        </div>
                      )}
                    </div>
                  </label>
                  <input
                    type="number"
                    min="0"
                    className="input text-center text-2xl font-bold"
                    value={scoreAway}
                    onChange={(e) => setScoreAway(e.target.value)}
                    disabled={isWalkover}
                  />
                </div>
              </div>
              
              {/* Penalties section - only for knockout matches when scores are tied */}
              {isKnockout && !isWalkover && (
                <div className="mt-6 pt-6 border-t border-gray-200 dark:border-gray-700">
                  <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-4">
                    Pênaltis (apenas se empatar)
                  </p>
                  <div className="space-y-4">
                    <div>
                      <label className="label text-sm">
                        <div className="font-semibold text-gray-900 dark:text-white">
                          {match.home_team_name || 'Time Casa'}
                        </div>
                      </label>
                      <input
                        type="number"
                        min="0"
                        className="input text-center text-xl font-bold"
                        value={penaltyScoreHome}
                        onChange={(e) => setPenaltyScoreHome(e.target.value)}
                        placeholder="0"
                      />
                    </div>
                    <div className="text-center text-gray-500 dark:text-accent/80 text-lg">x</div>
                    <div>
                      <label className="label text-sm">
                        <div className="font-semibold text-gray-900 dark:text-white">
                          {match.away_team_name || 'Time Visitante'}
                        </div>
                      </label>
                      <input
                        type="number"
                        min="0"
                        className="input text-center text-xl font-bold"
                        value={penaltyScoreAway}
                        onChange={(e) => setPenaltyScoreAway(e.target.value)}
                        placeholder="0"
                      />
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="walkover"
                checked={isWalkover}
                onChange={(e) => setIsWalkover(e.target.checked)}
                className="w-4 h-4 text-accent rounded focus:ring-accent"
              />
              <label htmlFor="walkover" className="text-sm text-gray-700 dark:text-white">
                W.O. (Walkover)
              </label>
            </div>

            <div className="flex justify-end space-x-4">
              <button 
                type="button"
                onClick={onClose} 
                className="btn-secondary" 
                disabled={isLoading}
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={isLoading}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? 'Salvando...' : match.status === 'FINISHED' ? 'Atualizar' : 'Lançar'}
              </button>
            </div>
          </form>
        </Dialog.Panel>
      </div>
    </Dialog>
  )
}

