## ⚙️ 06_INFRASTRUCTURE_DEPLOYMENT.md: Infrastructure and Technical Stack

Este módulo define a arquitetura técnica e as tecnologias a serem utilizadas para o *backend*, banco de dados, serviços assíncronos e autenticação, garantindo a escalabilidade, segurança e desempenho do sistema.

### 1. Core Technical Stack

A seguinte pilha de tecnologias foi definida para o projeto:

| Componente | Tecnologia Escolhida | Finalidade |
| :--- | :--- | :--- |
| **Backend Framework**| **Django 5.2** (Python) | Construção rápida da API REST e ORM. |
| **Banco de Dados** | **PostgreSQL** | Durabilidade, suporte a transações complexas e tipos de dados avançados (`JSONB` para `group_rules`). |
| **Fila de Jobs** | **Celery** | Execução assíncrona de tarefas demoradas. |
| **Broker de Mensagens**| **Redis** | *Backend* e *Broker* para o Celery, além de caching. |
| **Autenticação (IdP)**| **Auth0 + Login Google** | Gerenciamento de Identidade, Autenticação Social e Autorização por *Roles*. |
| **Armazenamento de Arquivos** | **Compatível com AWS S3** | Hospedagem segura de mídias (Escudos, Bandeiras, Avatares). |

---

### 2. Backend Framework: Django 5.2

O Django será o alicerce da API RESTful, responsável por implementar toda a lógica de negócio (RFs 02 a 04).

#### 2.1. Requisitos e Implementação

* **API REST (Django Rest Framework - DRF):** Essencial para construir todos os *endpoints* (CRUD, Lançamento de Placar, etc.) de forma rápida e segura.
* **Controle de Transações:** O ORM do Django e o PostgreSQL garantirão que operações críticas como o **Lançamento de Placar e Recálculo** (RF-GAME-007) sejam tratadas como **transações atômicas** (*Atomic Transactions*).
* **Modelagem Complexa:** O modelo `championships` usará o `JSONB` do PostgreSQL para armazenar `group_rules`, facilmente manipulável através dos campos `JSONField` do Django.

---

### 3. Database: PostgreSQL

O PostgreSQL é a escolha ideal devido ao seu robusto suporte a integridade transacional e recursos avançados.

#### 3.1. Requisitos e Implementação

* **Integridade de Dados:** O PostgreSQL implementará todas as **Restrições de Unicidade e Chaves Estrangeiras** (Constraints e FKs) detalhadas em todos os documentos.
* **Ordenação Avançada (RF-GAME-004):** O sistema de ordenação para as tabelas de classificação (`group_standings`) será otimizado utilizando *queries* eficientes que exploram a ordenação por múltiplos campos (`points` DESC, `goal_difference` DESC, etc.).
* **Hosting:** Deve ser utilizado um **serviço de banco de dados gerenciado em nuvem** para garantir *backups* automáticos, alta disponibilidade e escalabilidade.

---

### 4. Asynchronous Services: Celery + Redis

Tarefas que envolvem iterações complexas ou demoradas serão delegadas à fila de jobs, evitando que a requisição HTTP principal expire. 

#### 4.1. Requisitos e Implementação

* **Celery Worker:** Um ou mais processos *worker* do Celery serão responsáveis por executar as tarefas em segundo plano.
* **Uso Primário:**
    * **Sorteio de Grupos (RF-PART-006):** O algoritmo de *seeding* e distribuição deve ser executado via Celery.
    * **Geração de Partidas (RF-GAME-001):** A criação de todas as partidas da Fase de Grupos deve ser feita assincronamente.
* **Redis:** Servirá tanto como o **Broker** (para enfileirar tarefas) quanto como o **Backend de Resultados** (para monitorar o status do Sorteio).

---

### 5. Security and Authentication: Auth0 + Google

A autenticação e autorização serão delegadas a um provedor externo robusto.

#### 5.1. Requisitos e Implementação

* **Controle de Acesso por Role (RF-UI-001):**
    1.  O **Auth0** gerenciará os usuários e atribuirá as *Roles* (`ADMIN`, `MODERATOR`, `PLAYER`).
    2.  O Auth0 emitirá **JSON Web Tokens (JWTs)** contendo as informações da *role*.
    3.  O Backend (Django/DRF) interceptará o JWT e usará a informação da *role* para aplicar a lógica de permissão em todos os *endpoints*.
* **Autenticação Social:** A integração com o **Login Google** via Auth0 simplifica o processo de cadastro e login.
* **Django Admin:** O acesso administrativo padrão ao `/admin` do Django usará a autenticação de sessão nativa.

---

### 6. File Storage: S3-compatible System

O armazenamento de mídia deve ser externo ao servidor da aplicação.

#### 6.1. Requisitos e Implementação

* **Hosting:** Utilizar um serviço **compatível com a API AWS S3** (ou similar) para garantir que os arquivos sejam acessíveis via URL pública.
* **Mídias:** O *bucket* de armazenamento hospedará: **Escudos de Time**, **Bandeiras de País** e **Avatares de Jogador**.
* **Segurança:** Configurar o S3 para servir arquivos publicamente e garantir que as permissões de gravação sejam restritas apenas ao *backend* da aplicação.

---

O planejamento do sistema está concluído! Todos os requisitos funcionais, de dados e de infraestrutura foram detalhados.

Gostaria de finalizar o planejamento ou revisar algum dos documentos anteriores?