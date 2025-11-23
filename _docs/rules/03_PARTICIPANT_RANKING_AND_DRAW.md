## 🎲 03_PARTICIPANT_RANKING_AND_DRAW.md: Participant and Draw Management

Este módulo define o fluxo para adicionar jogadores, atribuir seu nível de *ranking* (seed) e executar o sorteio automático dos grupos, iniciando a fase competitiva do campeonato.

### 1. Data Modeling (Finalized)

Esta seção lista as tabelas principais envolvidas na gestão de participantes e no sorteio.

#### 1.1. `players` (Participation Profiles)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | Internal ID. |
| `user_id` | INT | **FK** (`users.id`) | NULLABLE | Link para a conta do usuário logado (NULL se for apenas cadastrado). |
| `team_name` | VARCHAR(255) | | NOT NULL | Nome de exibição do jogador/time no campeonato. |
| `rank_level` | INT | | NOT NULL | **Nível de seed: Valor de 1 (mais baixo) a 5 (mais alto). Usado para balancear o sorteio.** |
| `avatar_url` | VARCHAR(512) | | NULLABLE | URL do avatar do jogador. |
| `invite_sent`| BOOLEAN | | NOT NULL | Indica se o convite de login foi enviado. |

#### 1.2. `selected_teams` (Player-Team Association)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | |
| `championship_id`| INT | **FK** (`championships.id`) | NOT NULL | |
| `player_id` | INT | **FK** (`players.id`) | NOT NULL | |
| `team_id` | INT | **FK** (`teams_fc25.id`) | NOT NULL | O time/seleção escolhido. |
| **Constraint** | | **UNIQUE** | (`championship_id`, `team_id`) | Garante que o time é único no campeonato. |

#### 1.3. `championship_groups` (Groups Formed)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | |
| `championship_id`| INT | **FK** (`championships.id`) | NOT NULL | |
| `group_name` | VARCHAR(10) | | NOT NULL | Identificador do grupo (e.g., "A", "B", "C"). |
| `player_id` | INT | **FK** (`players.id`) | NOT NULL | O jogador alocado neste grupo. |
| `seed_level` | INT | | NOT NULL | Nível de `rank_level` no momento do sorteio (para auditoria). |
| **Constraint** | | **UNIQUE** | (`championship_id`, `group_name`, `player_id`) | |

---

### 2. Functional Requirements (RF-PART)

#### 2.1. RF-PART-001: Add Participant and Assign Rank

**Description:** Permitir que o **`ADMIN`** ou **`MODERATOR`** adicione um novo participante ao campeonato, definindo seu nível de qualidade (**`rank_level`** de 1 a 5) e selecionando um time elegível e único.

**Technical Details:**
* **Endpoint:** `POST /api/v1/championships/{id}/participants` (Requires `ADMIN` or `MODERATOR`).
* **Validation:**
    1.  `rank_level` deve estar entre 1 e 5.
    2.  O `team_id` deve ser **elegível** (conforme RF-CAMP-007) e **não deve ter sido escolhido** por outro jogador neste campeonato (Unique constraint on `selected_teams`).
* **Action:** Cria registros nas tabelas **`players`** e **`selected_teams`**.

#### 2.2. RF-PART-002: Participant Cap Validation

**Description:** O sistema deve impedir o cadastro de novos participantes se o número total atingir **`championships.max_participants`**.

**Technical Details:**
* **Logic:** O *endpoint* RF-PART-001 deve contar o número de `selected_teams` ativos para o campeonato. Se `COUNT >= championships.max_participants`, a requisição deve ser rejeitada.

#### 2.3. RF-PART-003: Player Avatar Upload

**Description:** Permitir o upload de uma imagem de avatar para o jogador.

**Technical Details:**
* **Endpoint:** `POST /api/v1/players/{player_id}/avatar`.
* **Process:** O serviço de *backend* deve receber o arquivo, armazená-lo em um **serviço de armazenamento de objetos** (Cloud Storage) e salvar a URL pública gerada no campo **`players.avatar_url`**.

#### 2.4. RF-PART-004: Status Transition

**Description:** Permitir que o status do campeonato avance de `REGISTRATION` para `IN_PROGRESS` somente após o sorteio ser concluído.

**Technical Details:**
* **Transition Logic:** A transição para `IN_PROGRESS` só é permitida após a conclusão do RF-PART-005.

---

### 3. Draw and Seeding Requirements (RF-PART-005 - RF-PART-007)

#### 3.1. RF-PART-005: Automatic Group Draw Trigger

**Description:** Permitir que o **`ADMIN`** ou **`MODERATOR`** acione o sorteio automático dos grupos. Aplicável apenas se o formato for **`GROUPS_AND_KNOCKOUT`**.

**Technical Details:**
* **Endpoint:** `POST /api/v1/championships/{id}/draw-groups` (Requires `ADMIN` or `MODERATOR`).
* **Pre-Check:**
    1.  `championships.status` must be `REGISTRATION`.
    2.  O número de participantes deve ser **igual** a `championships.max_participants`.
* **Post-Action:**
    1.  Executar o algoritmo de sorteio (RF-PART-006).
    2.  Atualizar **`championships.status`** para **`IN_PROGRESS`**.
    3.  Gatilhar a geração de partidas (RF-GAME-001 da Etapa 4).

#### 3.2. RF-PART-006: Core Draw Algorithm (Balancing by Rank)

**Description:** Implementar um algoritmo de sorteio que utilize o **`rank_level`** para garantir que os grupos sejam balanceados em termos de força dos jogadores ("cabeças de chave").

**Technical Details (Logic):**
1.  **Pot Classification (Seeding):** Os jogadores devem ser divididos em **Potes (Pots)** com base no seu `rank_level` (Ex: `rank_level = 5` vai para o Pote 1, `rank_level = 4` vai para o Pote 2).
2.  **Number of Groups:** O número de grupos é determinado por $N_{groups} = \text{max\_participants} / \text{players\_per\_group}$.
3.  **Random Distribution:**
    * Iterar por cada Pote.
    * Selecionar jogadores **aleatoriamente** de cada Pote.
    * Atribuir o jogador ao próximo grupo disponível (A, B, C, ...).
    * O objetivo é garantir que cada grupo tenha um jogador de cada Pote, ou o mais próximo disso, balanceando a força.
4.  **Persistence:** Inserir o resultado final do sorteio na tabela **`championship_groups`**.


#### 3.3. RF-PART-007: Display Groups

**Description:** Fornecer um *endpoint* de leitura para exibir o resultado final do sorteio, agrupado por nome.

**Technical Details:**
* **Endpoint:** `GET /api/v1/championships/{id}/groups` (Acessível a todos os usuários autenticados).
* **Data Structure:** A resposta deve ser uma lista de grupos, onde cada grupo contém a lista dos jogadores alocados, seus `team_name`, `crest_url` e `avatar_url`.

---

Podemos prosseguir com o planejamento e detalhamento da **Etapa 4: Gerenciamento de Jogos e Resultados**?