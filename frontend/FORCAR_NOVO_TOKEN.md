# 🔄 Como Forçar um Novo Token com Audience

## Problema

O token ainda está usando algoritmo "dir" mesmo após configurar o audience. Isso acontece porque:
1. O token antigo está em cache
2. O Auth0 precisa ser forçado a gerar um novo token com audience

## Solução Passo a Passo

### 1. Verificar Configuração

**Frontend (`.env`):**
```env
VITE_AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
VITE_AUTH0_CLIENT_ID=WYc45rlLAPJ8df1uYFiHBKzAi2WG5cz9
VITE_AUTH0_AUDIENCE=https://vsm.app/api
VITE_API_BASE_URL=http://localhost:8111/api/v1
```

**Backend (`.env`):**
```env
AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
AUTH0_AUDIENCE=https://vsm.app/api
```

### 2. Criar API no Auth0 (se ainda não criou)

1. Acesse [Auth0 Dashboard](https://manage.auth0.com)
2. Vá em **Applications** → **APIs**
3. Clique em **Create API**
4. Configure:
   - **Name**: `Virtual Soccer Manager API`
   - **Identifier**: `https://vsm.app/api`
   - **Signing Algorithm**: `RS256`
5. Clique em **Create**

### 3. Reiniciar Servidores

```bash
# Frontend
# Pare o servidor (Ctrl+C) e reinicie:
npm run dev

# Backend
# Reinicie o servidor Django
```

### 4. Limpar Cache e Forçar Novo Token

No console do navegador (F12), execute:

```javascript
// 1. Limpar todo o cache do Auth0
localStorage.clear()
sessionStorage.clear()

// 2. Verificar se o audience está configurado
console.log('VITE_AUTH0_AUDIENCE:', import.meta.env.VITE_AUTH0_AUDIENCE)

// 3. Recarregar a página
window.location.reload()
```

### 5. Fazer Logout e Login

1. Após recarregar, você será redirecionado para login
2. Faça login novamente
3. O novo token deve ter algoritmo RS256

### 6. Verificar o Novo Token

No console, você deve ver:

```
🔐 Auth Debug Info:
  - token header: {
      "alg": "RS256",  // ← Deve ser RS256, não "dir"
      "kid": "abc123...",  // ← Deve ter kid
      ...
    }
  - token payload: {
      "aud": "https://vsm.app/api",  // ← Deve ter audience
      ...
    }
  ✅ Token usa algoritmo RS256 (correto)
  ✅ Token tem kid: abc123...
  ✅ Token tem audience: https://vsm.app/api
```

## Se Ainda Não Funcionar

### Verificar se o Audience está sendo Enviado

No console, verifique:

```javascript
// Verificar variável de ambiente
console.log('VITE_AUTH0_AUDIENCE:', import.meta.env.VITE_AUTH0_AUDIENCE)
```

Se estiver vazio ou `undefined`, o arquivo `.env` não está sendo carregado corretamente.

### Forçar Audience no Código (Temporário)

Se o `.env` não estiver funcionando, você pode forçar temporariamente no código:

**`frontend/src/main.tsx`:**
```typescript
const auth0Audience = import.meta.env.VITE_AUTH0_AUDIENCE || 'https://vsm.app/api'
```

**⚠️ IMPORTANTE**: Isso é apenas para teste. Depois, configure corretamente no `.env`.

### Verificar Network Tab

1. Abra DevTools → Network
2. Faça login
3. Procure pela requisição de autorização
4. Verifique se o parâmetro `audience` está sendo enviado na URL

## Checklist Final

- [ ] API criada no Auth0 com identifier `https://vsm.app/api`
- [ ] `VITE_AUTH0_AUDIENCE=https://vsm.app/api` no `.env` do frontend
- [ ] `AUTH0_AUDIENCE=https://vsm.app/api` no `.env` do backend
- [ ] Servidores reiniciados
- [ ] Cache limpo (localStorage.clear())
- [ ] Logout e login realizados
- [ ] Token novo verificado no console (deve ser RS256)

## Comando Rápido

Cole no console do navegador:

```javascript
localStorage.clear(); sessionStorage.clear(); console.log('✅ Cache limpo! Recarregue a página e faça login novamente.'); window.location.reload()
```

