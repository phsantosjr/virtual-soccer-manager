import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { participantsApi, championshipsApi, AvailableTeam } from '@/lib/api'
import toast from 'react-hot-toast'
import LoadingSpinner from './LoadingSpinner'
import AddParticipantModal from './AddParticipantModal'
import { CheckIcon, XMarkIcon } from '@heroicons/react/24/outline'
import { useUserParticipant } from '@/hooks/useUserParticipant'

interface ParticipantsListProps {
  championshipId: string
  maxParticipants: number
  currentCount: number
  championshipStatus?: string
}

export default function ParticipantsList({
  championshipId,
  maxParticipants,
  currentCount,
  championshipStatus,
}: ParticipantsListProps) {
  const [showAddModal, setShowAddModal] = useState(false)
  const [confirmingParticipantId, setConfirmingParticipantId] = useState<string | null>(null)
  const queryClient = useQueryClient()
  const userParticipantId = useUserParticipant(championshipId)

  const { data: participants, isLoading } = useQuery({
    queryKey: ['participants', championshipId],
    queryFn: async () => {
      const response = await participantsApi.list(championshipId)
      return response.data
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (participantId: string) =>
      participantsApi.delete(championshipId, participantId),
    onSuccess: () => {
      setConfirmingParticipantId(null)
      queryClient.invalidateQueries({ queryKey: ['participants', championshipId] })
      toast.success('Participante removido com sucesso!')
    },
    onError: (error: any) => {
      setConfirmingParticipantId(null)
      toast.error(error.response?.data?.detail || 'Erro ao remover participante')
    },
  })

  const handleRemoveClick = (participantId: string) => {
    setConfirmingParticipantId(participantId)
  }

  const handleConfirmRemove = (participantId: string) => {
    deleteMutation.mutate(participantId)
  }

  const handleCancelRemove = () => {
    setConfirmingParticipantId(null)
  }

  if (isLoading) {
    return <LoadingSpinner />
  }

  const participantsCount = participants?.length || 0
  const maxParticipantsNum = Number(maxParticipants) || 0
  const progress = maxParticipantsNum > 0 
    ? Math.min(100, Math.max(0, (participantsCount / maxParticipantsNum) * 100))
    : 0

  return (
    <div className="space-y-4">
      {/* Progress Bar */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700 dark:text-white">
            Inscrições: {participantsCount} de {maxParticipantsNum}
          </span>
          <span className="text-sm text-gray-500 dark:text-accent/80">
            {Math.round(progress)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden">
          <div
            className="h-2 rounded-full transition-all duration-300"
            style={{ 
              width: `${progress}%`,
              backgroundColor: 'rgb(0, 128, 0)',
              minWidth: progress > 0 ? '2px' : '0px'
            }}
          />
        </div>
      </div>

      {/* Add Participant Button */}
      {currentCount < maxParticipantsNum && championshipStatus !== 'FINISHED' && championshipStatus !== 'IN_PROGRESS' && (
        <button
          onClick={() => setShowAddModal(true)}
          className="btn-primary"
        >
          Adicionar Participante
        </button>
      )}
      {championshipStatus === 'FINISHED' && (
        <p className="text-sm text-gray-500 dark:text-accent/80 italic">
          Campeonato encerrado. Não é possível adicionar participantes.
        </p>
      )}
      {championshipStatus === 'IN_PROGRESS' && (
        <p className="text-sm text-gray-500 dark:text-accent/80 italic">
          Campeonato em andamento. Não é possível adicionar ou remover participantes.
        </p>
      )}

      {/* Participants List */}
      {participants && participants.length > 0 ? (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
            <thead className="bg-gray-50 dark:bg-gray-800">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                  Nome
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                  Nome do Time
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                  Time Escolhido
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                  Rank
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                  Data de Convite
                </th>
                {championshipStatus !== 'FINISHED' && championshipStatus !== 'IN_PROGRESS' && (
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-accent/80 uppercase tracking-wider">
                    Ações
                  </th>
                )}
              </tr>
            </thead>
            <tbody className="bg-white dark:bg-gray-700 divide-y divide-gray-200 dark:divide-gray-600">
              {participants.map((participant) => {
                const isUserParticipant = userParticipantId === participant.id
                return (
                  <tr 
                    key={participant.id} 
                    className={`hover:bg-gray-50 dark:hover:bg-gray-600 ${
                      isUserParticipant ? 'bg-green-50 dark:bg-green-900/20' : ''
                    }`}
                  >
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                      isUserParticipant 
                        ? 'text-green-600 dark:text-green-400' 
                        : 'text-black dark:text-white'
                    }`}>
                      {participant.first_name || '-'}
                    </td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                      isUserParticipant 
                        ? 'text-green-600 dark:text-green-400' 
                        : 'text-black dark:text-white'
                    }`}>
                      {participant.team_name || '-'}
                    </td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                      isUserParticipant 
                        ? 'text-green-600 dark:text-green-400' 
                        : 'text-black dark:text-white'
                    }`}>
                      {participant.team_selected_name || '-'}
                    </td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                      isUserParticipant 
                        ? 'text-green-600 dark:text-green-400' 
                        : 'text-black dark:text-white'
                    }`}>
                      {participant.rank_level}
                    </td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                      isUserParticipant 
                        ? 'text-green-500 dark:text-green-400' 
                        : 'text-gray-600 dark:text-accent/80'
                    }`}>
                      {new Date(participant.created_at).toLocaleDateString('pt-BR')}
                    </td>
                  {championshipStatus !== 'FINISHED' && championshipStatus !== 'IN_PROGRESS' && (
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      {confirmingParticipantId === participant.id ? (
                        <div className="flex items-center gap-2">
                          <button
                            onClick={() => handleConfirmRemove(participant.id)}
                            disabled={deleteMutation.isPending}
                            className="p-1.5 rounded-md bg-green-500 hover:bg-green-600 text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                            title="Confirmar remoção"
                          >
                            <CheckIcon className="h-5 w-5" />
                          </button>
                          <button
                            onClick={handleCancelRemove}
                            disabled={deleteMutation.isPending}
                            className="p-1.5 rounded-md bg-red-500 hover:bg-red-600 text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                            title="Cancelar"
                          >
                            <XMarkIcon className="h-5 w-5" />
                          </button>
                        </div>
                      ) : (
                        <button
                          onClick={() => handleRemoveClick(participant.id)}
                          className="text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300"
                        >
                          Remover
                        </button>
                      )}
                    </td>
                  )}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="text-gray-600 dark:text-accent/80 text-center py-8">
          Nenhum participante inscrito ainda.
        </p>
      )}

      {/* Add Participant Modal */}
      {showAddModal && (
        <AddParticipantModal
          championshipId={championshipId}
          onClose={() => {
            setShowAddModal(false)
          }}
          onSuccess={() => {
            setShowAddModal(false)
            // Invalidate participants list to refresh
            queryClient.invalidateQueries({ queryKey: ['participants', championshipId] })
            // Also invalidate available teams since one was selected
            queryClient.invalidateQueries({ queryKey: ['available-teams', championshipId] })
          }}
        />
      )}
    </div>
  )
}

