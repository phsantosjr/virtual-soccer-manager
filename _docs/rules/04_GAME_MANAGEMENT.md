## ⚽ 04_GAME_MANAGEMENT.md: Game and Results Management

Este módulo é responsável por gerar as partidas a partir do sorteio, permitir o lançamento de placares e calcular as pontuações e classificações de grupo.

### 1. Data Modeling (Etapa 4)

#### 1.1. `matches` (Scheduled Matches)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | Match identifier. |
| `championship_id`| INT | **FK** (`championships.id`) | NOT NULL | Championship ID. |
| `group_name` | VARCHAR(10) | NULLABLE | Group identifier (e.g., "A"). NULL for Knockout stages. |
| `player_home_id` | INT | **FK** (`players.id`) | NOT NULL | Home Player/Team. |
| `player_away_id` | INT | **FK** (`players.id`) | NOT NULL | Away Player/Team. |
| `round_number` | INT | | NOT NULL | Round number (1, 2, 3...) within the Stage. |
| `stage` | ENUM | | NOT NULL | Values: `GROUP_STAGE`, `ROUND_OF_16`, `QUARTER_FINALS`, `SEMI_FINALS`, `FINAL`. |
| `status` | ENUM | | NOT NULL | Values: `SCHEDULED`, `COMPLETED`, `CANCELED`. |
| `scheduled_time` | TIMESTAMP | | NULLABLE | Date and time for the match. |

#### 1.2. `match_results` (Match Outcomes)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `match_id` | INT | **PK/FK** (`matches.id`) | NOT NULL | Primary and Foreign Key (1:1 relationship with `matches`). |
| `score_home` | INT | | NOT NULL | Goals scored by the Home team. |
| `score_away` | INT | | NOT NULL | Goals scored by the Away team. |
| `is_walkover` | BOOLEAN | | NOT NULL | True if winner was decided by default (W.O.). |
| `reported_by_id` | INT | **FK** (`users.id`) | NOT NULL | User who entered the result. |
| `reported_at` | TIMESTAMP | | NOT NULL | Timestamp of result entry. |

#### 1.3. `group_standings` (Calculated Table)

| Field | Type | Key/Index | Constraints | Details |
| :--- | :--- | :--- | :--- | :--- |
| `id` | INT | **PK** | NOT NULL, Auto-Increment | |
| `championship_id`| INT | **FK** (`championships.id`) | NOT NULL | |
| `group_name` | VARCHAR(10) | | NOT NULL | Group identifier. |
| `player_id` | INT | **FK** (`players.id`) | NOT NULL | Player/Team in the group. |
| `played` | INT | | NOT NULL | Games Played. |
| `wins` | INT | | NOT NULL | Wins (3 pts). |
| `draws` | INT | | NOT NULL | Draws (1 pt). |
| `losses` | INT | | NOT NULL | Losses (0 pts). |
| `goals_for` | INT | | NOT NULL | Goals For (GP). |
| `goals_against`| INT | | NOT NULL | Goals Against (GC). |
| `goal_difference`| INT | | NOT NULL | Goal Difference (SG). |
| `points` | INT | | NOT NULL | Total Points. |
| **Combination** | | **UNIQUE** | (`championship_id`, `group_name`, `player_id`) | |

---

### 2. Functional Requirements (RF-GAME)

#### 2.1. RF-GAME-001: Automatic Group Match Generation

**Description:** Generate all necessary matches for the `GROUP_STAGE` after the draw is complete.

**Technical Details:**
* **Trigger:** Executed automatically after a successful `POST /api/v1/championships/{id}/draw-groups` (RF-PART-005).
* **Logic:** For every group created in `championship_groups`, generate matches so that every player plays against every other player in that group **once**.
* **Persistence:** Insert records into the **`matches`** table with `stage = GROUP_STAGE` and `status = SCHEDULED`.

#### 2.2. RF-GAME-002: Match Result Entry

**Description:** Allow an **`ADMIN`** or **`MODERATOR`** to submit the final score of a scheduled match.

**Technical Details:**
* **Endpoint:** `POST /api/v1/matches/{match_id}/result` (Requires `ADMIN` or `MODERATOR`).
* **Payload:** `{ "score_home": 3, "score_away": 1, "is_walkover": false }`.
* **Process:**
    1.  Validate that `matches.status` is `SCHEDULED`.
    2.  Insert the score into **`match_results`**.
    3.  Update **`matches.status`** to **`COMPLETED`**.
    4.  **Critical Trigger:** If `stage = GROUP_STAGE`, trigger the **Score Calculation Service (RF-GAME-003)**.

#### 2.3. RF-GAME-003: Score Calculation and Standings Update

**Description:** Automatically calculate points and update the group standings immediately after a group match result is entered.

**Technical Details (Service Logic):**
* **Rules:** Apply standard scoring rules: **Win = 3 points**, **Draw = 1 point**, **Loss = 0 points**.
* **Update Process:**
    1.  Determine the outcome for both players based on the scores.
    2.  Update the records in **`group_standings`** for both players by adding the new stats: `played` (+1), `goals_for`, `goals_against`, and recalculating `wins`, `draws`, `losses`, `goal_difference`, and `points`.

#### 2.4. RF-GAME-004: Dynamic Group Standings Display

**Description:** Provide an endpoint to fetch the dynamically calculated group standings, correctly sorted by tie-breaker rules.

**Technical Details:**
* **Endpoint:** `GET /api/v1/championships/{id}/group-standings/{group_name}` (Public read access).
* **Primary Ordering:** Order the results from **`group_standings`** using the standard tie-breakers:
    1.  **`points`** (Descending).
    2.  **`goal_difference`** (Descending).
    3.  **`goals_for`** (Descending).
    4.  **`wins`** (Descending).

#### 2.5. RF-GAME-005: Knockout Bracket Generation

**Description:** Generate the bracket for the elimination stage (e.g., Round of 16) based on the final group standings.

**Technical Details:**
* **Endpoint:** `POST /api/v1/championships/{id}/generate-knockout` (Requires `ADMIN` or `MODERATOR`).
* **Pre-Check:** All matches where `stage = GROUP_STAGE` must have `status = COMPLETED`.
* **Logic:**
    1.  Identify the 1st and 2nd place players from each group.
    2.  Generate the initial pairings for the next **`stage`** (e.g., 1A vs 2B).
    3.  Insert new records into the **`matches`** table with the respective `stage` (e.g., `ROUND_OF_16`) and `status = SCHEDULED`.

#### 2.6. RF-GAME-006: Knockout Advancement (Progression)

**Description:** Automatically determine the winner of a knockout match and generate the next match in the bracket.

**Technical Details:**
* **Trigger:** Executed automatically after a knockout match result is entered (RF-GAME-002).
* **Logic:**
    1.  Identify the winner.
    2.  Identify the `matches.id` of the subsequent match (e.g., the corresponding Quarter-Final).
    3.  Update the `player_home_id` or `player_away_id` of the subsequent match with the ID of the winner.
    4.  **Handling Draws:** If a knockout match ends in a draw, require additional input (e.g., penalty shootout score) to determine the winner before advancing.

#### 2.7. RF-GAME-007: Result Editing and Recalculation (Audit)

**Description:** Allow only the **`ADMIN`** to edit an existing match result and ensure the corresponding group standings are correctly recalculated.

**Technical Details:**
* **Endpoint:** `PUT /api/v1/matches/{match_id}/result` (Requires `ADMIN` role).
* **Recalculation Flow:**
    1.  **Reversion:** The service must first **reverter** o impacto do placar antigo nos `group_standings`.
    2.  Update the placar in **`match_results`**.
    3.  If `stage = GROUP_STAGE`, run the **Score Calculation Service (RF-GAME-003)** again with the new result.
    4.  **Auditoria:** O resultado original, o novo resultado e o `user_id` do `ADMIN` que realizou a mudança devem ser registrados em uma tabela de **`audit_logs`** separada.

---

Agora que temos o detalhamento do módulo de jogos, qual o próximo passo? Sugiro avançarmos para a **Etapa 5: Módulo de UI/UX e Frontend**.