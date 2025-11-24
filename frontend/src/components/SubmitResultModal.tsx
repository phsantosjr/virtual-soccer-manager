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
  const [isWalkover, setIsWalkover] = useState(false)
  const queryClient = useQueryClient()

  const submitMutation = useMutation({
    mutationFn: (data: { score_home: number; score_away: number; is_walkover?: boolean }) =>
      matchesApi.submitResult(match.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['matches', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['group-standings', championshipId] })
      toast.success('Placar lançado com sucesso!')
      onSuccess()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao lançar placar')
    },
  })

  const updateMutation = useMutation({
    mutationFn: (data: { score_home: number; score_away: number; is_walkover?: boolean }) =>
      matchesApi.updateResult(match.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['matches', championshipId] })
      queryClient.invalidateQueries({ queryKey: ['group-standings', championshipId] })
      toast.success('Placar atualizado com sucesso!')
      onSuccess()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao atualizar placar')
    },
  })

  const handleSubmit = () => {
    const home = parseInt(scoreHome) || 0
    const away = parseInt(scoreAway) || 0

    if (home < 0 || away < 0) {
      toast.error('Os placares não podem ser negativos')
      return
    }

    if (match.status === 'FINISHED') {
      updateMutation.mutate({
        score_home: home,
        score_away: away,
        is_walkover,
      })
    } else {
      submitMutation.mutate({
        score_home: home,
        score_away: away,
        is_walkover,
      })
    }
  }

  const isLoading = submitMutation.isPending || updateMutation.isPending

  return (
    <Dialog open={true} onClose={onClose} className="relative z-50">
      <div className="fixed inset-0 bg-black/30" aria-hidden="true" />
      <div className="fixed inset-0 flex items-center justify-center p-4">
        <Dialog.Panel className="card max-w-md w-full">
          <div className="flex justify-between items-center mb-6">
            <Dialog.Title className="text-2xl font-semibold text-gray-900 dark:text-white">
              {match.status === 'FINISHED' ? 'Editar Placar' : 'Lançar Placar'}
            </Dialog.Title>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
            >
              <XMarkIcon className="h-6 w-6" />
            </button>
          </div>

          <div className="space-y-6">
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                Partida {match.match_number} - {match.round}
              </p>
              <div className="space-y-4">
                <div>
                  <label className="label">{match.home_participant || 'Time Casa'}</label>
                  <input
                    type="number"
                    min="0"
                    className="input text-center text-2xl font-bold"
                    value={scoreHome}
                    onChange={(e) => setScoreHome(e.target.value)}
                    disabled={isWalkover}
                  />
                </div>
                <div className="text-center text-gray-500 dark:text-gray-400">x</div>
                <div>
                  <label className="label">{match.away_participant || 'Time Visitante'}</label>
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
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="walkover"
                checked={isWalkover}
                onChange={(e) => setIsWalkover(e.target.checked)}
                className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
              />
              <label htmlFor="walkover" className="text-sm text-gray-700 dark:text-gray-300">
                W.O. (Walkover)
              </label>
            </div>

            <div className="flex justify-end space-x-4">
              <button onClick={onClose} className="btn-secondary" disabled={isLoading}>
                Cancelar
              </button>
              <button
                onClick={handleSubmit}
                disabled={isLoading}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? 'Salvando...' : match.status === 'FINISHED' ? 'Atualizar' : 'Lançar'}
              </button>
            </div>
          </div>
        </Dialog.Panel>
      </div>
    </Dialog>
  )
}

