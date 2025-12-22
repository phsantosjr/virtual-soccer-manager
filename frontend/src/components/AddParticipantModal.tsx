import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Dialog } from '@headlessui/react'
import { XMarkIcon, QuestionMarkCircleIcon } from '@heroicons/react/24/outline'
import { participantsApi, championshipsApi, AvailableTeam } from '@/lib/api'
import toast from 'react-hot-toast'
import LoadingSpinner from './LoadingSpinner'

interface AddParticipantModalProps {
  championshipId: string
  onClose: () => void
  onSuccess: () => void
}

export default function AddParticipantModal({
  championshipId,
  onClose,
  onSuccess,
}: AddParticipantModalProps) {
  const [teamName, setTeamName] = useState('')
  const [rankLevel, setRankLevel] = useState(1)
  const [email, setEmail] = useState('')
  const [emailError, setEmailError] = useState('')
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [selectedTeamId, setSelectedTeamId] = useState<number | null>(null)
  const [showRankHelp, setShowRankHelp] = useState(false)

  const { data: availableTeams, isLoading: teamsLoading, error: teamsError } = useQuery({
    queryKey: ['available-teams', championshipId],
    queryFn: async () => {
      const response = await championshipsApi.getAvailableTeams(championshipId)
      return response.data
    },
    onError: (error: any) => {
      console.error('Error loading available teams:', error)
      toast.error('Erro ao carregar times disponíveis')
    },
  })

  const validateEmail = (email: string): boolean => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(email)
  }

  const handleEmailChange = (value: string) => {
    setEmail(value)
    if (value && !validateEmail(value)) {
      setEmailError('Email inválido')
    } else {
      setEmailError('')
    }
  }

  const createMutation = useMutation({
    mutationFn: (data: { team_name: string; rank_level: number; team_id: number; email?: string; first_name?: string; last_name?: string }) =>
      participantsApi.create(championshipId, data),
    onSuccess: () => {
      toast.success('Participante adicionado com sucesso!')
      // Reset form
      setTeamName('')
      setRankLevel(1)
      setEmail('')
      setEmailError('')
      setFirstName('')
      setLastName('')
      setSelectedTeamId(null)
      // Call onSuccess callback to update parent component
      onSuccess()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao adicionar participante')
    },
  })

  const handleSubmit = () => {
    if (!teamName || teamName.trim() === '') {
      toast.error('Digite o nome do time')
      return
    }
    if (!selectedTeamId) {
      toast.error('Selecione um time')
      return
    }
    if (email && emailError) {
      toast.error('Corrija o email antes de continuar')
      return
    }
    createMutation.mutate({
      team_name: teamName.trim(),
      rank_level: rankLevel,
      team_id: selectedTeamId,
      email: email.trim() || undefined,
      first_name: firstName.trim() || undefined,
      last_name: lastName.trim() || undefined,
    })
  }

  return (
    <Dialog open={true} onClose={onClose} className="relative z-50">
      <div className="fixed inset-0 bg-black/30" aria-hidden="true" />
      <div className="fixed inset-0 flex items-center justify-center p-4">
        <Dialog.Panel className="card max-w-2xl w-full max-h-[90vh] overflow-y-auto">
          <div className="flex justify-between items-center mb-6">
            <Dialog.Title className="text-2xl font-semibold text-black dark:text-white">
              Adicionar Participante
            </Dialog.Title>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
            >
              <XMarkIcon className="h-6 w-6" />
            </button>
          </div>

          <div className="space-y-6 px-0">
            {/* Rank Selector */}
            <div className="w-full">
              <div className="flex items-center gap-2 mb-2">
                <label className="label mb-0">Rank (1-5)</label>
                <button
                  type="button"
                  onClick={() => setShowRankHelp(true)}
                  className="text-blue-500 hover:text-blue-600 dark:text-blue-400 dark:hover:text-blue-300 transition-colors"
                  title="Ajuda sobre o sistema de ranking"
                >
                  <QuestionMarkCircleIcon className="h-5 w-5" />
                </button>
              </div>
              {rankLevel && (
                <div className="mb-3 p-3 bg-gray-100 dark:bg-gray-700 rounded-lg">
                  <p className="text-sm font-medium text-gray-700 dark:text-white">
                    {rankLevel === 1 && 'Rank 1 - Esse é café com leite, pegue leve'}
                    {rankLevel === 2 && 'Rank 2 - Está começando a ficar bom'}
                    {rankLevel === 3 && 'Rank 3 - Esse cara manja bem'}
                    {rankLevel === 4 && 'Rank 4 - Esse já pode ir para seleção'}
                    {rankLevel === 5 && 'Rank 5 - Esse cara é pro, hein?!'}
                  </p>
                </div>
              )}
              <div className="flex gap-2 w-full">
                {[1, 2, 3, 4, 5].map((rank) => (
                  <button
                    key={`rank-button-${rank}`}
                    type="button"
                    onClick={() => setRankLevel(rank)}
                    className={`flex-1 py-3 px-2 rounded-lg font-medium transition-colors ${
                      rankLevel === rank
                        ? 'text-white'
                        : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-accent hover:bg-gray-300 dark:hover:bg-gray-600'
                    }`}
                    style={
                      rankLevel === rank
                        ? { backgroundColor: 'rgb(0, 128, 0)' }
                        : undefined
                    }
                  >
                    {rank}
                  </button>
                ))}
              </div>
            </div>

            {/* Email Field */}
            <div>
              <label className="label">Email</label>
              <input
                type="email"
                className={`input ${emailError ? 'border-red-500 focus:ring-red-500' : ''}`}
                value={email}
                onChange={(e) => handleEmailChange(e.target.value)}
                placeholder="Digite o email do participante..."
              />
              {emailError && (
                <p className="mt-1 text-sm text-red-600 dark:text-red-400">{emailError}</p>
              )}
            </div>

            {/* Name Fields */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Primeiro Nome</label>
                <input
                  type="text"
                  className="input"
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  placeholder="Digite o primeiro nome..."
                />
              </div>
              <div>
                <label className="label">Último Nome</label>
                <input
                  type="text"
                  className="input"
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  placeholder="Digite o último nome..."
                />
              </div>
            </div>

            {/* Team Name */}
            <div>
              <label className="label">Nome do Time</label>
              <input
                type="text"
                className="input"
                value={teamName}
                onChange={(e) => setTeamName(e.target.value)}
                placeholder="Digite o nome do time..."
              />
            </div>

            {/* Team Selection */}
            <div>
              <label className="label">Selecione o time que o jogador usará no campeonato</label>
              {teamsLoading ? (
                <LoadingSpinner />
              ) : teamsError ? (
                <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
                  <p className="text-sm text-red-600 dark:text-red-400">
                    Erro ao carregar times. Tente novamente.
                  </p>
                </div>
              ) : (
                <>
                  <select
                    className="input"
                    value={selectedTeamId || ''}
                    onChange={(e) => setSelectedTeamId(e.target.value ? parseInt(e.target.value) : null)}
                  >
                    <option value="">Selecione um time...</option>
                    {availableTeams?.map((team: AvailableTeam) => (
                      <option key={team.id} value={team.id}>
                        {team.name} {team.country_name ? `(${team.country_name})` : ''}
                      </option>
                    ))}
                  </select>
                  {availableTeams && availableTeams.length === 0 && (
                    <p className="mt-1 text-sm text-gray-600 dark:text-accent/80">
                      Nenhum time disponível para este campeonato.
                    </p>
                  )}
                  {availableTeams && availableTeams.length > 0 && (
                    <p className="mt-1 text-sm text-gray-600 dark:text-accent/80">
                      {availableTeams.length} time(s) disponível(is)
                    </p>
                  )}
                </>
              )}
            </div>

            {/* Submit Button */}
            <div className="flex justify-end space-x-4">
              <button onClick={onClose} className="btn-secondary">
                Cancelar
              </button>
              <button
                onClick={handleSubmit}
                disabled={!teamName || teamName.trim() === '' || !selectedTeamId || createMutation.isPending}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {createMutation.isPending ? 'Adicionando...' : 'Adicionar'}
              </button>
            </div>
          </div>
        </Dialog.Panel>
      </div>

      {/* Rank Help Modal */}
      <Dialog open={showRankHelp} onClose={() => setShowRankHelp(false)} className="relative z-50">
        <div className="fixed inset-0 bg-black/30" aria-hidden="true" />
        <div className="fixed inset-0 flex items-center justify-center p-4">
          <Dialog.Panel className="card max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-6">
              <Dialog.Title className="text-2xl font-semibold text-black dark:text-white">
                Sistema de Ranking
              </Dialog.Title>
              <button
                onClick={() => setShowRankHelp(false)}
                className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <h3 className="text-lg font-semibold text-black dark:text-white mb-3">
                  O que é o Rank?
                </h3>
                <p className="text-gray-700 dark:text-white/80 mb-4">
                  O <strong>Rank</strong> é um sistema de classificação (seed) que indica o nível de habilidade do jogador. 
                  Ele varia de <strong>1 (mais baixo)</strong> a <strong>5 (mais alto)</strong> e é usado para balancear 
                  o sorteio dos grupos, garantindo que cada grupo tenha jogadores de diferentes níveis.
                </p>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-black dark:text-white mb-3">
                  Como funciona o sistema de Potes?
                </h3>
                <p className="text-gray-700 dark:text-white/80 mb-4">
                  Durante o sorteio, os jogadores são divididos em <strong>Potes (Pots)</strong> baseado no seu rank:
                </p>
                <ul className="list-disc list-inside space-y-2 text-gray-700 dark:text-white/80 ml-4">
                  <li><strong>Rank 5</strong> → Pote 1 (mais forte)</li>
                  <li><strong>Rank 4</strong> → Pote 2</li>
                  <li><strong>Rank 3</strong> → Pote 3</li>
                  <li><strong>Rank 2</strong> → Pote 4</li>
                  <li><strong>Rank 1</strong> → Pote 5 (mais fraco)</li>
                </ul>
                <p className="text-gray-700 dark:text-white/80 mt-4">
                  O objetivo é garantir que cada grupo tenha um jogador de cada Pote, ou o mais próximo disso, 
                  balanceando a força entre os grupos.
                </p>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-black dark:text-white mb-3">
                  Níveis de Rank
                </h3>
                <div className="space-y-3">
                  <div className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold text-lg text-accent">Rank 1</span>
                      <span className="text-sm text-gray-600 dark:text-accent/80">- Mais baixo</span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-white/80">
                      Esse é café com leite, pegue leve
                    </p>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold text-lg text-accent">Rank 2</span>
                      <span className="text-sm text-gray-600 dark:text-white/80">- Iniciante</span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-white/80">
                      Está começando a ficar bom
                    </p>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold text-lg text-accent">Rank 3</span>
                      <span className="text-sm text-gray-600 dark:text-white/80">- Intermediário</span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-white/80">
                      Esse cara manja bem
                    </p>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold text-lg text-accent">Rank 4</span>
                      <span className="text-sm text-gray-600 dark:text-white/80">- Avançado</span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-white/80">
                      Esse já pode ir para seleção
                    </p>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold text-lg text-accent">Rank 5</span>
                      <span className="text-sm text-gray-600 dark:text-white/80">- Mais alto</span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-white/80">
                      Esse cara é pro, hein?!
                    </p>
                  </div>
                </div>
              </div>

              <div className="flex justify-end pt-4">
                <button
                  onClick={() => setShowRankHelp(false)}
                  className="btn-primary"
                >
                  Entendi
                </button>
              </div>
            </div>
          </Dialog.Panel>
        </div>
      </Dialog>
    </Dialog>
  )
}

