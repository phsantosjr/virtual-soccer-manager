import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Dialog } from '@headlessui/react'
import { XMarkIcon } from '@heroicons/react/24/outline'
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
  const [rankLevel, setRankLevel] = useState(3)
  const [selectedTeamId, setSelectedTeamId] = useState<number | null>(null)

  const { data: availableTeams, isLoading: teamsLoading } = useQuery({
    queryKey: ['available-teams', championshipId],
    queryFn: async () => {
      const response = await championshipsApi.getAvailableTeams(championshipId)
      return response.data
    },
  })

  const [filteredTeams, setFilteredTeams] = useState<AvailableTeam[]>([])

  const handleSearch = (searchTerm: string) => {
    setTeamName(searchTerm)
    if (availableTeams && searchTerm.length > 0) {
      const filtered = availableTeams.filter((team) =>
        team.name.toLowerCase().includes(searchTerm.toLowerCase())
      )
      setFilteredTeams(filtered)
    } else {
      setFilteredTeams([])
    }
  }

  const createMutation = useMutation({
    mutationFn: (data: { team_name: string; rank_level: number; team_id: number }) =>
      participantsApi.create(championshipId, data),
    onSuccess: () => {
      toast.success('Participante adicionado com sucesso!')
      onSuccess()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao adicionar participante')
    },
  })

  const handleSubmit = () => {
    if (!selectedTeamId) {
      toast.error('Selecione um time')
      return
    }
    createMutation.mutate({
      team_name: teamName,
      rank_level: rankLevel,
      team_id: selectedTeamId,
    })
  }

  return (
    <Dialog open={true} onClose={onClose} className="relative z-50">
      <div className="fixed inset-0 bg-black/30" aria-hidden="true" />
      <div className="fixed inset-0 flex items-center justify-center p-4">
        <Dialog.Panel className="card max-w-2xl w-full max-h-[90vh] overflow-y-auto">
          <div className="flex justify-between items-center mb-6">
            <Dialog.Title className="text-2xl font-semibold text-gray-900 dark:text-white">
              Adicionar Participante
            </Dialog.Title>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
            >
              <XMarkIcon className="h-6 w-6" />
            </button>
          </div>

          <div className="space-y-6">
            {/* Rank Selector */}
            <div>
              <label className="label">Rank (1-5)</label>
              <div className="flex space-x-2">
                {[1, 2, 3, 4, 5].map((rank) => (
                  <button
                    key={rank}
                    type="button"
                    onClick={() => setRankLevel(rank)}
                    className={`flex-1 py-3 rounded-lg font-medium transition-colors ${
                      rankLevel === rank
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
                    }`}
                  >
                    {rank}
                  </button>
                ))}
              </div>
            </div>

            {/* Team Search */}
            <div>
              <label className="label">Buscar Time</label>
              <input
                type="text"
                className="input"
                value={teamName}
                onChange={(e) => handleSearch(e.target.value)}
                placeholder="Digite o nome do time..."
              />
              {teamsLoading && <LoadingSpinner />}
              {filteredTeams.length > 0 && (
                <div className="mt-2 border border-gray-300 dark:border-gray-600 rounded-lg max-h-60 overflow-y-auto">
                  {filteredTeams.map((team) => (
                    <button
                      key={team.id}
                      type="button"
                      onClick={() => {
                        setSelectedTeamId(team.id)
                        setTeamName(team.name)
                        setFilteredTeams([])
                      }}
                      className={`w-full p-3 text-left hover:bg-gray-100 dark:hover:bg-gray-700 flex items-center space-x-3 ${
                        selectedTeamId === team.id
                          ? 'bg-primary-50 dark:bg-primary-900'
                          : ''
                      }`}
                    >
                      {team.crest_url && (
                        <img
                          src={team.crest_url}
                          alt={team.name}
                          className="w-8 h-8 object-contain"
                        />
                      )}
                      {team.country_flag_url && (
                        <img
                          src={team.country_flag_url}
                          alt="Flag"
                          className="w-6 h-6"
                        />
                      )}
                      <span className="flex-1 text-gray-900 dark:text-white">
                        {team.name}
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Selected Team Display */}
            {selectedTeamId && (
              <div className="p-4 bg-primary-50 dark:bg-primary-900 rounded-lg">
                <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Time Selecionado:
                </p>
                <p className="text-lg font-semibold text-gray-900 dark:text-white">
                  {teamName}
                </p>
              </div>
            )}

            {/* Submit Button */}
            <div className="flex justify-end space-x-4">
              <button onClick={onClose} className="btn-secondary">
                Cancelar
              </button>
              <button
                onClick={handleSubmit}
                disabled={!selectedTeamId || createMutation.isPending}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {createMutation.isPending ? 'Adicionando...' : 'Adicionar'}
              </button>
            </div>
          </div>
        </Dialog.Panel>
      </div>
    </Dialog>
  )
}

