## 🔐 06_LOGIN_DESIGN.md: Design da Página de Login

Este documento detalha o design, estrutura e decisões de UX/UI da página de login do Virtual Soccer Manager.

---

### 1. Visão Geral

A página de login foi projetada com um layout dividido em dois painéis, criando uma experiência visual moderna e profissional que equilibra elementos promocionais com funcionalidade prática.

**Arquivo:** `frontend/src/pages/Login.tsx`

**Tecnologias Utilizadas:**
- React com TypeScript
- Tailwind CSS para estilização
- Auth0 para autenticação
- Heroicons para ícones
- React Hot Toast para notificações

---

### 2. Estrutura do Layout

#### 2.1. Layout Dividido (Split Screen)

A página utiliza um layout de **duas colunas** que se adapta responsivamente:

- **Desktop (lg e acima):** Layout dividido 50/50
- **Mobile/Tablet:** Apenas o painel direito (formulário) é exibido

```tsx
<div className="min-h-screen flex">
  {/* Painel Esquerdo - Background Escuro */}
  <div className="hidden lg:flex lg:w-1/2 ...">
  
  {/* Painel Direito - Formulário de Login */}
  <div className="w-full lg:w-1/2 ...">
</div>
```

---

### 3. Painel Esquerdo - Área Promocional

#### 3.1. Características Visuais

- **Fundo:** Escuro (`bg-gray-900`) com gradiente (`from-gray-800 to-gray-900`)
- **Cor do Texto:** Branco e variações de cinza claro
- **Visibilidade:** Oculto em telas menores que `lg` (1024px)

#### 3.2. Componentes do Painel Esquerdo

##### 3.2.1. Logo e Branding
- **Logo:** Três ícones de seta (`ArrowRightIcon`) seguidos do texto "VIRTUAL SOCCER MANAGER"
- **Posicionamento:** Canto superior esquerdo
- **Estilo:** Texto branco, fonte semibold, tamanho `text-xl`

##### 3.2.2. Título Principal
- **Texto:** "Você está entrando no melhor gerenciador de futebol virtual"
- **Estilo:** 
  - Tamanho: `text-4xl`
  - Peso: `font-bold`
  - Espaçamento: `mb-6`
  - Altura da linha: `leading-tight`

##### 3.2.3. Subtítulo
- **Texto:** "Se surpreenda com o poder de nossa ferramenta e a qualidade de nossos serviços"
- **Estilo:**
  - Tamanho: `text-lg`
  - Cor: `text-gray-300`
  - Altura da linha: `leading-relaxed`

##### 3.2.4. Copyright
- **Texto:** "Copyright © 2025 Virtual Soccer Manager"
- **Posicionamento:** Rodapé do painel
- **Estilo:** `text-sm text-gray-400`

##### 3.2.5. Placeholder para Background Image
- **Localização:** Camada de fundo (`absolute inset-0`)
- **Função:** Área reservada para imagem de background futura
- **Indicador Visual:** Texto centralizado informando que a imagem será adicionada

---

### 4. Painel Direito - Formulário de Login

#### 4.1. Características Visuais

- **Fundo:** Branco (`bg-white`)
- **Layout:** Centralizado vertical e horizontalmente
- **Largura Máxima:** `max-w-md` (448px)
- **Padding:** `p-8`

#### 4.2. Componentes do Formulário

##### 4.2.1. Header do Formulário

**Estrutura:**
- Ícone de escudo (`ShieldCheckIcon`) em um container azul arredondado
- Título "Virtual Soccer Manager" em `text-3xl font-bold`
- Subtítulo explicativo: "Faça login usando sua conta do Google de forma segura"

**Cores:**
- Ícone: Fundo `bg-blue-600`, ícone branco
- Título: `text-gray-900`
- Subtítulo: `text-gray-600 text-sm`

##### 4.2.2. Botão "Entrar com conta do Google"

**Características:**
- Largura: `w-full`
- Cores: `bg-blue-600 hover:bg-blue-700`
- Texto: "Entrar com conta do Google", branco, `font-semibold`
- Padding: `py-3 px-4`
- Bordas: `rounded-lg`
- Transições: `transition-colors duration-200`
- Focus: Ring azul com offset
- **Funcionalidade:** Aciona `handleLogin()` que redireciona para Auth0 com autenticação via Google
- **Posicionamento:** Centralizado abaixo do header, com espaçamento `mt-8`

---

### 5. Estados e Comportamentos

#### 5.1. Estado de Carregamento

Quando `isLoading` é `true`:
- Exibe spinner centralizado
- Fundo escuro (`bg-gray-900`)
- Spinner branco com animação `animate-spin`

#### 5.2. Tratamento de Erros

- **Monitoramento:** `useEffect` observa mudanças no `error` do Auth0
- **Feedback:** Exibe toast de erro usando `react-hot-toast`
- **Mensagem:** "Erro de autenticação: {mensagem do erro}"

#### 5.3. Fluxo de Autenticação

1. Usuário clica em "Entrar com conta do Google"
2. `handleLogin()` é executado
3. Logs de debug são exibidos no console
4. `loginWithRedirect()` do Auth0 é chamado com `screen_hint: 'signup'`
5. Usuário é redirecionado para a página de autenticação do Auth0
6. Usuário seleciona/login com sua conta Google
7. Após autenticação bem-sucedida, retorna para a aplicação

---

### 6. Responsividade

#### 6.1. Breakpoints

- **Mobile/Tablet (< 1024px):**
  - Painel esquerdo oculto (`hidden lg:flex`)
  - Apenas formulário visível
  - Formulário ocupa 100% da largura

- **Desktop (≥ 1024px):**
  - Layout dividido 50/50
  - Ambos os painéis visíveis

#### 6.2. Adaptações Mobile

- Padding reduzido no formulário
- Tamanhos de fonte mantidos para legibilidade
- Botões e inputs mantêm tamanhos adequados para toque

---

### 7. Acessibilidade

#### 7.1. Elementos Implementados

- **Focus States:** Anéis de foco visíveis em todos os elementos interativos
- **Contraste:** Cores atendem requisitos de contraste (texto branco/preto sobre fundos escuros/claros)
- **Semântica HTML:** Uso adequado de elementos semânticos (`button`, `h1`, `h2`, `p`)
- **Texto Descritivo:** Botão possui texto claro indicando o método de autenticação ("Entrar com conta do Google")

#### 7.2. Melhorias Futuras

- Adicionar `aria-label` em ícones decorativos
- Implementar navegação por teclado completa
- Adicionar mensagens de erro acessíveis

---

### 8. Integração com Auth0

#### 8.1. Configuração

A página utiliza o hook `useAuth0()` do `@auth0/auth0-react`:
- `loginWithRedirect`: Função de redirecionamento
- `isLoading`: Estado de carregamento
- `error`: Objeto de erro (se houver)

#### 8.2. Variáveis de Ambiente

A função `handleLogin()` loga as seguintes variáveis (para debug):
- `VITE_AUTH0_DOMAIN`
- `VITE_AUTH0_CLIENT_ID`
- `VITE_AUTH0_AUDIENCE`

#### 8.3. Parâmetros de Autorização

```tsx
authorizationParams: {
  screen_hint: 'signup',  // Sugere mostrar opção de cadastro
}
```

---

### 9. Decisões de Design

#### 9.1. Por que Layout Dividido?

- **Experiência Visual:** Cria impacto visual e diferenciação da concorrência
- **Marketing:** Painel esquerdo permite comunicação de valor
- **Usabilidade:** Formulário isolado reduz distrações

#### 9.2. Por que Apenas Botão de Login?

- **Autenticação Externa:** Login é feito exclusivamente via Auth0 com Google OAuth
- **Simplicidade:** Interface limpa e direta, sem campos desnecessários
- **UX Otimizada:** Reduz fricção no processo de login, usuário clica e é redirecionado
- **Segurança:** Credenciais são gerenciadas pelo Auth0 e Google, não pela aplicação

#### 9.3. Cores Azuis

- **Confiança:** Azul transmite segurança e confiabilidade
- **Consistência:** Alinha com paleta de cores primárias do sistema
- **Contraste:** Azul claro sobre branco oferece boa legibilidade

---

### 10. Melhorias Futuras

#### 10.1. Funcionalidades Pendentes

- [ ] Adicionar imagem de background no painel esquerdo
- [ ] Implementar modo escuro específico para a página de login
- [ ] Adicionar animações de transição entre estados
- [ ] Considerar adicionar ícone do Google no botão de login

#### 10.2. Otimizações

- [ ] Lazy loading da imagem de background
- [ ] Otimização de bundle (code splitting)
- [ ] Melhorias de performance em dispositivos móveis

---

### 11. Referências

- **Componente:** `frontend/src/pages/Login.tsx`
- **Estilos Globais:** `frontend/src/index.css`
- **Configuração Tailwind:** `frontend/tailwind.config.js`
- **Documentação UI/UX:** `_docs/front_end/05_UI_UX_FRONTEND.md`

---

**Última Atualização:** 2025-01-XX

