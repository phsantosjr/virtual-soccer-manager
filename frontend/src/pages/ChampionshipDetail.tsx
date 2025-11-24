import { useParams, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useAuth } from '@/hooks/useAuth'
import { championshipsApi, participantsApi, matchesApi } from '@/lib/api'
import LoadingSpinner from '@/components/LoadingSpinner'
import ParticipantsList from '@/components/ParticipantsList'
import GroupStandings from '@/components/GroupStandings'
import KnockoutBracket from '@/components/KnockoutBracket'
import ConfirmModal from '@/components/ConfirmModal'
import { formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'

export default function ChampionshipDetail() {
  const { id } = useParams<{ id: string }>()
  const { isAdmin, isModerator } = useAuth()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showFinishModal, setShowFinishModal] = useState(false)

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

  const canManage = isAdmin || isModerator
  const isKnockout = championship.format === 'KNOCKOUT'
  const hasGroups = groups && Object.keys(groups).length > 0

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          {championship.title}
        </h1>
        <div className="mt-2 flex flex-wrap items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
          <span>Status: {championship.status}</span>
          <span>•</span>
          <span>Formato: {isKnockout ? 'Mata-Mata' : 'Grupos + Mata-Mata'}</span>
          <span>•</span>
          <span>Participantes: {participants?.length || 0} / {championship.max_participants}</span>
          <span>•</span>
          <span>Criado em: {formatDate(championship.created_at)}</span>
        </div>
      </div>

      {/* Participants Section */}
      {canManage && (
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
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
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Grupos e Classificação
          </h2>
          <GroupStandings championshipId={id!} groups={groups} />
        </div>
      )}

      {/* Knockout Bracket */}
      {matches && matches.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Chave de Mata-Mata
          </h2>
          <KnockoutBracket
            championshipId={id!}
            matches={matches}
            canManage={canManage}
          />
        </div>
      )}

      {/* Actions */}
      {canManage && (
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Ações
          </h2>
          <div className="flex flex-wrap gap-4">
            {!hasGroups && !isKnockout && championship.status !== 'FINISHED' && (
              <button
                onClick={async () => {
                  try {
                    await championshipsApi.drawGroups(id!)
                    window.location.reload()
                  } catch (error) {
                    console.error('Error drawing groups:', error)
                  }
                }}
                className="btn-primary"
              >
                Sortear Grupos
              </button>
            )}
            {hasGroups && !matches && championship.status !== 'FINISHED' && (
              <button
                onClick={async () => {
                  try {
                    await championshipsApi.generateKnockout(id!)
                    window.location.reload()
                  } catch (error) {
                    console.error('Error generating knockout:', error)
                  }
                }}
                className="btn-primary"
              >
                Gerar Chave de Mata-Mata
              </button>
            )}
            {championship.status === 'FINISHED' && (
              <p className="text-sm text-gray-500 dark:text-gray-400 italic">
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

