# 🔧 Troubleshooting - Problemas Comuns

## ❌ Problema: Botão "Entrar com Google" não redireciona para Auth0

### Possíveis Causas e Soluções:

#### 1. **Variável de Ambiente com Valor Placeholder**

**Sintoma**: O botão não faz nada ou volta para a página de login.

**Solução**: Verifique o arquivo `.env` e certifique-se de que:

```env
VITE_AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
VITE_AUTH0_CLIENT_ID=WYc45rlLAPJ8df1uYFiHBKzAi2WG5cz9
VITE_AUTH0_AUDIENCE=                    # Deixe vazio OU use o identifier da API
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

**⚠️ IMPORTANTE**: Se `VITE_AUTH0_AUDIENCE` estiver com `your-auth0-audience`, mude para vazio (`VITE_AUTH0_AUDIENCE=`).

#### 2. **Callback URL não configurada no Auth0**

**Sintoma**: Erro "Invalid redirect_uri" no console.

**Solução**: No Auth0 Dashboard:
- Vá em **Applications** → Sua Aplicação → **Settings**
- Em **Allowed Callback URLs**, adicione:
  ```
  http://localhost:3000
  http://localhost:3000/
  ```
- Clique em **Save Changes**

#### 3. **Console do Navegador mostra erros**

**Como verificar**:
1. Abra o DevTools (F12)
2. Vá na aba **Console**
3. Procure por erros em vermelho
4. Procure por mensagens que começam com `🔐` ou `❌`

**Erros comuns**:
- `Invalid redirect_uri`: Verifique as URLs no Auth0 Dashboard
- `Invalid client_id`: Verifique se o Client ID está correto
- `Network error`: Verifique se o servidor está rodando

#### 4. **Servidor não reiniciado após mudanças no .env**

**Sintoma**: Mudanças no `.env` não estão sendo aplicadas.

**Solução**: 
1. Pare o servidor (Ctrl+C)
2. Reinicie: `npm run dev`
3. **Importante**: Variáveis de ambiente do Vite só são carregadas na inicialização

#### 5. **Cache do navegador**

**Sintoma**: Comportamento estranho mesmo após corrigir configurações.

**Solução**:
1. Limpe o cache do navegador (Ctrl+Shift+Delete)
2. Ou use modo anônimo/privado
3. Ou limpe o localStorage:
   ```javascript
   // No console do navegador:
   localStorage.clear()
   ```

## 🔍 Como Debugar

### 1. Verificar Variáveis de Ambiente

No console do navegador, execute:
```javascript
console.log('Domain:', import.meta.env.VITE_AUTH0_DOMAIN)
console.log('Client ID:', import.meta.env.VITE_AUTH0_CLIENT_ID)
console.log('Audience:', import.meta.env.VITE_AUTH0_AUDIENCE)
```

### 2. Verificar Configuração do Auth0Provider

No código, adicione logs temporários em `src/main.tsx`:
```typescript
console.log('Auth0 Config:', {
  domain: auth0Domain,
  clientId: auth0ClientId,
  audience: auth0Audience || '(vazio)',
})
```

### 3. Verificar Erros do Auth0

No componente Login, os erros já são logados no console. Procure por:
- `❌ Auth0 Error:`
- `❌ Login error:`

## ✅ Checklist de Verificação

Antes de reportar um problema, verifique:

- [ ] Arquivo `.env` existe e está na pasta `frontend/`
- [ ] `VITE_AUTH0_DOMAIN` está correto (sem espaços extras)
- [ ] `VITE_AUTH0_CLIENT_ID` está correto
- [ ] `VITE_AUTH0_AUDIENCE` está vazio OU com um identifier válido (não `your-auth0-audience`)
- [ ] Servidor foi reiniciado após mudanças no `.env`
- [ ] URLs estão configuradas no Auth0 Dashboard:
  - [ ] Allowed Callback URLs: `http://localhost:3000,http://localhost:3000/`
  - [ ] Allowed Logout URLs: `http://localhost:3000/login,http://localhost:3000/`
  - [ ] Allowed Web Origins: `http://localhost:3000`
- [ ] Console do navegador não mostra erros
- [ ] Network tab não mostra requisições falhando

## 📞 Se o Problema Persistir

1. Abra o DevTools (F12)
2. Vá na aba **Network**
3. Tente fazer login novamente
4. Procure por requisições que falharam (em vermelho)
5. Clique na requisição e veja a resposta
6. Copie os erros e informações relevantes

## 🐛 Erros Comuns e Soluções

### "Invalid redirect_uri"
- **Causa**: URL não está nas Allowed Callback URLs do Auth0
- **Solução**: Adicione `http://localhost:3000` e `http://localhost:3000/` no Auth0 Dashboard

### "Invalid client_id"
- **Causa**: Client ID incorreto ou não existe
- **Solução**: Verifique o Client ID no Auth0 Dashboard e no `.env`

### "Access denied"
- **Causa**: Usuário não tem permissão ou configuração incorreta
- **Solução**: Verifique se o usuário existe no Auth0 e se as roles estão configuradas

### Página fica em branco após login
- **Causa**: Erro no processamento do callback
- **Solução**: Verifique o console do navegador para erros específicos

