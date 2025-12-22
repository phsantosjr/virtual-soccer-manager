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

**Description:** Implementar um algoritmo de sorteio que utilize o **`rank_level`** para garantir que os grupos sejam balanceados em termos de força dos jogadores ("cabeças de chave") e em tamanho.

**Technical Details (Logic):**

1.  **Pot Classification (Seeding):** Os jogadores devem ser divididos em **Potes (Pots)** com base no seu `rank_level` (Ex: `rank_level = 5` vai para o Pote 1, `rank_level = 4` vai para o Pote 2, etc.).

2.  **Group Size Calculation:**
    * **Target:** 4 jogadores por grupo (configurável).
    * **Cálculo do número de grupos:**
      * Se `max_participants` é divisível por `players_per_group`: 
        * $N_{groups} = \frac{\text{max\_participants}}{\text{players\_per\_group}}$
        * Todos os grupos terão exatamente `players_per_group` jogadores.
      * Caso contrário:
        * $N_{groups} = \lceil \frac{\text{max\_participants}}{\text{players\_per\_group}} \rceil$
        * Distribuição balanceada: alguns grupos terão $\lfloor \frac{\text{max\_participants}}{N_{groups}} \rfloor + 1$ jogadores, outros terão $\lfloor \frac{\text{max\_participants}}{N_{groups}} \rfloor$.
    * **Exemplos:**
      * 8 jogadores → 2 grupos de 4 jogadores cada.
      * 10 jogadores → 3 grupos (4, 3, 3 jogadores).
      * 12 jogadores → 3 grupos de 4 jogadores cada.

3.  **Balanced Distribution Algorithm:**
    * Para cada Pote (ordenado por `rank_level` descendente):
      * Embaralhar aleatoriamente os jogadores do pote.
      * Calcular quantos jogadores de cada pote cada grupo deve receber:
        * $players\_per\_group\_from\_pot = \lfloor \frac{pot\_size}{N_{groups}} \rfloor$
        * $remainder = pot\_size \bmod N_{groups}$
        * Os primeiros `remainder` grupos recebem um jogador extra.
      * Distribuir os jogadores de forma round-robin balanceada, garantindo que:
        * Cada grupo recebe aproximadamente a mesma quantidade de jogadores de cada pote.
        * O tamanho final de cada grupo corresponde ao tamanho alvo calculado.
    * **Validação:** Após a distribuição, verificar que cada grupo tem exatamente o número de jogadores alvo.

4.  **Persistence:** Inserir o resultado final do sorteio na tabela **`championship_groups`**.

**Benefits:**
* ✅ **Grupos balanceados em tamanho:** Todos os grupos têm o mesmo número de jogadores (quando possível).
* ✅ **Grupos balanceados em força:** Cada grupo recebe jogadores de todos os potes de forma equilibrada.
* ✅ **Distribuição justa:** Minimiza diferenças de tamanho entre grupos quando não é possível divisão perfeita.


#### 3.3. RF-PART-007: Display Groups

**Description:** Fornecer um *endpoint* de leitura para exibir o resultado final do sorteio, agrupado por nome.

**Technical Details:**
* **Endpoint:** `GET /api/v1/championships/{id}/groups` (Acessível a todos os usuários autenticados).
* **Data Structure:** A resposta deve ser uma lista de grupos, onde cada grupo contém a lista dos jogadores alocados, seus `team_name`, `crest_url` e `avatar_url`.

---

### 4. Group Stage Match Generation (RF-GAME-001)

#### 4.1. RF-GAME-001: Automatic Group Match Generation with Round-Robin Scheduling

**Description:** Gerar automaticamente todas as partidas necessárias para a fase de grupos após o sorteio ser concluído, utilizando algoritmo **Round-Robin** para distribuir os jogos em rodadas equilibradas.

**Technical Details:**

* **Trigger:** Executado automaticamente após o sucesso de `POST /api/v1/championships/{id}/draw-groups` (RF-PART-005).
* **Pre-Check:**
    1. `championships.status` deve ser `IN_PROGRESS`.
    2. Deleta todas as partidas existentes da fase de grupos do campeonato antes de criar novas (evita duplicatas).
* **Algorithm: Round-Robin Tournament**
    1. **Para cada grupo:**
        * Gera todos os pares possíveis: cada jogador joga contra todos os outros jogadores do grupo **exatamente uma vez**.
        * Total de partidas por grupo: $N_{matches} = \frac{N \times (N-1)}{2}$, onde $N$ é o número de jogadores no grupo.
    2. **Distribuição em Rodadas:**
        * Utiliza algoritmo **Round-Robin** clássico para distribuir os jogos em rodadas.
        * **Número de rodadas:** 
          * Se $N$ é par: $N_{rounds} = N - 1$
          * Se $N$ é ímpar: $N_{rounds} = N$ (um time fica de "bye" por rodada)
        * **Regra fundamental:** Cada time joga **exatamente uma vez por rodada** (quando possível).
    3. **Algoritmo de Rotação:**
        * **Rodada 1:** Emparelha times: (1 vs N), (2 vs N-1), (3 vs N-2), ...
        * **Rodadas seguintes:** Rotaciona os times (exceto o primeiro que fica fixo), movendo o último time para a segunda posição e deslocando os demais.
        * Garante que todos os confrontos sejam distribuídos de forma equilibrada.
    4. **Exemplos:**
        * **4 times (A, B, C, D):** 3 rodadas
          * Rodada 1: (A vs D), (B vs C)
          * Rodada 2: (A vs C), (D vs B)
          * Rodada 3: (A vs B), (C vs D)
        * **5 times (A, B, C, D, E):** 5 rodadas
          * Rodada 1: (B vs E), (C vs D) — A de bye
          * Rodada 2: (A vs E), (B vs C) — D de bye
          * Rodada 3: (A vs D), (E vs C) — B de bye
          * Rodada 4: (A vs C), (D vs B) — E de bye
          * Rodada 5: (A vs B), (D vs E) — C de bye
* **Persistence:** 
    * Insere registros na tabela **`matches`** com:
      * `stage = GROUP_STAGE`
      * `status = SCHEDULED`
      * `round_number` = número da rodada (1, 2, 3, ...)
      * `group_name` = identificador do grupo
* **Idempotência:** 
    * A task pode ser executada múltiplas vezes sem criar duplicatas.
    * Sempre deleta partidas existentes antes de criar novas.

**Benefits:**
* ✅ Distribuição equilibrada: todos os times jogam na mesma rodada (quando possível).
* ✅ Sem repetições: cada par de times joga apenas uma vez.
* ✅ Otimização de rodadas: minimiza o número de rodadas necessárias.
* ✅ Sem duplicatas: proteção contra execuções múltiplas da task.

---

Podemos prosseguir com o planejamento e detalhamento da **Etapa 4: Gerenciamento de Jogos e Resultados**?