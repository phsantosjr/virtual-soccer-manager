## ⚙️ 06_INFRASTRUCTURE_DEPLOYMENT.md: Infrastructure and Technical Stack

Este módulo define a arquitetura técnica e as tecnologias a serem utilizadas para o *backend*, banco de dados, serviços assíncronos e autenticação, garantindo a escalabilidade, segurança e desempenho do sistema.

### 1. Core Technical Stack

A seguinte pilha de tecnologias foi definida para o projeto:

| Componente | Tecnologia Escolhida | Finalidade |
| :--- | :--- | :--- |
| **Backend Framework**| **Django 5.2** (Python) | Construção rápida da API REST e ORM. |
| **Banco de Dados** | **PostgreSQL (v16)** | Durabilidade, suporte a transações complexas e tipos de dados avançados. |
| **Fila de Jobs** | **Celery** | Execução assíncrona de tarefas demoradas. |
| **Broker de Mensagens**| **Redis** | *Backend* e *Broker* para o Celery, além de caching. |
| **Autenticação (IdP)**| **Auth0 + Login Google** | Gerenciamento de Identidade, Autenticação Social e Autorização por *Roles*. |
| **Armazenamento de Arquivos** | **Compatível com AWS S3** | Hospedagem segura de mídias (Escudos, Bandeiras, Avatares). |

---

### 2. Backend Framework: Django 5.2

O Django será o alicerce da API RESTful, responsável por implementar toda a lógica de negócio (RFs 02 a 04).

#### 2.1. Requisitos e Implementação

* **API REST (Django Rest Framework - DRF):** Essencial para construir todos os *endpoints* (CRUD, Lançamento de Placar, etc.).
* **Controle de Transações:** O ORM do Django e o PostgreSQL garantirão que operações críticas como o **Lançamento de Placar e Recálculo** (RF-GAME-007) sejam tratadas como **transações atômicas** (*Atomic Transactions*).
* **Modelagem Complexa:** O modelo `championships` usará o `JSONB` do PostgreSQL para armazenar `group_rules`.

---

### 3. Database: PostgreSQL (v16)

O PostgreSQL é a escolha ideal devido ao seu robusto suporte a integridade transacional e recursos avançados.

#### 3.1. Requisitos e Implementação

* **Provisionamento Local:** O **PostgreSQL (versão 16)** será provisionado localmente usando o **Docker Compose**.
* **Integridade de Dados:** O PostgreSQL implementará todas as **Restrições de Unicidade e Chaves Estrangeiras** (Constraints e FKs) detalhadas em todos os documentos.
* **Ordenação Avançada (RF-GAME-004):** O sistema de ordenação para as tabelas de classificação (`group_standings`) será otimizado utilizando *queries* eficientes.
* **Hosting (Produção):** Em produção, deve ser utilizado um **serviço de banco de dados gerenciado em nuvem**.

---

### 4. Asynchronous Services: Celery + Redis

Tarefas que envolvem iterações complexas ou demoradas serão delegadas à fila de jobs.

#### 4.1. Requisitos e Implementação

* **Broker Provisionamento Local:** O **Redis** será provisionado localmente usando o **Docker Compose**.
* **Celery Worker:** Um ou mais processos *worker* do Celery serão responsáveis por executar as tarefas em segundo plano.
* **Uso Primário:**
    * **Sorteio de Grupos (RF-PART-006):** O algoritmo de *seeding* e distribuição deve ser executado via Celery.
    * **Geração de Partidas (RF-GAME-001):** A criação de todas as partidas da Fase de Grupos deve ser feita assincronamente.
* **Redis:** Servirá como o **Broker** e o **Backend de Resultados** para o Celery, além de caching.

#### 4.2. Docker Compose (Requisito Adicional)

Será criado um arquivo **`docker-compose.yml`** na raiz do projeto para orquestrar o ambiente de desenvolvimento, incluindo os serviços de **`postgres`** (v16) e **`redis`**, além dos serviços do **`backend`** (Django) e **`celery_worker`**.

---

### 5. Security and Authentication: Auth0 + Google

A autenticação e autorização serão delegadas a um provedor externo robusto.

#### 5.1. Requisitos e Implementação

* **Controle de Acesso por Role (RF-UI-001):** O **Auth0** gerenciará usuários e *Roles*, emitindo **JSON Web Tokens (JWTs)**. O Backend usará o JWT para permissões.
* **Autenticação Social:** A integração com o **Login Google** via Auth0.
* **Django Admin:** O acesso administrativo padrão ao `/admin` do Django usará a autenticação de sessão nativa.

---

### 6. File Storage: S3-compatible System

O armazenamento de mídia deve ser externo ao servidor da aplicação.

#### 6.1. Requisitos e Implementação

* **Hosting:** Utilizar um serviço **compatível com a API AWS S3** para garantir que os arquivos sejam acessíveis via URL pública.
* **Mídias:** O *bucket* de armazenamento hospedará: **Escudos de Time**, **Bandeiras de País** e **Avatares de Jogador**.
* **Segurança:** Configurar as permissões de acesso ao S3 adequadamente.