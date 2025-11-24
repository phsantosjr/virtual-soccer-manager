# 🔍 Debug de Autenticação - Erro 'kid'

## Problema: `Authentication failed: 'kid'`

Este erro indica que o token JWT não contém o campo `kid` (Key ID) no header, ou o token não é um JWT válido do Auth0.

## Possíveis Causas

### 1. Token não é um Access Token do Auth0

**Sintoma**: O token pode ser um ID token ao invés de um access token.

**Solução**: Certifique-se de que o frontend está enviando o **access token**, não o ID token.

No frontend, verifique se está usando `getAccessTokenSilently()` e não `getIdToken()`.

### 2. Token malformado ou não é um JWT

**Sintoma**: O token não está no formato JWT correto (3 partes separadas por ponto).

**Solução**: 
- Verifique o token no console do navegador
- Um JWT válido tem o formato: `header.payload.signature`
- Use [jwt.io](https://jwt.io) para decodificar e verificar

### 3. AUTH0_DOMAIN não configurado

**Sintoma**: Erro ao buscar JWKS.

**Solução**: Verifique o arquivo `.env` do backend:
```env
AUTH0_DOMAIN=dev-4djbipwizjisdqsl.us.auth0.com
```

### 4. Token não tem audience correto

**Sintoma**: Token foi gerado sem audience, mas o backend espera um.

**Solução**: 
- Se você não criou uma API no Auth0, deixe `AUTH0_AUDIENCE` vazio no backend
- Se criou uma API, use o mesmo identifier no frontend e backend

## Como Debuggar

### 1. Verificar o Token no Frontend

No console do navegador, após fazer login:

```javascript
// O componente AuthDebug já faz isso automaticamente
// Mas você pode verificar manualmente:
const token = await getAccessTokenSilently()
console.log('Token:', token)
console.log('Token parts:', token.split('.').length) // Deve ser 3
```

### 2. Decodificar o Token

1. Copie o token completo
2. Acesse [jwt.io](https://jwt.io)
3. Cole o token
4. Verifique:
   - **Header** deve conter `kid` (Key ID)
   - **Payload** deve conter `sub`, `iss`, `aud`, etc.

### 3. Verificar Logs do Backend

O código agora tem logs mais detalhados. Verifique os logs do Django para ver o erro completo.

### 4. Testar JWKS Endpoint

Teste se o endpoint JWKS está acessível:

```bash
curl https://dev-4djbipwizjisdqsl.us.auth0.com/.well-known/jwks.json
```

Deve retornar um JSON com as chaves públicas.

## Soluções Implementadas

O código foi atualizado para:

1. ✅ Validar se `AUTH0_DOMAIN` está configurado
2. ✅ Verificar se o header do token contém `kid`
3. ✅ Melhor tratamento de erros com mensagens mais específicas
4. ✅ Validação de audience apenas se configurado
5. ✅ Logs detalhados para debugging

## Próximos Passos

1. **Verifique o token no frontend**: Certifique-se de que está enviando o access token
2. **Verifique as variáveis de ambiente**: `AUTH0_DOMAIN` e `AUTH0_AUDIENCE`
3. **Teste o JWKS endpoint**: Certifique-se de que está acessível
4. **Verifique os logs**: O backend agora fornece mensagens de erro mais específicas

## Exemplo de Token Válido

Um token JWT válido do Auth0 deve ter:

**Header** (decodificado):
```json
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "abc123..."  // ← Este campo é obrigatório!
}
```

**Payload** (decodificado):
```json
{
  "sub": "auth0|123456",
  "iss": "https://dev-4djbipwizjisdqsl.us.auth0.com/",
  "aud": "https://vsm.app/api",  // ou vazio se não configurado
  "exp": 1234567890,
  "iat": 1234567890,
  ...
}
```

Se o header não contém `kid`, o token não é válido ou não é do Auth0.

