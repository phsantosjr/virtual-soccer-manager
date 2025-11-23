## 🖥️ 05_UI_UX_FRONTEND.md: UI/UX and Frontend Requirements

Este módulo detalha os requisitos de interface de usuário (UI), experiência de usuário (UX) e as responsabilidades do Frontend para garantir a usabilidade e a consistência do sistema.

### 1. Requisitos de Acesso e UX por Função (RF-UI-001)

O Frontend deve garantir que o acesso e as ações disponíveis sejam estritamente controlados pela **role** do usuário (`ADMIN`, `MODERATOR`, `PLAYER`), obtida via token JWT.

| Usuário (`role`) | Visão Principal (Dashboard) | Funcionalidades de Escrita/Ação | Ferramentas de Gerenciamento |
| :--- | :--- | :--- | :--- |
| **ADMIN** | Acesso a **Todos** os Campeonatos | Criação/Deleção de Campeonatos, Gestão de Moderadores, Edição de Regras. | **Edição de Placar** (RF-GAME-007), Início de Sorteios, Geração de Chaveamento. |
| **MODERATOR** | Acesso aos Campeonatos **Associados** | Cadastro de Participantes (RF-PART-001), Seleção de Times, Lançamento de Placar (RF-GAME-002). | Início de Sorteios (RF-PART-005), Geração de Chaveamento. |
| **PLAYER** | **Leitura** de Campeonatos Públicos e Participados | Edição do Próprio Perfil (`team_name`), Upload de Avatar (RF-PART-003). | Nenhuma. |

---

### 2. Fluxo de Configuração e Gestão de Participantes

#### 2.1. RF-UI-002: Fluxo de Criação de Campeonato (Multi-step Wizard)

O processo de criação de campeonato deve ser um **wizard** (assistente) de múltiplos passos, utilizando componentes modernos do Tailwind (cards, inputs flutuantes, etc.).

* **Passo 1 (Detalhes Básicos):** Seleção do `championship_type` (via dropdown) e definição do `max_participants`.
* **Passo 2 (Regras e Elegibilidade):** Exibir de forma clara as regras de **Elegibilidade**, com visualização de **bandeiras** e **nomes** dos países/continentes.
* **Passo 3 (Moderadores):** Interface de busca por e-mail para convidar e remover `MODERATORs`.

#### 2.2. RF-UI-003: UX de Cadastro de Participantes

A interface para adicionar um novo participante deve focar na eficiência e na validação em tempo real.

* **Atribuição de Rank:** Utilizar um **seletor visual** (ex: slider ou botões de 1 a 5).
* **Seleção Restrita de Time:**
    * A lista de seleção deve ser apresentada em um componente de **busca com filtros**.
    * Cada item deve exibir o **`crest_url`** e a **`flag_url`**. 
* **Contagem:** Exibir claramente o progresso da inscrição: **`X` de `max_participants`** inscritos.

---

### 3. Visualização de Competição e Jogos

#### 3.1. RF-VIS-001: Tabela de Classificação Dinâmica

A visualização da tabela (`group_standings`) deve ter um design limpo e funcional.

* **Design:** Apresentar em formato de tabela, utilizando o **`crest_url`** do time e o **`avatar_url`** do jogador.
* **Ordenação UX:** As colunas de desempate primário (`Points`, `Goal Difference`, `Goals For`) devem ter **destaque visual** para indicar a ordem de prioridade.

#### 3.2. RF-VIS-002: Visualização da Chave de Mata-Mata

A Chave de Mata-Mata (`Knockout Bracket`) deve ser um componente gráfico **reativo**.

* **Design:** Utilizar um componente de **diagrama em árvore ou *bracket*** padrão.
* **Status Visual:** Para partidas completadas, destacar o vencedor e exibir o placar final. 

#### 3.3. RF-VIS-003: Lançamento de Placar

A interface para lançar resultados deve ser rápida e segura, utilizando um *modal* ou formulário dedicado.

---

### 4. Requisitos Técnicos e Design

#### 4.1. RF-TECH-001: Framework CSS e Design Moderno

* **Biblioteca:** O desenvolvimento do Frontend deve utilizar **Tailwind CSS** para estilização.
* **Princípios de Design:** Adotar um **design moderno, *clean*** e com uso eficiente de tipografia e espaçamento, seguindo as tendências de UI/UX atuais.

#### 4.2. RF-TECH-002: Design Responsivo (Mobile First)

* **Estratégia:** O Frontend deve ser desenvolvido com uma abordagem **Mobile First**, garantindo que toda a aplicação seja totalmente funcional e esteticamente agradável em dispositivos móveis e desktop.
* **Adaptabilidade:** Componentes complexos como a **Visualização de Chaveamento** e a **Tabela de Classificação** devem ter soluções de *scroll* horizontal ou *layouts* adaptáveis (usando as *utilities* do Tailwind para *breakpoints*).

#### 4.3. RF-TECH-003: Suporte a Temas (Dark/Day Mode)

* **Funcionalidade:** O Frontend deve incluir um seletor (**toggle**) para que o usuário possa alternar entre os modos **Day (Claro)** e **Dark (Escuro)**.
* **Implementação:** Utilizar o suporte nativo do **Tailwind CSS** para o modo escuro, garantindo que todas as cores da interface (fundos, textos, cards e botões) sejam invertidas e otimizadas para o tema escolhido pelo usuário.

#### 4.4. RF-TECH-004: Consistência de Dados e Cache

* **Estratégia:** Utilizar estratégias de *cache* e revalidação (ex: React Query/SWR) para manter os dados atualizados.
* **Atualização:** Considerar um mecanismo de *polling* leve para garantir que a tabela de classificação e os *brackets* sejam atualizados rapidamente após o lançamento de placares.

---

Você pode copiar o conteúdo acima e salvar como **`05_UI_UX_FRONTEND.md`**.