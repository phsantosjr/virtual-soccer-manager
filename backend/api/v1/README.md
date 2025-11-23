# API v1 - Endpoints Documentation

Este módulo organiza todos os endpoints da API v1 conforme a documentação do projeto.

## Estrutura de Endpoints

### Championships (`/api/v1/championships/`)

#### RF-CAMP-001: Create New Championship
- **POST** `/api/v1/championships`
- **Permissão:** ADMIN
- **Payload:** `{ "title": "...", "type_id": 1, "max_participants": 16 }`

#### RF-CAMP-003: Edit Championship Configuration
- **PUT** `/api/v1/championships/{championship_id}`
- **Permissão:** ADMIN ou MODERATOR associado

#### RF-CAMP-004: Delete Championship
- **DELETE** `/api/v1/championships/{championship_id}`
- **Permissão:** ADMIN (criador do campeonato)

#### RF-CAMP-005: Invite and Manage Moderators
- **POST** `/api/v1/championships/{id}/moderators`
- **Permissão:** ADMIN
- **Payload:** `{ "moderator_email": "user@google.com" }`

#### RF-CAMP-006: View Championship List
- **GET** `/api/v1/championships`
- **Permissão:** Autenticado (retorna apenas campeonatos do usuário)

#### RF-CAMP-007: Filter Available Teams
- **GET** `/api/v1/championships/{championship_id}/available-teams`
- **Permissão:** Autenticado

### Participants (`/api/v1/championships/{id}/participants/`)

#### RF-PART-001: Add Participant and Assign Rank
- **POST** `/api/v1/championships/{id}/participants`
- **Permissão:** ADMIN ou MODERATOR
- **Payload:** `{ "team_name": "...", "rank_level": 3, "team_id": 1 }`

#### RF-PART-005: Automatic Group Draw Trigger
- **POST** `/api/v1/championships/{id}/draw-groups`
- **Permissão:** ADMIN ou MODERATOR

#### RF-PART-007: Display Groups
- **GET** `/api/v1/championships/{id}/groups`
- **Permissão:** Autenticado

### Games (`/api/v1/matches/` e `/api/v1/championships/{id}/...`)

#### RF-GAME-002: Match Result Entry
- **POST** `/api/v1/matches/{match_id}/result`
- **Permissão:** ADMIN ou MODERATOR
- **Payload:** `{ "score_home": 3, "score_away": 1, "is_walkover": false }`

#### RF-GAME-007: Result Editing and Recalculation
- **PUT** `/api/v1/matches/{match_id}/result`
- **Permissão:** ADMIN

#### RF-GAME-004: Dynamic Group Standings Display
- **GET** `/api/v1/championships/{id}/group-standings/{group_name}`
- **Permissão:** Público (leitura)

#### RF-GAME-005: Knockout Bracket Generation
- **POST** `/api/v1/championships/{id}/generate-knockout`
- **Permissão:** ADMIN ou MODERATOR

### Players (`/api/v1/players/` e `/api/v1/jogadores/`)

#### RF-AUTH-005: Cadastro de Jogador
- **POST** `/api/v1/jogadores`
- **Permissão:** ADMIN ou MODERATOR
- **Payload:** `{ "nome_time": "...", "rank": 3, "email": "...", "enviar_convite": true }`

#### RF-PART-003: Player Avatar Upload
- **POST** `/api/v1/players/{player_id}/avatar`
- **Permissão:** ADMIN ou MODERATOR

### Profile (`/api/v1/perfil/`)

#### RF-AUTH-008: Upload Avatar (Player Profile)
- **PUT** `/api/v1/perfil/avatar`
- **Permissão:** PLAYER (próprio perfil)

## Status de Implementação

Todos os endpoints estão definidos nas URLs, mas as views ainda precisam ser implementadas. Cada arquivo de URLs contém comentários indicando qual requisito funcional (RF) está sendo atendido.

## Próximos Passos

1. Implementar as views para cada endpoint
2. Criar serializers para validação de dados
3. Implementar as permissões específicas
4. Adicionar testes para cada endpoint

