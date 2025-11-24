import { useNavigate } from 'react-router-dom'
import { useMutation, useQuery } from '@tanstack/react-query'
import { useAuth } from '@/hooks/useAuth'
import { championshipsApi } from '@/lib/api'
import toast from 'react-hot-toast'
import LoadingSpinner from '@/components/LoadingSpinner'
import ChampionshipWizard from '@/components/ChampionshipWizard'

export default function CreateChampionship() {
  const navigate = useNavigate()
  const { isAdmin } = useAuth()

  // All hooks must be called before any conditional returns
  const { data: types, isLoading: typesLoading } = useQuery({
    queryKey: ['championship-types'],
    queryFn: async () => {
      // This endpoint might need to be created in the backend
      // For now, we'll use a mock or handle it differently
      try {
        const response = await championshipsApi.getTypes()
        return response.data
      } catch (error) {
        // Fallback to empty array if endpoint doesn't exist yet
        return []
      }
    },
    enabled: isAdmin, // Only fetch when user is admin
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => championshipsApi.create(data),
    onSuccess: (response) => {
      toast.success('Campeonato criado com sucesso!')
      navigate(`/championships/${response.data.id}`)
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao criar campeonato')
    },
  })

  // Conditional return after all hooks
  if (!isAdmin) {
    return (
      <div className="card text-center">
        <p className="text-red-600 dark:text-red-400">
          Você não tem permissão para criar campeonatos.
        </p>
      </div>
    )
  }

  if (typesLoading) {
    return <LoadingSpinner />
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Criar Novo Campeonato
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Preencha as informações abaixo para criar um novo campeonato
        </p>
      </div>

      <ChampionshipWizard
        types={types || []}
        onSubmit={(data) => createMutation.mutate(data)}
        isLoading={createMutation.isPending}
      />
    </div>
  )
}

