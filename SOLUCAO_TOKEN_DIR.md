# 🔧 Solução: Token "dir" (Direct Algorithm)

## Problema Identificado

O erro `Token header missing "kid" (Key ID)` ocorre porque o Auth0 está retornando um token com algoritmo **"dir"** (direct/symmetric) ao invés de **RS256** (asymmetric).

Isso acontece quando:
- O token é solicitado **sem audience**
- Não há uma API configurada no Auth0
- O Auth0 retorna um token direto (não um JWT RS256)

## ✅ Solução Recomendada: Criar API no Auth0

### Passo 1: Criar API no Auth0

1. Acesse o [Auth0 Dashboard](https://manage.auth0.com)
2. Vá em **Applications** → **APIs**
3. Clique em **Create API**
4. Configure:
   - **Name**: `Virtual Soccer Manager API`
   - **Identifier**: `https://vsm.app/api` (ou qualquer URI única)
   - **Signing Algorithm**: `RS256`
5. Clique em **Create**

### Passo 2: Configurar Frontend

No arquivo `.env` do frontend:

```env
VITE_AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
VITE_AUTH0_CLIENT_ID=WYc45rlLAPJ8df1uYFiHBKzAi2WG5cz9
VITE_AUTH0_AUDIENCE=https://vsm.app/api
VITE_API_BASE_URL=http://localhost:8111/api/v1
```

**⚠️ IMPORTANTE**: Use o mesmo **Identifier** que você configurou na API do Auth0.

### Passo 3: Configurar Backend

No arquivo `.env` do backend:

```env
AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
AUTH0_AUDIENCE=https://vsm.app/api
```

**⚠️ IMPORTANTE**: O `AUTH0_AUDIENCE` deve ser **exatamente igual** ao identifier da API no Auth0.

### Passo 4: Reiniciar Aplicações

1. **Frontend**: Pare e reinicie (`npm run dev`)
2. **Backend**: Reinicie o servidor Django
3. **Faça logout e login novamente** no frontend para obter um novo token

## 🔍 Como Verificar se Funcionou

### 1. Verificar o Token no Console

Após fazer login, no console do navegador você deve ver:

```
🔐 Auth Debug Info:
  - token payload: {
      "alg": "RS256",  // ← Deve ser RS256, não "dir"
      "kid": "abc123...",  // ← Deve ter kid
      ...
    }
```

### 2. Decodificar o Token

1. Copie o token do console
2. Acesse [jwt.io](https://jwt.io)
3. Cole o token
4. Verifique:
   - **Header** deve ter `"alg": "RS256"` e `"kid": "..."`
   - **Payload** deve ter `"aud": "https://vsm.app/api"`

### 3. Testar Requisição

Após configurar, faça uma requisição e verifique:
- ✅ Não deve mais dar erro 403
- ✅ O token deve ter `kid` no header
- ✅ O algoritmo deve ser `RS256`

## ⚠️ Por que isso é importante?

- **Tokens "dir"** são simétricos e não são adequados para APIs
- **Tokens RS256** são assimétricos e mais seguros
- **Tokens com audience** garantem que o token foi emitido para sua API específica
- **Tokens com kid** permitem validação usando JWKS (chaves públicas)

## 📝 Resumo

1. ✅ Criar API no Auth0 com identifier `https://vsm.app/api`
2. ✅ Configurar `VITE_AUTH0_AUDIENCE=https://vsm.app/api` no frontend
3. ✅ Configurar `AUTH0_AUDIENCE=https://vsm.app/api` no backend
4. ✅ Reiniciar aplicações
5. ✅ Fazer logout e login novamente

Após isso, o token será RS256 com `kid` e funcionará corretamente!

