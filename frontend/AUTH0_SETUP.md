# 🔐 Guia de Configuração do Auth0

Este guia explica como configurar o Auth0 para funcionar com o frontend do Virtual Soccer Manager.

## 📋 Pré-requisitos

1. Conta no Auth0 (gratuita em [auth0.com](https://auth0.com))
2. Uma aplicação criada no Auth0 Dashboard

## 🚀 Passo a Passo

### 1. Criar uma Aplicação no Auth0

1. Acesse o [Auth0 Dashboard](https://manage.auth0.com)
2. Vá em **Applications** → **Applications**
3. Clique em **Create Application**
4. Escolha:
   - **Name**: Virtual Soccer Manager (ou o nome que preferir)
   - **Application Type**: **Single Page Application**
5. Clique em **Create**

### 2. Configurar URLs de Callback e Logout

No painel da aplicação criada, vá na aba **Settings** e configure as seguintes URLs:

**⚠️ IMPORTANTE**: O campo **"Initiate Login URI"** deve ficar **VAZIO** para desenvolvimento local, pois ele requer HTTPS. Deixe esse campo em branco.

#### **Allowed Callback URLs**

Adicione as URLs onde o Auth0 pode redirecionar após o login:

```
http://localhost:3000
http://localhost:3000/
https://seu-dominio.com
https://seu-dominio.com/
```

**Para desenvolvimento local:**
```
http://localhost:3000,http://localhost:3000/
```

**Para produção:**
```
https://seu-dominio.com,https://seu-dominio.com/
```

#### **Allowed Logout URLs**

Adicione as URLs onde o Auth0 pode redirecionar após o logout:

```
http://localhost:3000/login
http://localhost:3000/
https://seu-dominio.com/login
https://seu-dominio.com/
```

**Para desenvolvimento local:**
```
http://localhost:3000/login,http://localhost:3000/
```

**Para produção:**
```
https://seu-dominio.com/login,https://seu-dominio.com/
```

#### **Allowed Web Origins**

Adicione as origens permitidas para requisições CORS:

```
http://localhost:3000
https://seu-dominio.com
```

**Para desenvolvimento local:**
```
http://localhost:3000
```

**Para produção:**
```
https://seu-dominio.com
```

#### **Allowed Origins (CORS)**

Esta é a mesma lista do **Allowed Web Origins**:

```
http://localhost:3000
https://seu-dominio.com
```

### 3. Configurar API (Opcional mas Recomendado)

**⚠️ IMPORTANTE**: A audience não é o mesmo que o domain. A audience é o **Identifier** de uma API que você cria no Auth0.

**Opção A: Deixar vazio (mais simples para começar)**
- Você pode deixar `VITE_AUTH0_AUDIENCE` vazio no `.env`
- Funciona, mas não é ideal para produção

**Opção B: Criar uma API (Recomendado)**

Se você quiser usar a API do Auth0 para obter informações do usuário e manter frontend/backend sincronizados:

1. Vá em **Applications** → **APIs**
2. Clique em **Create API**
3. Configure:
   - **Name**: Virtual Soccer Manager API
   - **Identifier**: `https://vsm.app/api` (ou qualquer URI única, ex: `https://virtual-soccer-manager/api`)
   - **Signing Algorithm**: RS256
4. Anote o **Identifier** - este será o valor de `VITE_AUTH0_AUDIENCE`
5. **IMPORTANTE**: Use o mesmo identifier no backend também!

### 4. Configurar Roles (Importante)

Para que o sistema funcione corretamente com as permissões, você precisa configurar roles no Auth0:

1. Vá em **User Management** → **Roles**
2. Crie as seguintes roles:
   - `ADMIN`
   - `MODERATOR`
   - `PLAYER`

3. Atribua roles aos usuários:
   - Vá em **User Management** → **Users**
   - Selecione um usuário
   - Vá na aba **Roles**
   - Atribua a role apropriada

### 5. Configurar Custom Claims para Roles

Para que as roles apareçam no token JWT, você precisa criar uma Action ou Rule no Auth0:

#### Opção A: Usando Actions (Recomendado - Auth0 Dashboard)

1. Vá em **Actions** → **Flows** → **Login**
2. Clique em **+ Create Action**
3. Escolha **Build Custom**
4. Dê um nome (ex: "Add Roles to Token")
5. Cole o seguinte código:

```javascript
exports.onExecutePostLogin = async (event, api) => {
  const namespace = 'https://vsm.app';
  
  if (event.authorization) {
    api.idToken.setCustomClaim(`${namespace}/roles`, event.authorization.roles);
    api.accessToken.setCustomClaim(`${namespace}/roles`, event.authorization.roles);
  }
};
```

6. Clique em **Deploy**
7. Volte para o Flow e arraste a Action para o fluxo
8. Clique em **Apply**

#### Opção B: Usando Rules (Legado)

1. Vá em **Authentication** → **Rules**
2. Clique em **Create Rule**
3. Escolha **Empty Rule**
4. Dê um nome (ex: "Add Roles to Token")
5. Cole o seguinte código:

```javascript
function (user, context, callback) {
  const namespace = 'https://vsm.app';
  const assignedRoles = (context.authorization || {}).roles;
  
  context.idToken[namespace + '/roles'] = assignedRoles;
  context.accessToken[namespace + '/roles'] = assignedRoles;
  
  callback(null, user, context);
}
```

6. Clique em **Save Changes**

### 6. Obter Credenciais

No painel da aplicação, na aba **Settings**, você encontrará:

- **Domain**: `seu-dominio.auth0.com` → Use como `VITE_AUTH0_DOMAIN`
- **Client ID**: Um ID longo → Use como `VITE_AUTH0_CLIENT_ID`
- **Client Secret**: Não é necessário para SPAs (Single Page Applications)

### 7. Configurar Variáveis de Ambiente

No arquivo `.env` do frontend:

```env
VITE_AUTH0_DOMAIN=seu-dominio.auth0.com
VITE_AUTH0_CLIENT_ID=seu-client-id-aqui
VITE_AUTH0_AUDIENCE=https://vsm.app/api
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

**Nota**: O `VITE_AUTH0_AUDIENCE` deve ser o mesmo **Identifier** configurado na API do Auth0 (passo 3), ou pode ser deixado vazio se você não criar uma API.

## ✅ Verificação

Após configurar tudo:

1. Inicie o frontend: `npm run dev`
2. Acesse `http://localhost:3000`
3. Clique em "Entrar com Google"
4. Faça login
5. Verifique se você é redirecionado de volta para o dashboard

## 🔍 Troubleshooting

### Erro: "Invalid redirect_uri"

- Verifique se a URL no **Allowed Callback URLs** está exatamente igual à URL do seu frontend
- Certifique-se de incluir tanto `http://localhost:3000` quanto `http://localhost:3000/`

### Erro: "Access denied"

- Verifique se o usuário tem uma role atribuída no Auth0
- Verifique se a Action/Rule para adicionar roles ao token está configurada corretamente

### Roles não aparecem no token

- Verifique se a Action/Rule está ativa e no fluxo correto
- Verifique se o namespace (`https://vsm.app`) está correto
- Use o [JWT.io](https://jwt.io) para decodificar o token e verificar se as roles estão presentes

### CORS Error

- Verifique se a origem está nas **Allowed Web Origins**
- Certifique-se de que não há trailing slash inconsistente

### Erro: "Object didn't pass validation for format absolute-https-uri-with-placeholders-or-empty"

Este erro ocorre no campo **"Initiate Login URI"**. 

**Solução**: Deixe esse campo **VAZIO** (em branco). Ele não é necessário para o funcionamento básico da autenticação e requer HTTPS mesmo em desenvolvimento.

- O campo **"Initiate Login URI"** é diferente dos campos de Callback e Logout
- Ele é usado apenas para iniciar login a partir de links externos
- Para desenvolvimento local, simplesmente deixe-o vazio

## 📚 Recursos Adicionais

- [Documentação Auth0 React SDK](https://auth0.com/docs/quickstart/spa/react)
- [Auth0 Dashboard](https://manage.auth0.com)
- [JWT.io - Para decodificar tokens](https://jwt.io)

