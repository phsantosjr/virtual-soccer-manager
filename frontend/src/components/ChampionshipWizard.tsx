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
                    ? 'bg-primary-600 border-primary-600 text-white'
                    : 'border-gray-300 dark:border-gray-600 text-gray-500 dark:text-gray-400'
                }`}
              >
                {s}
              </div>
              {s < 3 && (
                <div
                  className={`flex-1 h-1 mx-2 transition-colors ${
                    step > s ? 'bg-primary-600' : 'bg-gray-300 dark:bg-gray-600'
                  }`}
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
              <div className="p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
                <p className="font-medium text-gray-900 dark:text-white mb-2">
                  Formato: {selectedType.format_type === 'KNOCKOUT' ? 'Mata-Mata' : 'Grupos + Mata-Mata'}
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Elegibilidade: {selectedType.eligibility}
                </p>
                {selectedType.eligibility_param && (
                  <div className="mt-4">
                    <p className="text-sm font-medium text-gray-900 dark:text-white mb-2">
                      Parâmetros de Elegibilidade:
                    </p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {selectedType.eligibility_param}
                    </p>
                  </div>
                )}
              </div>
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

