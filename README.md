# ⚽ Virtual Soccer Manager (VSM)

## Visão Geral do Projeto

O **Virtual Soccer Manager (VSM)** é um sistema de gerenciamento de campeonatos online robusto e escalável, projetado especificamente para torneios de simulação de futebol (como EA FC 25), focado em dar aos administradores (Admin) e moderadores (Moderator) ferramentas poderosas para configurar, gerenciar participantes, gerar sorteios balanceados e registrar placares em tempo real.

O sistema suporta tanto o formato de **Grupos e Mata-Mata** quanto o formato **Mata-Mata Simples**, lidando automaticamente com o cálculo de classificação, desempates e progressão de chaves.

## ✨ Principais Funcionalidades

O VSM é dividido em módulos que cobrem todo o ciclo de vida de um campeonato:

### 1. Configuração Inteligente (Módulo 02)
* **Gestão de Tipos:** Criação de regras de campeonato pré-definidas (ex: "Copa do Mundo", "Liga Nacional").
* **Elegibilidade Automática:** Filtra a seleção de times de acordo com a regra do campeonato (ex: apenas times de países específicos ou continentes).
* **Gestão de Acesso:** Ferramenta para convidar e remover Moderadores por campeonato.

### 2. Gestão de Participantes e Sorteio (Módulo 03)
* **Cadastro Simplificado:** Cadastro de jogadores com atribuição de **Nível de Rank (Seed)** para balanceamento.
* **Seleção Única de Time:** Garante que cada time do catálogo (`teams_fc25`) seja escolhido por apenas um participante.
* **Sorteio de Grupos Balanceado:** Algoritmo assíncrono que utiliza o Nível de Rank dos jogadores para distribuir os participantes nos grupos de forma justa.

### 3. Jogos e Resultados (Módulo 04)
* **Geração Automática de Jogos:** Cria todas as partidas da Fase de Grupos imediatamente após o sorteio.
* **Cálculo de Classificação:** Serviço automático que recalcula pontos, saldo de gols e todas as estatísticas (`group_standings`) em tempo real após o lançamento de cada placar.
* **Progressão de Chaveamento:** Geração automática das fases de Mata-Mata (Oitavas, Quartas, Semi) e avanço do vencedor para a próxima rodada.

## 🛠️ Stack Tecnológica

O VSM foi construído com uma arquitetura robusta e escalável, conforme detalhado no módulo de infraestrutura (`06_INFRASTRUCTURE_DEPLOYMENT.md`).

| Componente | Tecnologia | Detalhe |
| :--- | :--- | :--- |
| **Backend** | **Django 5.2 (Python)** | API RESTful com Django Rest Framework. |
| **Banco de Dados** | **PostgreSQL** | Utilizado para alta integridade transacional e suporte a tipos avançados. |
| **Assíncrono/Jobs** | **Celery + Redis** | Para sorteios e geração de partidas sem bloquear a API. |
| **Autenticação** | **Auth0 + JWT** | Controle de acesso baseado em Roles (`ADMIN`, `MODERATOR`, `PLAYER`). |
| **Armazenamento** | **AWS S3 Compatible** | Para hospedar escudos de times, bandeiras e avatares de jogadores. |

## 🔑 Autenticação e Autorização

O sistema utiliza **Auth0** como provedor de identidade, integrando o **Login Google** para facilitar o acesso. A autorização é baseada em **JSON Web Tokens (JWT)**, garantindo que o acesso aos recursos e ações seja estritamente controlado pelas roles definidas (RF-UI-001).

## 🚀 Como Executar o Projeto

*(Esta seção deve ser preenchida com instruções específicas de `docker-compose up` ou a configuração do seu ambiente local, após a primeira fase de implementação.)*

1.  Clone o repositório:
    ```bash
    git clone [https://github.com/seu-usuario/virtual-soccer-manager.git](https://github.com/seu-usuario/virtual-soccer-manager.git)
    cd virtual-soccer-manager
    ```
2.  Crie e configure o arquivo de variáveis de ambiente (`.env`):
    * `SECRET_KEY=...`
    * `DATABASE_URL=postgres://user:password@db:5432/vsm_db`
    * `AUTH0_DOMAIN=...`
    * `AWS_S3_BUCKET_NAME=...`
3.  Execute a aplicação usando Docker Compose:
    ```bash
    docker-compose up --build
    ```

A API estará disponível em `http://localhost:8000`.
O Frontend estará disponível em `http://localhost:3000`.