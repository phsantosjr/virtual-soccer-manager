# 🔍 Como Verificar se o Token está Sendo Enviado

## 1. Abra o Console do Navegador

1. Pressione `F12` ou `Ctrl+Shift+I` (Windows/Linux) ou `Cmd+Option+I` (Mac)
2. Vá na aba **Console**

## 2. Verifique os Logs de Debug

Após fazer login, você deve ver logs como:

```
🔐 Auth Debug Info:
  - isAuthenticated: true
  - isLoading: false
  - user: { ... }
  - token (primeiros 30 chars): eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
  - token length: 1234
  - token payload: { ... }
  - roles no token: ['ADMIN']
```

## 3. Verifique as Requisições HTTP

1. Vá na aba **Network** do DevTools
2. Faça uma requisição (ex: carregar a página do dashboard)
3. Clique na requisição que falhou (status 403)
4. Vá na aba **Headers**
5. Procure por **Request Headers** → **Authorization**

**O que você deve ver:**
```
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Se NÃO aparecer o header Authorization:**
- O token não está sendo enviado
- Verifique os logs no console para ver o erro

**Se aparecer o header mas ainda der 403:**
- O token está sendo enviado, mas pode estar:
  - Inválido ou expirado
  - Sem as roles necessárias
  - O backend não está validando corretamente

## 4. Verifique o Token no Console

No console, você também verá:
- `✅ Token adicionado ao header: eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...` - Token foi adicionado com sucesso
- `⚠️ Token não disponível` - Token não foi encontrado
- `❌ 403 Forbidden - Token pode estar faltando ou usuário não tem permissão` - Erro 403

## 5. Decodificar o Token Manualmente

Se quiser ver o conteúdo do token:

1. No console, copie o token completo
2. Acesse [jwt.io](https://jwt.io)
3. Cole o token no campo "Encoded"
4. Veja o payload decodificado

**O que verificar no payload:**
- `sub`: ID do usuário no Auth0
- `email`: Email do usuário
- `https://vsm.app/roles`: Array com as roles (ex: `["ADMIN"]`)
- `exp`: Data de expiração (verifique se não expirou)
- `aud`: Audience (deve corresponder ao configurado no backend)

## 6. Verificar Configuração do Backend

Certifique-se de que o backend está configurado corretamente:

1. Verifique o arquivo `.env` do backend:
   ```env
   AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
   AUTH0_AUDIENCE=  # Deve estar vazio OU corresponder ao do frontend
   ```

2. Verifique se o backend está rodando na porta correta:
   - Frontend espera: `http://localhost:8000/api/v1`
   - Se seu backend está em outra porta, atualize `VITE_API_BASE_URL` no `.env` do frontend

## 7. Problemas Comuns

### Token não está sendo enviado
- **Causa**: Usuário não está autenticado ou `getAccessTokenSilently` está falhando
- **Solução**: Verifique se você fez login e se o Auth0 está configurado corretamente

### Token está sendo enviado mas dá 403
- **Causa 1**: Token não tem audience correto
  - **Solução**: Verifique se `AUTH0_AUDIENCE` no backend corresponde ao do frontend (ou ambos vazios)
  
- **Causa 2**: Token não tem roles
  - **Solução**: Configure as roles no Auth0 e a Action/Rule para adicionar roles ao token
  
- **Causa 3**: Usuário não tem permissão para acessar o recurso
  - **Solução**: Verifique as permissões no backend (IsAuthenticated, etc.)

### Token expirado
- **Causa**: Token JWT expirou (geralmente após 24 horas)
  - **Solução**: Faça logout e login novamente

## 8. Teste Manual

Para testar manualmente se o token está funcionando:

1. No console do navegador, execute:
   ```javascript
   // Obter token
   const { getAccessTokenSilently } = await import('@auth0/auth0-react')
   // Isso não funciona diretamente, mas você pode ver o token nos logs
   ```

2. Ou use o Network tab:
   - Faça uma requisição
   - Veja o header Authorization
   - Copie o token
   - Teste em [jwt.io](https://jwt.io)

## 9. Logs Úteis

O componente `AuthDebug` adiciona logs automáticos no console. Procure por:
- `🔐 Auth Debug Info:` - Informações de autenticação
- `✅ Token adicionado ao header` - Token foi enviado
- `❌ 403 Forbidden` - Erro de permissão
- `❌ 401 Unauthorized` - Token inválido ou expirado

