import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { championshipsApi } from '@/lib/api'
import LoadingSpinner from '@/components/LoadingSpinner'
import { TrophyIcon, PlusIcon } from '@heroicons/react/24/outline'
import { formatDate } from '@/lib/utils'

export default function Dashboard() {
  const { isAdmin, isModerator } = useAuth()

  const { data: championships, isLoading } = useQuery({
    queryKey: ['championships'],
    queryFn: async () => {
      const response = await championshipsApi.list()
      // Handle paginated response from DRF
      if (response.data && response.data.results) {
        return response.data.results
      }
      // Fallback to direct array if not paginated
      return Array.isArray(response.data) ? response.data : []
    },
  })

  if (isLoading) {
    return <LoadingSpinner />
  }

  // Ensure championships is an array
  const championshipsArray = Array.isArray(championships) ? championships : []

  const filteredChampionships = championshipsArray.filter((champ) => {
    if (isAdmin) return true
    // For moderators and players, filter by association
    // This would need to be handled by the backend
    return true
  })

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-black dark:text-white">
            Dashboard
          </h1>
          <p className="mt-2 text-gray-600 dark:text-accent/80">
            Gerencie seus campeonatos e acompanhe as competições
          </p>
        </div>
        {/* RF-UI-001: Any authenticated user can create championships */}
        <Link to="/championships/new" className="btn-primary flex items-center space-x-2">
          <PlusIcon className="h-5 w-5" />
          <span>Novo Campeonato</span>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredChampionships && filteredChampionships.length > 0 ? (
          filteredChampionships.map((championship) => (
            <Link
              key={championship.id}
              to={`/championships/${championship.id}`}
              className="card hover:shadow-lg transition-shadow duration-200"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-accent/20 dark:bg-accent/20 p-2 rounded-lg">
                    <TrophyIcon className="h-6 w-6 text-accent dark:text-accent" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg text-black dark:text-white">
                      {championship.title}
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-accent/80">
                      {championship.status}
                    </p>
                  </div>
                </div>
              </div>
              <div className="space-y-2 text-sm text-gray-600 dark:text-accent/80">
                <p>
                  <span className="font-medium">Participantes:</span>{' '}
                  {championship.max_participants}
                </p>
                <p>
                  <span className="font-medium">Formato:</span>{' '}
                  {championship.format === 'KNOCKOUT' ? 'Mata-Mata' : 'Grupos + Mata-Mata'}
                </p>
                <p>
                  <span className="font-medium">Criado em:</span>{' '}
                  {formatDate(championship.created_at)}
                </p>
              </div>
            </Link>
          ))
        ) : (
          <div className="col-span-full text-center py-12">
            <TrophyIcon className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 dark:text-accent/80 mb-4">
              Nenhum campeonato encontrado
            </p>
            {/* RF-UI-001: Any authenticated user can create championships */}
            <Link to="/championships/new" className="btn-primary inline-flex items-center space-x-2">
              <PlusIcon className="h-5 w-5" />
              <span>Criar Primeiro Campeonato</span>
            </Link>
          </div>
        )}
      </div>
    </div>
  )
}

