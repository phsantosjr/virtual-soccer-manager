import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { participantsApi, championshipsApi, AvailableTeam } from '@/lib/api'
import toast from 'react-hot-toast'
import LoadingSpinner from './LoadingSpinner'
import AddParticipantModal from './AddParticipantModal'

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
  const queryClient = useQueryClient()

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
      queryClient.invalidateQueries({ queryKey: ['participants', championshipId] })
      toast.success('Participante removido com sucesso!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao remover participante')
    },
  })

  if (isLoading) {
    return <LoadingSpinner />
  }

  const progress = ((participants?.length || 0) / maxParticipants) * 100

  return (
    <div className="space-y-4">
      {/* Progress Bar */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
            Inscrições: {participants?.length || 0} de {maxParticipants}
          </span>
          <span className="text-sm text-gray-500 dark:text-gray-400">
            {Math.round(progress)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
          <div
            className="bg-primary-600 h-2 rounded-full transition-all duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Add Participant Button */}
      {currentCount < maxParticipants && championshipStatus !== 'FINISHED' && (
        <button
          onClick={() => setShowAddModal(true)}
          className="btn-primary"
        >
          Adicionar Participante
        </button>
      )}
      {championshipStatus === 'FINISHED' && (
        <p className="text-sm text-gray-500 dark:text-gray-400 italic">
          Campeonato encerrado. Não é possível adicionar participantes.
        </p>
      )}

      {/* Participants List */}
      {participants && participants.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {participants.map((participant) => (
            <div
              key={participant.id}
              className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900 dark:text-white">
                    Rank: {participant.rank_level}
                  </p>
                  {participant.group_name && (
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      Grupo: {participant.group_name}
                    </p>
                  )}
                </div>
                {championshipStatus !== 'FINISHED' && (
                  <button
                    onClick={() => {
                      if (confirm('Tem certeza que deseja remover este participante?')) {
                        deleteMutation.mutate(participant.id)
                      }
                    }}
                    className="text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300"
                  >
                    Remover
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-gray-600 dark:text-gray-400 text-center py-8">
          Nenhum participante inscrito ainda.
        </p>
      )}

      {/* Add Participant Modal */}
      {showAddModal && (
        <AddParticipantModal
          championshipId={championshipId}
          onClose={() => setShowAddModal(false)}
          onSuccess={() => {
            setShowAddModal(false)
            queryClient.invalidateQueries({ queryKey: ['participants', championshipId] })
          }}
        />
      )}
    </div>
  )
}

