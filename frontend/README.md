# Virtual Soccer Manager - Frontend

Frontend moderno desenvolvido com React, TypeScript, Tailwind CSS e React Query.

## 🚀 Tecnologias

- **React 18** - Biblioteca UI
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Estilização
- **React Query** - Gerenciamento de estado e cache
- **Auth0 React SDK** - Autenticação
- **React Router** - Roteamento
- **React Hot Toast** - Notificações

## 📋 Pré-requisitos

- Node.js 18+ e npm/yarn/pnpm
- Backend Django rodando em `http://localhost:8000`
- Conta Auth0 configurada

## 🛠️ Instalação

1. Instale as dependências:

```bash
npm install
# ou
yarn install
# ou
pnpm install
```

2. Configure as variáveis de ambiente:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais Auth0:

```
VITE_AUTH0_DOMAIN=your-auth0-domain.auth0.com
VITE_AUTH0_CLIENT_ID=your-auth0-client-id
VITE_AUTH0_AUDIENCE=your-auth0-audience
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## 🏃 Executando

### Desenvolvimento

```bash
npm run dev
```

O frontend estará disponível em `http://localhost:3000`

### Build de Produção

```bash
npm run build
```

Os arquivos serão gerados na pasta `dist/`

### Preview do Build

```bash
npm run preview
```

## 📁 Estrutura do Projeto

```
frontend/
├── src/
│   ├── components/      # Componentes reutilizáveis
│   │   ├── Layout.tsx
│   │   ├── ThemeToggle.tsx
│   │   ├── ChampionshipWizard.tsx
│   │   ├── ParticipantsList.tsx
│   │   ├── GroupStandings.tsx
│   │   ├── KnockoutBracket.tsx
│   │   └── ...
│   ├── pages/          # Páginas da aplicação
│   │   ├── Dashboard.tsx
│   │   ├── ChampionshipList.tsx
│   │   ├── ChampionshipDetail.tsx
│   │   ├── CreateChampionship.tsx
│   │   └── Profile.tsx
│   ├── lib/            # Utilitários e configurações
│   │   ├── api.ts       # Cliente API e tipos
│   │   ├── theme.ts    # Gerenciamento de tema
│   │   └── utils.ts    # Funções utilitárias
│   ├── hooks/           # Custom hooks
│   │   └── useAuth.ts   # Hook de autenticação
│   ├── App.tsx          # Componente principal
│   ├── main.tsx         # Entry point
│   └── index.css        # Estilos globais
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🎨 Funcionalidades

### Autenticação
- Login via Auth0 com Google
- Proteção de rotas baseada em roles (ADMIN, MODERATOR, PLAYER)
- Gerenciamento de sessão

### Dashboard
- Visualização de campeonatos baseada em role
- Acesso diferenciado por permissões

### Campeonatos
- **Criação**: Wizard multi-step para criar campeonatos
- **Listagem**: Visualização de todos os campeonatos
- **Detalhes**: Visualização completa com grupos, tabelas e chaves

### Participantes
- Adição de participantes com seleção visual de rank (1-5)
- Busca de times com filtros
- Exibição de progresso de inscrições

### Visualizações
- **Tabela de Classificação**: Dinâmica com destaque visual para critérios de desempate
- **Chave de Mata-Mata**: Visualização interativa de brackets
- **Lançamento de Placar**: Modal para lançar/editar resultados

### Perfil
- Edição de informações pessoais
- Upload de avatar
- Visualização de role

### Tema
- Suporte a Dark Mode
- Toggle para alternar entre temas
- Persistência de preferência

## 🔒 Permissões

### ADMIN
- Acesso a todos os campeonatos
- Criação/deleção de campeonatos
- Gestão de moderadores
- Edição de placares
- Início de sorteios
- Geração de chaveamento

### MODERATOR
- Acesso aos campeonatos associados
- Cadastro de participantes
- Lançamento de placares
- Início de sorteios
- Geração de chaveamento

### PLAYER
- Leitura de campeonatos públicos e participados
- Edição do próprio perfil
- Upload de avatar

## 📱 Responsividade

O frontend foi desenvolvido com abordagem **Mobile First**, garantindo:
- Layout adaptável para todos os dispositivos
- Navegação otimizada para mobile
- Componentes com scroll horizontal quando necessário
- Breakpoints do Tailwind para diferentes tamanhos de tela

## 🔄 Cache e Atualização

- React Query para cache automático
- Polling automático para tabelas de classificação e brackets (30s)
- Invalidação de cache após mutações
- Revalidação em foco da janela

## 🐛 Troubleshooting

### Erro de autenticação
- Verifique se as variáveis de ambiente do Auth0 estão corretas
- Confirme que o backend está configurado para aceitar tokens do Auth0

### Erro de CORS
- Certifique-se de que o backend está configurado para aceitar requisições do frontend
- Verifique as configurações de CORS no Django

### API não responde
- Confirme que o backend está rodando em `http://localhost:8000`
- Verifique se a URL da API está correta no `.env`

## 📝 Notas

- O frontend assume que o backend está implementado conforme a documentação da API
- Alguns endpoints podem retornar 501 (Not Implemented) se ainda não foram implementados no backend
- O frontend está preparado para lidar com essas situações graciosamente

