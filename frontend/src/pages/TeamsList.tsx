import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { teamsApi } from '@/lib/api'
import LoadingSpinner from '@/components/LoadingSpinner'
import { MagnifyingGlassIcon, FunnelIcon } from '@heroicons/react/24/outline'

export default function TeamsList() {
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState<string>('')
  const [showFilters, setShowFilters] = useState(false)

  const { data: teamsResponse, isLoading } = useQuery({
    queryKey: ['teams', search, typeFilter],
    queryFn: async () => {
      const response = await teamsApi.list({
        search: search || undefined,
        type: typeFilter || undefined,
      })
      // Handle paginated response from DRF
      if (response.data && response.data.results) {
        return response.data.results
      }
      // Fallback to direct array if not paginated
      return Array.isArray(response.data) ? response.data : []
    },
  })

  const teams = Array.isArray(teamsResponse) ? teamsResponse : []

  if (isLoading) {
    return <LoadingSpinner />
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Times
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Lista de todos os times disponíveis
        </p>
      </div>

      {/* Search and Filters */}
      <div className="card">
        <div className="flex flex-col md:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              placeholder="Buscar times..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
          </div>

          {/* Filter Toggle */}
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="btn-secondary flex items-center space-x-2"
          >
            <FunnelIcon className="h-5 w-5" />
            <span>Filtros</span>
          </button>
        </div>

        {/* Filters Panel */}
        {showFilters && (
          <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
            <div className="flex flex-wrap gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Tipo
                </label>
                <select
                  value={typeFilter}
                  onChange={(e) => setTypeFilter(e.target.value)}
                  className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                >
                  <option value="">Todos</option>
                  <option value="CLUB">Clubes</option>
                  <option value="NATIONAL_TEAM">Seleções</option>
                </select>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Teams Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {teams.length > 0 ? (
          teams.map((team) => (
            <div
              key={team.id}
              className="card hover:shadow-lg transition-shadow duration-200"
            >
              <div className="flex items-center space-x-4">
                {team.crest_url ? (
                  <img
                    src={team.crest_url}
                    alt={team.name}
                    className="w-16 h-16 object-contain"
                    onError={(e) => {
                      e.currentTarget.style.display = 'none'
                    }}
                  />
                ) : (
                  <div className="w-16 h-16 bg-gray-200 dark:bg-gray-700 rounded-lg flex items-center justify-center">
                    <span className="text-2xl font-bold text-gray-400">
                      {team.name.charAt(0)}
                    </span>
                  </div>
                )}
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-lg text-gray-900 dark:text-white truncate">
                    {team.name}
                  </h3>
                  <div className="flex items-center space-x-2 mt-1">
                    {team.country_flag_url && (
                      <img
                        src={team.country_flag_url}
                        alt={team.country_name}
                        className="w-5 h-5 rounded"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none'
                        }}
                      />
                    )}
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      {team.country_name}
                    </p>
                  </div>
                  <p className="text-xs text-gray-400 dark:text-gray-500 mt-1">
                    {team.type === 'CLUB' ? 'Clube' : 'Seleção'}
                  </p>
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="col-span-full text-center py-12">
            <p className="text-gray-600 dark:text-gray-400">
              {search || typeFilter
                ? 'Nenhum time encontrado com os filtros aplicados'
                : 'Nenhum time encontrado'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

