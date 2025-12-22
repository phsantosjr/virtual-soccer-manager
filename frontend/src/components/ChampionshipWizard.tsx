import { useState } from 'react'
import { ChevronRightIcon, ChevronLeftIcon } from '@heroicons/react/24/outline'
import { ChampionshipType } from '@/lib/api'

interface ChampionshipWizardProps {
  types: ChampionshipType[]
  onSubmit: (data: any) => void
  isLoading: boolean
}

export default function ChampionshipWizard({
  types,
  onSubmit,
  isLoading,
}: ChampionshipWizardProps) {
  const [step, setStep] = useState(1)
  const [formData, setFormData] = useState({
    title: '',
    type_id: '',
    max_participants: 16,
    moderators: [] as string[],
  })

  const updateFormData = (field: string, value: any) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  const nextStep = () => {
    if (step < 3) setStep(step + 1)
  }

  const prevStep = () => {
    if (step > 1) setStep(step - 1)
  }

  const handleSubmit = () => {
    onSubmit(formData)
  }

  const canProceed = () => {
    switch (step) {
      case 1:
        return formData.title && formData.type_id && formData.max_participants > 0
      case 2:
        return true // Eligibility info is read-only
      case 3:
        return true // Moderators are optional
      default:
        return false
    }
  }

  const selectedType = types.find((t) => t.id === parseInt(formData.type_id))

  // Helper function to translate eligibility types
  const getEligibilityLabel = (eligibility: string) => {
    const labels: Record<string, string> = {
      COUNTRY: 'País Específico',
      CONTINENT: 'Continente',
      GLOBAL_ALL: 'Todos os Times',
      WORLD_CUP: 'Copa do Mundo (Apenas Seleções)',
    }
    return labels[eligibility] || eligibility
  }

  // Helper function to translate continent names
  const getContinentLabel = (continent: string | null) => {
    if (!continent) return ''
    const labels: Record<string, string> = {
      ASIA: 'Ásia',
      EUROPE: 'Europa',
      SOUTH_AMERICA: 'América do Sul',
      NORTH_AMERICA: 'América do Norte',
      AFRICA: 'África',
      OCEANIA: 'Oceania',
    }
    return labels[continent] || continent
  }

  // Helper function to get eligibility description
  const getEligibilityDescription = () => {
    if (!selectedType) return null

    switch (selectedType.eligibility) {
      case 'COUNTRY':
        return selectedType.country_name
          ? `Apenas times do país: ${selectedType.country_name}`
          : 'País não especificado'
      case 'CONTINENT':
        return selectedType.continent
          ? `Apenas times do continente: ${getContinentLabel(selectedType.continent)}`
          : 'Continente não especificado'
      case 'GLOBAL_ALL':
        return 'Todos os times (clubes e seleções) de qualquer país podem participar'
      case 'WORLD_CUP':
        return 'Apenas seleções nacionais (NATIONAL_TEAM) de qualquer país podem participar'
      default:
        return null
    }
  }

  return (
    <div className="card max-w-3xl mx-auto">
      {/* Progress Steps */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center flex-1">
              <div
                className={`flex items-center justify-center w-10 h-10 rounded-full border-2 transition-colors ${
                  step >= s
                    ? 'border-accent text-white'
                    : 'border-gray-300 dark:border-gray-600 text-gray-500 dark:text-gray-400'
                }`}
                style={step >= s ? { backgroundColor: 'rgb(0, 128, 0)', borderColor: 'rgb(0, 128, 0)' } : {}}
              >
                {s}
              </div>
              {s < 3 && (
                <div
                  className={`flex-1 h-1 mx-2 transition-colors ${
                    step > s ? '' : 'bg-gray-300 dark:bg-gray-600'
                  }`}
                  style={step > s ? { backgroundColor: 'rgb(0, 128, 0)' } : {}}
                />
              )}
            </div>
          ))}
        </div>
        <div className="flex justify-between mt-2 text-sm text-gray-600 dark:text-gray-400">
          <span>Detalhes Básicos</span>
          <span>Regras</span>
          <span>Moderadores</span>
        </div>
      </div>

      {/* Step 1: Basic Details */}
      {step === 1 && (
        <div className="space-y-6">
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">
            Detalhes Básicos
          </h2>
          <div>
            <label className="label">Título do Campeonato</label>
            <input
              type="text"
              className="input"
              value={formData.title}
              onChange={(e) => updateFormData('title', e.target.value)}
              placeholder="Ex: Copa do Mundo 2024"
            />
          </div>
          <div>
            <label className="label">Tipo de Campeonato</label>
            <select
              className="input"
              value={formData.type_id}
              onChange={(e) => updateFormData('type_id', e.target.value)}
            >
              <option value="">Selecione um tipo</option>
              {types.map((type) => (
                <option key={type.id} value={type.id}>
                  {type.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">
              Número Máximo de Participantes: {formData.max_participants}
            </label>
            <input
              type="range"
              min="4"
              max="64"
              step="4"
              className="w-full"
              value={formData.max_participants}
              onChange={(e) => updateFormData('max_participants', parseInt(e.target.value))}
            />
            <div className="flex justify-between text-xs text-gray-500 dark:text-gray-400 mt-1">
              <span>4</span>
              <span>64</span>
            </div>
          </div>
        </div>
      )}

      {/* Step 2: Rules and Eligibility */}
      {step === 2 && (
        <div className="space-y-6">
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">
            Regras e Elegibilidade
          </h2>
          {selectedType ? (
            <div className="space-y-4">
              <div className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg space-y-3">
                <div>
                  <p className="font-medium text-gray-900 dark:text-white mb-1">
                    Formato:
                  </p>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    {selectedType.format_type === 'KNOCKOUT' ? 'Mata-Mata' : 'Grupos + Mata-Mata'}
                  </p>
                </div>
                <div>
                  <p className="font-medium text-gray-900 dark:text-white mb-1">
                    Tipo de Elegibilidade:
                  </p>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    {getEligibilityLabel(selectedType.eligibility)}
                  </p>
                </div>
                {getEligibilityDescription() && (
                  <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-600">
                    <p className="text-sm font-medium text-gray-900 dark:text-white mb-2">
                      Regra de Participação:
                    </p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {getEligibilityDescription()}
                    </p>
                  </div>
                )}
              </div>
              {selectedType.eligibility === 'WORLD_CUP' && (
                <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200 dark:border-blue-800">
                  <p className="text-sm text-blue-800 dark:text-blue-200">
                    <strong>Nota:</strong> Este tipo de campeonato permite apenas seleções nacionais (NATIONAL_TEAM).
                    Clubes não podem participar.
                  </p>
                </div>
              )}
            </div>
          ) : (
            <p className="text-gray-600 dark:text-gray-400">
              Selecione um tipo de campeonato no passo anterior para ver as regras.
            </p>
          )}
        </div>
      )}

      {/* Step 3: Moderators */}
      {step === 3 && (
        <div className="space-y-6">
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">
            Moderadores
          </h2>
          <div className="space-y-4">
            <div className="flex space-x-2">
              <input
                type="email"
                className="input flex-1"
                placeholder="Digite o e-mail do moderador"
                id="moderator-email"
              />
              <button
                type="button"
                className="btn-primary"
                onClick={() => {
                  const input = document.getElementById('moderator-email') as HTMLInputElement
                  const email = input.value.trim()
                  if (email && !formData.moderators.includes(email)) {
                    updateFormData('moderators', [...formData.moderators, email])
                    input.value = ''
                  }
                }}
              >
                Adicionar
              </button>
            </div>
            {formData.moderators.length > 0 && (
              <div className="space-y-2">
                {formData.moderators.map((email, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded-lg"
                  >
                    <span className="text-gray-900 dark:text-white">{email}</span>
                    <button
                      type="button"
                      onClick={() => {
                        updateFormData(
                          'moderators',
                          formData.moderators.filter((_, i) => i !== index)
                        )
                      }}
                      className="text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300"
                    >
                      Remover
                    </button>
                  </div>
                ))}
              </div>
            )}
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Os moderadores podem gerenciar participantes e lançar placares neste campeonato.
            </p>
          </div>
        </div>
      )}

      {/* Navigation Buttons */}
      <div className="flex justify-between mt-8 pt-6 border-t border-gray-200 dark:border-gray-700">
        <button
          type="button"
          onClick={prevStep}
          disabled={step === 1}
          className="btn-secondary flex items-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ChevronLeftIcon className="h-5 w-5" />
          <span>Anterior</span>
        </button>
        {step < 3 ? (
          <button
            type="button"
            onClick={nextStep}
            disabled={!canProceed()}
            className="btn-primary flex items-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span>Próximo</span>
            <ChevronRightIcon className="h-5 w-5" />
          </button>
        ) : (
          <button
            type="button"
            onClick={handleSubmit}
            disabled={!canProceed() || isLoading}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Criando...' : 'Criar Campeonato'}
          </button>
        )}
      </div>
    </div>
  )
}

