## 🖥️ 05_UI_UX_FRONTEND.md: UI/UX and Frontend Requirements

Este módulo detalha os requisitos de interface de usuário (UI), experiência de usuário (UX) e as responsabilidades do Frontend para garantir a usabilidade, modernidade e a consistência do sistema.

### 1. Requisitos de Acesso e UX por Contexto (RF-UI-001)

O sistema adota uma arquitetura de permissões contextuais. Qualquer usuário autenticado pode criar um campeonato, tornando-se o **Owner** daquela instância. As funcionalidades da interface adaptam-se conforme a relação do usuário com o campeonato visualizado.

| Relação com o Campeonato | Visão Principal (Dashboard) | Funcionalidades de Escrita/Ação | Ferramentas de Gerenciamento |
| :--- | :--- | :--- | :--- |
| **OWNER / ADMIN** (Criador) | Gestão total do **seu** campeonato | Edição de Regras, Deleção do Campeonato, Gestão de Moderadores (Convites). | **Edição de Placar** (RF-GAME-007), Início de Sorteios, Geração de Chaveamento. |
| **MODERATOR** (Convidado) | Acesso aos campeonatos onde foi **associado** | Cadastro de Participantes (RF-PART-001), Seleção de Times, Lançamento de Placar (RF-GAME-002). | Início de Sorteios (RF-PART-005), Geração de Chaveamento. |
| **USUÁRIO / PLAYER** | Lista de campeonatos e botão **"Criar Novo"** | **Criação de Campeonatos**, Edição do Próprio Perfil, Upload de Avatar (RF-PART-003). | Nenhuma. |

---

### 2. Fluxo de Configuração e Gestão de Participantes

#### 2.1. RF-UI-002: Fluxo de Criação de Campeonato (Multi-step Wizard)

O processo de criação de campeonato deve ser um **wizard** (assistente) de múltiplos passos, utilizando componentes modernos do **Tailwind CSS**. Este fluxo deve estar disponível para todos os usuários logados.

* **Passo 1 (Detalhes Básicos):** Seleção do `championship_type` (dropdown) e definição do `max_participants`.
* **Passo 2 (Regras e Elegibilidade):** Exibição clara das regras de elegibilidade, com visualização de **bandeiras** e **nomes** dos países/continentes.
* **Passo 3 (Moderadores):** Interface de busca por e-mail para que o Owner possa convidar outros usuários como `MODERATORS`.

#### 2.2. RF-UI-003: UX de Cadastro de Participantes

Interface otimizada para eficiência e validação em tempo real (Feedback Visual).

* **Atribuição de Rank:** Utilizar um **seletor visual** moderno (ex: slider ou botões segmentados de 1 a 5).
* **Seleção de Time:** Componente de **busca com filtros** exibindo o **`crest_url`** (escudo) e a **`flag_url`** (país).
* **Contagem:** Barra de progresso indicando **`X` de `max_participants`** inscritos.

---

### 3. Visualização de Competição e Jogos

#### 3.1. RF-VIS-001: Tabela de Classificação Dinâmica

A visualização da tabela (`group_standings`) deve priorizar a legibilidade.

* **Design:** Formato de tabela "Zebra" com hover effects, utilizando o **`crest_url`** do time e o **`avatar_url`** do jogador.
* **Destaque de Colunas:** As colunas de desempate (`P`, `SG`, `GP`) devem ter **destaque visual** (negrito ou cor diferenciada).
* **Destaque do Time do Usuário:** Quando o usuário logado possui um time no campeonato, a linha completa da tabela de classificação correspondente ao seu time deve ser destacada visualmente:
  * **Cor da Fonte:** Verde (`text-green-600 dark:text-green-400`) para todos os valores da linha
  * **Fundo da Linha:** Verde claro (`bg-green-50 dark:bg-green-900/20`) para facilitar a identificação
  * **Aplicação:** Todas as células da linha (posição, nome do time, pontos, estatísticas) devem seguir o mesmo padrão de destaque

#### 3.2. RF-VIS-002: Visualização da Chave de Mata-Mata

Componente gráfico reativo para o `Knockout Bracket`.

* **Design:** Diagrama em árvore adaptável.
* **Interatividade:** Realçar o caminho do vencedor ao passar o mouse sobre um time.

#### 3.3. RF-VIS-003: Lançamento de Placar

Utilizar **Modais** para evitar a saída da página principal, com campos de entrada numéricos otimizados para mobile.

#### 3.4. RF-VIS-004: Destaque do Time do Usuário em Jogos

Quando o usuário logado possui um time no campeonato, todos os elementos visuais relacionados ao seu time devem ser destacados para facilitar a identificação:

* **Cards de Jogos (Group Matches):**
  * **Borda e Fundo:** Card com borda verde (`border-green-500 dark:border-green-400`) e fundo verde claro (`bg-green-50 dark:bg-green-900/20`) quando o time do usuário participa do jogo
  * **Nome do Time:** Texto em verde (`text-green-600 dark:text-green-400`) para o nome principal do participante
  * **Nome do Time Escolhido:** Texto em verde mais claro (`text-green-500 dark:text-green-400`) para o nome secundário (time escolhido)
  * **Placar:** Quando houver resultado, o placar do time do usuário deve ser exibido em verde
  
* **Cards de Mata-Mata (Knockout Matches):**
  * Aplicar o mesmo padrão de destaque verde para nomes e placares quando o time do usuário estiver participando do jogo
  
* **Lista de Participantes:**
  * A linha do participante correspondente ao usuário logado deve ter fundo verde claro e texto em verde, seguindo o mesmo padrão da tabela de classificação

* **Implementação Técnica:**
  * Utilizar o hook `useUserParticipant` para obter o ID do participante do usuário logado no campeonato
  * Comparar o `userParticipantId` com os IDs dos participantes nos matches e standings
  * Aplicar classes condicionais do Tailwind CSS baseadas na comparação

---

### 4. Requisitos Técnicos e Design

#### 4.1. RF-TECH-001: Framework CSS e Design Moderno

* **Biblioteca:** Uso obrigatório de **Tailwind CSS**.
* **Estética:** Design "Clean", minimalista e profissional. Uso de bordas arredondadas, sombras suaves e transições fluidas.

#### 4.2. RF-TECH-002: Design Responsivo (Mobile First)

* **Adaptabilidade:** Toda a aplicação deve ser funcional em telas de smartphones. 
* **Componentes Complexos:** Tabelas e Chaveamentos devem suportar *scroll* horizontal suave ou simplificação visual em telas menores.

#### 4.3. RF-TECH-003: Suporte a Temas (Dark/Day Mode)

* **Funcionalidade:** Incluir um interruptor (**toggle**) global para alternar entre os modos **Claro** e **Escuro**.
* **Implementação:** Utilizar a variante `dark:` do Tailwind CSS em todos os componentes para garantir contraste e conforto visual em ambos os modos.

#### 4.4. RF-TECH-004: Performance e Cache

* **Atualização Reativa:** Implementar React Query ou SWR para garantir que as tabelas de classificação reflitam os novos resultados sem necessidade de *refresh* manual da página.

---