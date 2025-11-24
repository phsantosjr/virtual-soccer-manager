import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { profileApi } from '@/lib/api'
import toast from 'react-hot-toast'
import LoadingSpinner from '@/components/LoadingSpinner'
import { useAuth } from '@/hooks/useAuth'

export default function Profile() {
  const { user: auth0User } = useAuth()
  const queryClient = useQueryClient()

  const { data: profile, isLoading } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const response = await profileApi.get()
      return response.data
    },
  })

  const [teamName, setTeamName] = useState('')
  const [avatarFile, setAvatarFile] = useState<File | null>(null)

  const updateMutation = useMutation({
    mutationFn: (data: { team_name?: string }) => profileApi.update(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] })
      toast.success('Perfil atualizado com sucesso!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao atualizar perfil')
    },
  })

  const uploadAvatarMutation = useMutation({
    mutationFn: (file: File) => profileApi.uploadAvatar(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] })
      toast.success('Avatar atualizado com sucesso!')
      setAvatarFile(null)
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Erro ao atualizar avatar')
    },
  })

  const handleSubmit = () => {
    if (teamName && teamName !== profile?.username) {
      updateMutation.mutate({ team_name: teamName })
    }
    if (avatarFile) {
      uploadAvatarMutation.mutate(avatarFile)
    }
  }

  if (isLoading) {
    return <LoadingSpinner />
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Meu Perfil
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Gerencie suas informações pessoais
        </p>
      </div>

      <div className="card max-w-2xl">
        <div className="space-y-6">
          {/* Avatar Section */}
          <div>
            <label className="label">Avatar</label>
            <div className="flex items-center space-x-4">
              {profile?.avatar_url ? (
                <img
                  src={profile.avatar_url}
                  alt="Avatar"
                  className="w-24 h-24 rounded-full object-cover"
                />
              ) : (
                <div className="w-24 h-24 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
                  <span className="text-2xl text-gray-500 dark:text-gray-400">
                    {profile?.username?.[0]?.toUpperCase() || 'U'}
                  </span>
                </div>
              )}
              <div>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) {
                      setAvatarFile(file)
                    }
                  }}
                  className="text-sm text-gray-600 dark:text-gray-400"
                />
                {avatarFile && (
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                    {avatarFile.name} selecionado
                  </p>
                )}
              </div>
            </div>
          </div>

          {/* User Info */}
          <div>
            <label className="label">E-mail</label>
            <input
              type="email"
              className="input"
              value={auth0User?.email || profile?.email || ''}
              disabled
            />
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
              O e-mail não pode ser alterado
            </p>
          </div>

          <div>
            <label className="label">Nome de Usuário</label>
            <input
              type="text"
              className="input"
              value={profile?.username || ''}
              disabled
            />
          </div>

          <div>
            <label className="label">Nome do Time</label>
            <input
              type="text"
              className="input"
              value={teamName || profile?.username || ''}
              onChange={(e) => setTeamName(e.target.value)}
              placeholder="Digite o nome do seu time"
            />
          </div>

          <div>
            <label className="label">Role</label>
            <input
              type="text"
              className="input"
              value={profile?.role || ''}
              disabled
            />
          </div>

          {/* Submit Button */}
          <div className="flex justify-end">
            <button
              onClick={handleSubmit}
              disabled={updateMutation.isPending || uploadAvatarMutation.isPending}
              className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {updateMutation.isPending || uploadAvatarMutation.isPending
                ? 'Salvando...'
                : 'Salvar Alterações'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

