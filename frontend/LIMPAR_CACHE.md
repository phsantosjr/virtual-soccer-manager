# 🧹 Como Limpar o Cache do Token Auth0

## Problema

O token antigo (com algoritmo "dir") está armazenado em cache no navegador. Mesmo após configurar o audience, o token antigo continua sendo usado.

## Solução: Limpar Cache e Obter Novo Token

### Opção 1: Limpar via Console do Navegador (Mais Rápido)

1. Abra o Console do Navegador (F12)
2. Execute o seguinte código:

```javascript
// Limpar cache do Auth0
localStorage.clear()
sessionStorage.clear()

// Recarregar a página
window.location.reload()
```

### Opção 2: Limpar Manualmente

1. Abra o DevTools (F12)
2. Vá na aba **Application** (ou **Storage** no Firefox)
3. No menu lateral, expanda **Local Storage**
4. Clique no domínio do seu site (ex: `http://localhost:3000`)
5. Procure por chaves que começam com `@@auth0spajs@@`
6. Delete todas essas chaves
7. Recarregue a página (F5)

### Opção 3: Modo Anônimo/Privado

1. Abra uma janela anônima/privada (Ctrl+Shift+N ou Cmd+Shift+N)
2. Acesse `http://localhost:3000`
3. Faça login novamente

## ⚠️ IMPORTANTE: Configurar Audience Antes

Antes de limpar o cache, certifique-se de que:

### 1. API foi criada no Auth0

- Acesse [Auth0 Dashboard](https://manage.auth0.com)
- Vá em **Applications** → **APIs**
- Crie uma API com identifier: `https://vsm.app/api`

### 2. Frontend está configurado

No arquivo `.env` do frontend:
```env
VITE_AUTH0_AUDIENCE=https://vsm.app/api
```

### 3. Backend está configurado

No arquivo `.env` do backend:
```env
AUTH0_AUDIENCE=https://vsm.app/api
```

### 4. Reiniciar Servidores

- **Frontend**: Pare e reinicie (`npm run dev`)
- **Backend**: Reinicie o servidor Django

## Após Limpar o Cache

1. Faça **logout** (se estiver logado)
2. Faça **login** novamente
3. O novo token deve ter:
   - Algoritmo: `RS256` (não "dir")
   - Header com `kid`
   - Payload com `aud: "https://vsm.app/api"`

## Verificar se Funcionou

No console do navegador, após fazer login, você deve ver:

```
🔐 Auth Debug Info:
  - token payload: {
      "alg": "RS256",  // ← Deve ser RS256
      "kid": "abc123...",  // ← Deve ter kid
      "aud": "https://vsm.app/api",  // ← Deve ter audience
      ...
    }
```

Se ainda aparecer `"alg": "dir"`, verifique:
1. ✅ API foi criada no Auth0?
2. ✅ `VITE_AUTH0_AUDIENCE` está configurado no frontend?
3. ✅ Servidor frontend foi reiniciado?
4. ✅ Cache foi limpo?
5. ✅ Fez logout e login novamente?

