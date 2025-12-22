## 🏟️ 02_CHAMPIONSHIP_CRUD.md: Championship Configuration (CRUD)

Este módulo define o objeto principal do sistema, o Championship, e os mecanismos para criação, configuração, gerenciamento de regras de elegibilidade de times e associação de moderadores.

### 1. Data Modeling (Finalized)

Todos os nomes de campos estão em inglês para padronização.

#### 1.1. `countries` (Lookup Table)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | Internal ID. |
| `country_code` | VARCHAR(3) | UNIQUE | NOT NULL | ISO Code (e.g., "BRA", "ESP"). |
| `name` | VARCHAR(100) | UNIQUE | NOT NULL | Nome de exibição. |
| `continent` | ENUM | | NOT NULL | Valores: `ASIA`, `EUROPE`, `SOUTH_AMERICA`, etc. |
| `flag` | IMAGE | | NULLABLE | Imagem da bandeira do país. |

#### 1.2. `championship_types` (Lookup Table)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL | Internal ID. |
| `name` | VARCHAR(100) | UNIQUE | NOT NULL | Nome do tipo (ex: "World Cup"). |
| `format_type`| ENUM | | NOT NULL | Valores: `KNOCKOUT`, `GROUPS_AND_KNOCKOUT`. |
| `eligibility` | ENUM | | NOT NULL | **Regra de seleção dos times.** Valores: `COUNTRY`, `CONTINENT`, `GLOBAL_ALL`, `WORLD_CUP`. |
| `country_id` | INT | **FK** (`countries.id`) | NULLABLE | País específico (obrigatório quando `eligibility = COUNTRY`). |
| `continent` | ENUM | | NULLABLE | Continente específico (obrigatório quando `eligibility = CONTINENT`). Valores: `ASIA`, `EUROPE`, `SOUTH_AMERICA`, etc. |

**Regras de Validação:**
- **`COUNTRY`**: Requer `country_id` obrigatório, `continent` deve ser NULL.
- **`CONTINENT`**: Requer `continent` obrigatório, `country_id` deve ser NULL.
- **`GLOBAL_ALL`**: `country_id` e `continent` devem ser NULL (permite todos os times).
- **`WORLD_CUP`**: `country_id` e `continent` devem ser NULL (permite apenas times do tipo `NATIONAL_TEAM`).

#### 1.3. `teams_fc25` (Global Catalog)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | |
| `name` | VARCHAR(255) | UNIQUE | NOT NULL | Nome do time. |
| `country_id` | INT | **FK** (`countries.id`) | NOT NULL | Link para o país. |
| `type` | ENUM | | NOT NULL | Valores: `CLUB`, `NATIONAL_TEAM`. |
| `crest` | IMAGE | | NULLABLE | Imagem do escudo (crest/logo) do time. |

#### 1.4. `championships` (Main Object)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | UUID/INT | **PK** | NOT NULL | Identificador do campeonato. |
| `title` | VARCHAR(255) | | NOT NULL | Nome dado pelo Admin. |
| `admin_id` | INT | **FK** (`users.id`) | NOT NULL | ID do criador (Role `ADMIN`). |
| `type_id` | INT | **FK** (`championship_types.id`) | NOT NULL | Tipo de campeonato selecionado. |
| `format` | ENUM | | NOT NULL | Formato: `KNOCKOUT` ou `GROUPS_AND_KNOCKOUT`. |
| `max_participants`| INT | | NOT NULL | Número total de jogadores. |
| `group_rules` | JSONB/TEXT | | NULLABLE | Regras de desempate de grupos (ex: H2H). |
| `status` | ENUM | | NOT NULL | `DRAFT`, `REGISTRATION`, `IN_PROGRESS`, `FINISHED`. |
| `created_at` | TIMESTAMP | | NOT NULL | |

#### 1.5. `championship_moderators` (Associação)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `championship_id` | INT | **FK** (`championships.id`) | NOT NULL | |
| `moderator_id` | INT | **FK** (`users.id`) | NOT NULL | Usuário com a role `MODERATOR`. |
| `is_active` | BOOLEAN | | NOT NULL | Flag para ativar/desativar. |
| **Combination** | | **PK** | (`championship_id`, `moderator_id`) | |

### 2. Functional Requirements (RF-CAMP)

#### 2.1. RF-CAMP-001: Create New Championship

**Description:** Allow the user with the `ADMIN` role to create a new championship, setting key configurations.

**Technical Details:**
* **Endpoint:** `POST /api/v1/championships` (Requires `ADMIN` role).
* **Input:** `title`, `type_id`, `max_participants`.
* **Process:** Set `status` to `DRAFT`. Validate `max_participants` against format requirements (e.g., must be a power of 2 for knockout stages).

#### 2.2. RF-CAMP-003: Edit Championship Configuration

**Description:** Allow `ADMIN` or associated `MODERATOR` to modify non-structural settings of an existing championship.

**Technical Details:**
* **Endpoint:** `PUT /api/v1/championships/{championship_id}` (Requires `ADMIN` or associated `MODERATOR`).
* **Constraint:** If `championships.status` is `IN_PROGRESS` or `FINISHED`, changes to `type_id`, `format`, or `max_participants` **must be blocked** to prevent data corruption.

#### 2.3. RF-CAMP-004: Delete Championship

**Description:** Allow the championship creator (`ADMIN`) to delete the record.

**Technical Details:**
* **Endpoint:** `DELETE /api/v1/championships/{championship_id}`.
* **Constraint:** **Prohibit deletion** if `status` is `IN_PROGRESS` or `FINISHED`.
* **Database Action:** Ensure **cascading deletion** across all related tables (`championship_moderators`, `selected_teams`, `matches`, etc.).

#### 2.4. RF-CAMP-005: Invite and Manage Moderators

**Description:** Provide a mechanism for the `ADMIN` to associate an existing user as a `MODERATOR` for this championship.

**Technical Details:**
* **Endpoint (Invite):** `POST /api/v1/championships/{id}/moderators`.
* **Payload:** `{ "moderator_email": "user@google.com" }`.
* **Logic:** Look up the user by email in the `users` table and create a record in `championship_moderators`. If the user does not exist, prompt the Admin that the user needs to log in once via Auth0/Google.

#### 2.5. RF-CAMP-006: View Championship List

**Description:** Display a filtered list of championships where the authenticated user is the `ADMIN` or an active `MODERATOR`.

**Technical Details:**
* **Endpoint:** `GET /api/v1/championships`.
* **Filtering:** Use a complex JOIN query on `championships` and `championship_moderators` to include all championships relevant to the `user_id` from the JWT.

### 3. Team Eligibility and Filtering (RF-CAMP-007)

#### 3.1. RF-CAMP-007: Filter Available Teams by Eligibility Rule

**Description:** The system must dynamically filter the list of available teams for selection, based on the rules defined in `championship_types`.

**Technical Details (Backend Service):**
* **Endpoint:** `GET /api/v1/championships/{championship_id}/available-teams`.
* **Query Logic (Dynamic SQL/ORMs):**
    * Fetch `eligibility`, `country_id`, and `continent` from the championship's `type` (via `championship_types`).
    * **If `eligibility` = `COUNTRY`:** Filter `teams_fc25` by `country_id` matching the `championship_types.country_id`.
    * **If `eligibility` = `CONTINENT`:** Filter `teams_fc25` by `country_id` where the associated `countries.continent` matches `championship_types.continent`.
    * **If `eligibility` = `GLOBAL_ALL`:** Return all `teams_fc25` records (both `CLUB` and `NATIONAL_TEAM`).
    * **If `eligibility` = `WORLD_CUP`:** Filter `teams_fc25` where `type = 'NATIONAL_TEAM'` (seleções nacionais de todos os países).
* **Uniqueness Constraint:** The final list **must exclude** any team that already has a record in the `selected_teams` table for this championship.
* **Response:** Include `teams_fc25.name`, `teams_fc25.crest`, and the associated `countries.flag` for frontend display.