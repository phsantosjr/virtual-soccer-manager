import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { championshipsApi } from '@/lib/api'
import LoadingSpinner from '@/components/LoadingSpinner'
import { TrophyIcon } from '@heroicons/react/24/outline'
import { formatDate } from '@/lib/utils'

export default function ChampionshipList() {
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

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Campeonatos
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Lista de todos os campeonatos disponíveis
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {championshipsArray && championshipsArray.length > 0 ? (
          championshipsArray.map((championship) => (
            <Link
              key={championship.id}
              to={`/championships/${championship.id}`}
              className="card hover:shadow-lg transition-shadow duration-200"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-primary-100 dark:bg-primary-900 p-2 rounded-lg">
                    <TrophyIcon className="h-6 w-6 text-primary-600 dark:text-primary-400" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg text-gray-900 dark:text-white">
                      {championship.title}
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      {championship.status}
                    </p>
                  </div>
                </div>
              </div>
              <div className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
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
            <p className="text-gray-600 dark:text-gray-400">
              Nenhum campeonato encontrado
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

