## 🏆 07_KNOCKOUT_LOGIC.md: Standing Rules and Dynamic Knockout Generation

Este documento descreve a lógica algorítmica para classificar equipes e gerar automaticamente as chaves de mata-mata (knockout) no Virtual Soccer Manager, adaptando-se dinamicamente ao tamanho do campeonato.

### 1. Critérios de Desempate (Fase de Grupos)

O sistema deve calcular a posição dos times dentro de cada grupo (`group_standings`) seguindo a ordem rigorosa abaixo (Baseado no padrão FIFA):

1.  **Pontos Ganhos:** (3 por vitória, 1 por empate, 0 por derrota).
2.  **Saldo de Gols (SG):** Gols marcados menos gols sofridos em todos os jogos do grupo.
3.  **Gols Pró (GP):** Total de gols marcados em todos os jogos do grupo.
4.  **Confronto Direto:** Pontos ganhos no jogo entre as equipes empatadas.
5.  **Fair Play Score:** Sistema de pontos por cartões (Amarelo -1, Vermelho -3). *Opcional conforme Módulo 04.*
6.  **Sorteio Aleatório:** Caso o empate persista.

---

### 2. Dimensionamento Dinâmico do Mata-Mata

O algoritmo deve determinar a fase inicial do mata-mata com base no número total de participantes do campeonato (`max_participants`). O sistema sempre buscará a potência de 2 mais próxima para garantir chaves perfeitas.

| Total de Times (N) | Times Classificados (K) | Fase Inicial do Mata-Mata |
| :--- | :--- | :--- |
| **8 times** | 4 times | Semifinais |
| **16 times** | 8 times | Quartas de Final |
| **32 times** | 16 times | Oitavas de Final |
| **64 times** | 32 times | Dezesseis-avos de Final |

**Regra de Ouro:** Em qualquer configuração, os **2 primeiros colocados** de cada grupo avançam para o mata-mata.

---

### 3. Algoritmo de Geração de Chaves (The Cross-Over)

Para evitar que times do mesmo grupo se enfrentem imediatamente e para premiar os primeiros colocados, o sistema deve seguir a lógica de **Cruzamento de Grupos Adjacentes**.

#### 3.1. Lógica de Pareamento
Os grupos são pareados em duplas (A com B, C com D, E com F, etc.).
* **Jogo 1:** 1º Lugar Grupo [X]  vs  2º Lugar Grupo [X+1]
* **Jogo 2:** 1º Lugar Grupo [X+1]  vs  2º Lugar Grupo [X]

#### 3.2. Exemplo: Oitavas de Final (32 times / 8 grupos)
* Chave Superior: (A1 vs B2), (C1 vs D2), (E1 vs F2), (G1 vs H2)
* Chave Inferior: (B1 vs A2), (D1 vs C2), (F1 vs E2), (H1 vs G2)

---

### 4. Regras de Integridade e Validação (Anti-Erro)

Ao gerar a tabela `matches` para o mata-mata, o Backend deve validar:

1.  **Impossibilidade de Autojogo:** O sistema deve lançar um erro se `home_team_id == away_team_id`.
2.  **Proteção de Reencontro:** O algoritmo deve garantir que o 1º e o 2º colocado do **mesmo grupo** fiquem em **lados opostos da chave**, de modo que eles só possam se enfrentar novamente na **Final**.
3.  **Unicidade de Partida:** Um time não pode estar em dois jogos diferentes na mesma fase (ex: Quartas de Final).
4.  **Impedimento de Jogos Repetidos:** Validar se a partida gerada já não existiu na fase de grupos (o cruzamento 1º vs 2º de grupos diferentes garante isso nativamente).

---

### 5. Implementação Técnica (Backend)

* **Trigger:** A função de geração do mata-mata deve ser disparada quando o status do campeonato mudar para `GROUPS_FINISHED` (todos os jogos de grupo com placar lançado).
* **Atomicidade:** A criação de todos os jogos da fase de mata-mata deve ocorrer em uma única transação de banco de dados.
* **Placeholder de Times:** Para as fases seguintes (Semi, Final), os jogos devem ser criados com os campos de time como `NULL` ou referenciando os IDs das partidas anteriores (`parent_match_id`), aguardando a definição do vencedor.

---