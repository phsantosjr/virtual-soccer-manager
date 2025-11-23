🔒 01_AUTH_SECURITY.md: Requisitos de Autenticação e Autorização
Este documento detalha os requisitos para a implementação do módulo de segurança e autenticação, utilizando Auth0 como Provedor de Identidade (IdP) e JWT para segurança da API.

1. Requisitos Funcionais de Autenticação (RF-AUTH)
1.1. RF-AUTH-001: Login do Admin (Auth0 + Google)
Descrição: O sistema deve iniciar o fluxo de autenticação via Auth0 utilizando o social connection Google, permitindo o login exclusivo para usuários com a role ADMIN.

Detalhes Técnicos:

Frontend: Redirecionar para o endpoint de autorização do Auth0, solicitando o escopo (scopes) necessário (openid profile email).

Auth0: Configurar a regra (Rule ou Action) para verificar se o e-mail do usuário faz parte de uma lista predefinida de Admins ou se o usuário foi marcado com a role ADMIN no sistema.

Backend: Deve validar o JWT e, na rota de callback ou validação, verificar se a claim role no payload do JWT é ADMIN.

Ação de Sucesso: Emitir um token de sessão para o Frontend e redirecionar para o dashboard administrativo.

1.2. RF-AUTH-002: Login do Moderador (Auth0 + Google)
Descrição: O Moderador deve seguir o mesmo fluxo de login (Auth0 + Google) que o Admin. O acesso deve ser concedido apenas se o usuário tiver a role MODERADOR ou ADMIN.

Detalhes Técnicos:

Processo: Idêntico ao RF-AUTH-001, porém com validação da role MODERADOR ou ADMIN no Backend.

Autorização: Rotas específicas para gerenciamento de campeonatos devem verificar se o usuário logado possui a permissão de MODERADOR ou superior.

1.3. RF-AUTH-003: Geração e Validação de Token JWT
Descrição: Após o login bem-sucedido, o Frontend deve receber um JWT válido do Auth0, contendo no payload o nível de acesso (role) e o ID do usuário (auth0_id).

Detalhes Técnicos:

Auth0 Custom Claims: O Auth0 deve ser configurado para incluir uma Custom Claim ("https://campeonato-fc25.com/role") no payload do JWT com o valor da role (ADMIN, MODERADOR, ou JOGADOR), mapeada a partir da tabela Usuarios do nosso banco de dados.

Backend Middleware: Implementar um middleware para:

Validar o Issuer (iss) e a Audiência (aud) do JWT.

Verificar a expiração (exp) do token.

Validar a assinatura (signature) usando a chave pública (JWKS) do Auth0.

Extrair a role e o auth0_id e injetar no objeto de Request do servidor para uso nas rotas.

1.4. RF-AUTH-004: Logout e Revogação de Sessão
Descrição: O sistema deve oferecer uma função de logout que revogue a sessão no Frontend (limpando o token armazenado) e, idealmente, no Auth0 (single sign-out).

Detalhes Técnicos:

Frontend:

Remover o JWT armazenado (Local Storage ou Cookies).

Redirecionar para o logout endpoint do Auth0 (/v2/logout) com os parâmetros de retorno (returnTo).

Backend: Não é estritamente necessário para um sistema stateless, mas todas as chamadas subsequentes com o JWT expirado ou removido devem falhar.

1.5. RF-AUTH-005: Cadastro de Jogador Pelo Admin/Moderador
Descrição: O Admin ou Moderador deve ser capaz de registrar um Jogador na base de dados, associando um Nome de Time/Jogador e, opcionalmente, um E-mail.

Detalhes Técnicos:

Endpoint: POST /api/v1/jogadores (Requer role ADMIN ou MODERADOR).

Payload: { "nome_time": "Nome do Time", "rank": 3, "email": "opcional@email.com", "enviar_convite": true/false }

Processo: Criar um novo registro na tabela Jogadores (e opcionalmente um registro com role JOGADOR na tabela Usuarios se for enviar convite).

1.6. RF-AUTH-006: Envio de Convite para Jogador (Opcional)
Descrição: Se o flag enviar_convite for TRUE, o sistema deve disparar um e-mail para o Jogador convidando-o a se registrar no sistema.

Detalhes Técnicos:

Serviço de E-mail: Utilizar um serviço de terceiros (e.g., SendGrid, AWS SES) ou um serviço interno.

Link de Convite: O e-mail deve conter um link que inicie o fluxo de login/cadastro via Auth0 + Google.

Processo de Linkagem: O link deve levar o usuário a uma tela que o convide a logar. Após o login bem-sucedido (RF-AUTH-007), a conta Auth0 deve ser ligada ao perfil do Jogador existente.

1.7. RF-AUTH-007: Associação de Conta (Jogador Login)
Descrição: Se um Jogador logar via Auth0 + Google, o sistema deve associar a conta recém-criada (ou logada) ao seu perfil de Jogador já cadastrado na tabela Jogadores.

Detalhes Técnicos:

Endpoint: Rota de callback ou pre-login action do Auth0/Backend.

Lógica de Associação: Se o auth0_id é novo, procurar na tabela Jogadores por um registro onde o email da conta Google seja o mesmo. Se encontrado, atualizar o campo usuario_id na tabela Jogadores com o ID interno do usuário logado.

1.8. RF-AUTH-008: Acessos Restritos para Jogador Logado
Descrição: O Jogador logado deve ter acesso de leitura a todos os dados do campeonato (tabelas, resultados) e acesso de escrita apenas para seu próprio perfil (e.g., upload de avatar).

Detalhes Técnicos:

Backend Authorization:

Rotas de Leitura (GET): Permissão para ADMIN, MODERADOR, e JOGADOR.

Rotas de Escrita (POST, PUT, DELETE): Permissão apenas para ADMIN e MODERADOR.

Rota de Perfil: PUT /api/v1/perfil/avatar - Permissão para JOGADOR. O middleware deve garantir que o usuario_id na requisição corresponde ao ID do usuário no JWT.