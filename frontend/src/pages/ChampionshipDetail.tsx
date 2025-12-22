import { useParams, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { championshipsApi, participantsApi, matchesApi } from '@/lib/api'
import LoadingSpinner from '@/components/LoadingSpinner'
import ParticipantsList from '@/components/ParticipantsList'
import GroupStandings from '@/components/GroupStandings'
import GroupMatches from '@/components/GroupMatches'
import KnockoutBracket from '@/components/KnockoutBracket'
import ConfirmModal from '@/components/ConfirmModal'
import { formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'
import { PencilIcon, CheckIcon, XMarkIcon } from '@heroicons/react/24/outline'

export default function ChampionshipDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showFinishModal, setShowFinishModal] = useState(false)
  const [isEditingMaxParticipants, setIsEditingMaxParticipants] = useState(false)
  const [newMaxParticipants, setNewMaxParticipants] = useState<string>('')

  const { data: championship, isLoading } = useQuery({
    queryKey: ['championship', id],
    queryFn: async () => {
      const response = await championshipsApi.get(id!)
      return response.data
    },
    enabled: !!id,
  })

  const finishMutation = useMutation({
    mutationFn: () => championshipsApi.finish(id!),
    onSuccess: () => {
      toast.success('Campeonato encerrado com sucesso!')
      queryClient.invalidateQueries({ queryKey: ['championship', id] })
      queryClient.invalidateQueries({ queryKey: ['championships'] })
      // Redirecionar para a listagem de campeonatos
      navigate('/championships')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao encerrar campeonato')
      setShowFinishModal(false)
    },
  })

  const handleFinishConfirm = () => {
    finishMutation.mutate()
  }

  const updateMaxParticipantsMutation = useMutation({
    mutationFn: (maxParticipants: number) =>
      championshipsApi.update(id!, { max_participants: maxParticipants }),
    onSuccess: () => {
      toast.success('Quantidade máxima de participantes atualizada com sucesso!')
      setIsEditingMaxParticipants(false)
      queryClient.invalidateQueries({ queryKey: ['championship', id] })
      queryClient.invalidateQueries({ queryKey: ['participants', id] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.response?.data?.max_participants?.[0] || 'Erro ao atualizar quantidade de participantes')
    },
  })

  const handleStartEditMaxParticipants = () => {
    setNewMaxParticipants(championship.max_participants.toString())
    setIsEditingMaxParticipants(true)
  }

  const handleCancelEditMaxParticipants = () => {
    setIsEditingMaxParticipants(false)
    setNewMaxParticipants('')
  }

  const handleSaveMaxParticipants = () => {
    const value = parseInt(newMaxParticipants, 10)
    if (isNaN(value) || value < 1) {
      toast.error('Por favor, insira um número válido maior que zero.')
      return
    }
    if (value <= participantsCount) {
      toast.error(`A quantidade máxima de participantes (${value}) não pode ser menor ou igual ao número de participantes já convidados (${participantsCount}).`)
      return
    }
    updateMaxParticipantsMutation.mutate(value)
  }

  const { data: participants } = useQuery({
    queryKey: ['participants', id],
    queryFn: async () => {
      const response = await participantsApi.list(id!)
      return response.data
    },
    enabled: !!id,
  })

  const { data: groups } = useQuery({
    queryKey: ['groups', id],
    queryFn: async () => {
      const response = await championshipsApi.getGroups(id!)
      return response.data
    },
    enabled: !!id,
    refetchInterval: 30000, // Poll every 30 seconds
  })

  const { data: matches } = useQuery({
    queryKey: ['matches', id],
    queryFn: async () => {
      const response = await matchesApi.list(id!)
      return response.data
    },
    enabled: !!id,
    refetchInterval: 30000, // Poll every 30 seconds
  })

  if (isLoading || !championship) {
    return <LoadingSpinner />
  }

  // RF-UI-001: Use contextual permissions (is_owner, is_moderator) from championship
  const canManage = championship.is_owner || championship.is_moderator
  const isOwner = championship.is_owner
  const isModerator = championship.is_moderator
  const isKnockout = championship.format === 'KNOCKOUT'
  const hasGroups = groups && Object.keys(groups).length > 0
  const participantsCount = participants?.length || 0
  const maxParticipants = championship.max_participants || 0
  const isParticipantsComplete = participantsCount > 0 && participantsCount >= maxParticipants
  
  // Filter matches: separate group stage and knockout matches
  const groupMatches = matches?.filter(m => m.stage === 'GROUP_STAGE') || []
  const knockoutMatches = matches?.filter(m => m.stage && m.stage !== 'GROUP_STAGE') || []
  
  // Check if all group matches are finished
  const allGroupMatchesFinished = groupMatches.length > 0 && groupMatches.every(m => m.status === 'FINISHED' || m.status === 'COMPLETED')
  
  // Only show knockout matches if all group matches are finished
  const shouldShowKnockout = knockoutMatches.length > 0 && allGroupMatchesFinished

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-black dark:text-white">
          {championship.title}
        </h1>
        <div className="mt-2 flex flex-wrap items-center gap-4 text-sm text-gray-600 dark:text-accent/80">
          <span>Status: {championship.status}</span>
          <span>•</span>
          <span>Formato: {isKnockout ? 'Mata-Mata' : 'Grupos + Mata-Mata'}</span>
          <span>•</span>
          <span className="flex items-center gap-2">
            Participantes: {participants?.length || 0} /{' '}
            {isEditingMaxParticipants ? (
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  min={participantsCount + 1}
                  value={newMaxParticipants}
                  onChange={(e) => setNewMaxParticipants(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      handleSaveMaxParticipants()
                    } else if (e.key === 'Escape') {
                      handleCancelEditMaxParticipants()
                    }
                  }}
                  className="w-20 px-2 py-1 border border-gray-300 dark:border-gray-600 rounded bg-white dark:bg-gray-800 text-black dark:text-white text-sm"
                  autoFocus
                  disabled={updateMaxParticipantsMutation.isPending}
                />
                <button
                  onClick={handleSaveMaxParticipants}
                  disabled={updateMaxParticipantsMutation.isPending}
                  className="p-1 text-green-600 dark:text-green-400 hover:text-green-700 dark:hover:text-green-300 disabled:opacity-50"
                  title="Salvar"
                >
                  <CheckIcon className="h-4 w-4" />
                </button>
                <button
                  onClick={handleCancelEditMaxParticipants}
                  disabled={updateMaxParticipantsMutation.isPending}
                  className="p-1 text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 disabled:opacity-50"
                  title="Cancelar"
                >
                  <XMarkIcon className="h-4 w-4" />
                </button>
              </div>
            ) : (
              <>
                {championship.max_participants}
                {canManage && (championship.status === 'DRAFT' || championship.status === 'REGISTRATION') && (
                  <button
                    onClick={handleStartEditMaxParticipants}
                    className="p-1 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-colors"
                    title="Editar quantidade máxima de participantes"
                  >
                    <PencilIcon className="h-4 w-4" />
                  </button>
                )}
              </>
            )}
          </span>
          <span>•</span>
          <span>Criado em: {formatDate(championship.created_at)}</span>
        </div>
      </div>

      {/* Participants Section */}
      {canManage && (
        <div className="card">
          <h2 className="text-xl font-semibold text-black dark:text-white mb-4">
            Participantes
          </h2>
          <ParticipantsList
            championshipId={id!}
            maxParticipants={championship.max_participants}
            currentCount={participants?.length || 0}
            championshipStatus={championship.status}
          />
        </div>
      )}

      {/* Groups and Standings */}
      {!isKnockout && hasGroups && (
        <div className="card">
          <h2 className="text-xl font-semibold text-black dark:text-white mb-4">
            Grupos e Classificação
          </h2>
          <GroupStandings championshipId={id!} groups={groups} />
        </div>
      )}

      {/* Group Stage Matches */}
      {!isKnockout && hasGroups && groupMatches.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-semibold text-black dark:text-white mb-4">
            Jogos da Fase de Grupos
          </h2>
          <GroupMatches
            championshipId={id!}
            matches={groupMatches}
            canManage={canManage}
          />
        </div>
      )}

      {/* Knockout Bracket */}
      {shouldShowKnockout && (
        <KnockoutBracket
          championshipId={id!}
          matches={knockoutMatches}
          canManage={canManage}
        />
      )}

      {/* Actions */}
      {canManage && (
        <div className="card">
          <h2 className="text-xl font-semibold text-black dark:text-white mb-4">
            Ações
          </h2>
          <div className="flex flex-wrap gap-4">
            {!hasGroups && !isKnockout && (championship.status === 'DRAFT' || championship.status === 'REGISTRATION') && (
              <button
                onClick={async () => {
                  try {
                    await championshipsApi.drawGroups(id!)
                    window.location.reload()
                  } catch (error) {
                    console.error('Error drawing groups:', error)
                  }
                }}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={!isParticipantsComplete}
                title={!isParticipantsComplete ? `É necessário cadastrar todos os ${maxParticipants} participantes antes de sortear os grupos. Atualmente há ${participantsCount} de ${maxParticipants} participantes.` : ''}
              >
                Sortear Grupos
              </button>
            )}
            {hasGroups && !shouldShowKnockout && allGroupMatchesFinished && championship.status !== 'FINISHED' && (
              <button
                onClick={async () => {
                  try {
                    await championshipsApi.generateKnockout(id!)
                    toast.success('Chave de mata-mata gerada com sucesso!')
                    queryClient.invalidateQueries({ queryKey: ['matches', id] })
                    queryClient.invalidateQueries({ queryKey: ['championship', id] })
                  } catch (error: any) {
                    console.error('Error generating knockout:', error)
                    toast.error(error.response?.data?.detail || 'Erro ao gerar chave de mata-mata')
                  }
                }}
                className="btn-primary"
              >
                Gerar Chave de Mata-Mata
              </button>
            )}
            {hasGroups && !allGroupMatchesFinished && groupMatches.length > 0 && (
              <p className="text-sm text-gray-500 dark:text-accent/80 italic">
                Aguarde todos os jogos da fase de grupos serem finalizados para gerar a chave de mata-mata.
              </p>
            )}
            {championship.status === 'FINISHED' && (
              <p className="text-sm text-gray-500 dark:text-accent/80 italic">
                Campeonato encerrado. Não é possível realizar ações.
              </p>
            )}
            {championship.status !== 'FINISHED' && (
              <button
                onClick={() => setShowFinishModal(true)}
                className="btn-danger"
                disabled={finishMutation.isPending}
              >
                Encerrar Campeonato
              </button>
            )}
          </div>
        </div>
      )}

      {/* Finish Confirmation Modal */}
      <ConfirmModal
        isOpen={showFinishModal}
        onClose={() => setShowFinishModal(false)}
        onConfirm={handleFinishConfirm}
        title="Encerrar Campeonato"
        message="Tem certeza que deseja encerrar este campeonato? Esta ação não pode ser desfeita."
        confirmText="Encerrar"
        cancelText="Cancelar"
        isLoading={finishMutation.isPending}
        variant="danger"
      />
    </div>
  )
}

