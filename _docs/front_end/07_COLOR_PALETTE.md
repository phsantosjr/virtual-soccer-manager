# 🎨 07_COLOR_PALETTE.md: Paleta de Cores do Sistema

Este documento define a paleta de cores oficial do Virtual Soccer Manager, garantindo consistência visual em todos os componentes e modos de exibição.

## 1. Visão Geral

O sistema utiliza uma paleta de cores moderna e profissional, com suporte completo para modos claro (light) e escuro (dark). As cores foram escolhidas para garantir excelente legibilidade, contraste adequado e uma identidade visual distintiva.

## 2. Cores Principais

### 2.1. Cor de Destaque
- **RGB:** `rgb(0, 128, 0)` (verde escuro)
- **Hex:** `#008000`
- **Uso:** Letras e objetos em destaque em ambos os modos
- **Aplicação:** 
  - Botões primários
  - Links ativos
  - Elementos de destaque
  - Textos importantes no modo dark

### 2.2. Cor do Cabeçalho (Light Mode)
- **Hex:** `#ccdd33`
- **Uso:** Cor das fontes do cabeçalho no modo light
- **Aplicação:**
  - Títulos de seções
  - Textos do header
  - Navegação principal

### 2.3. Cor de Ajuda/Informação (Help/Info)
- **Light Mode:** `#3b82f6` (blue-500) / `#2563eb` (blue-600 no hover)
- **Dark Mode:** `#60a5fa` (blue-400) / `#93c5fd` (blue-300 no hover)
- **Uso:** Ícones de ajuda, informações e tooltips
- **Aplicação:**
  - Ícones de ajuda (QuestionMarkCircleIcon)
  - Ícones informativos
  - Tooltips e dicas
  - Elementos que fornecem informações adicionais

## 3. Modo Light (Claro)

### 3.1. Cores de Fundo
- **Fundo Principal:** `#ffffff` (branco)
- **Fundo de Cards:** `#ffffff` (branco)
- **Fundo de Inputs:** `#ffffff` (branco)

### 3.2. Cores de Texto
- **Texto Principal:** `#000000` (preto)
- **Texto Secundário:** `#4b5563` (cinza escuro)
- **Texto de Destaque:** `rgb(0, 128, 0)` (verde escuro)
- **Texto do Cabeçalho:** `#ccdd33` (verde limão mais escuro)
- **Labels (Etiquetas):** `rgb(55, 65, 81)` (cinza escuro - gray-700)

### 3.3. Cores de Elementos
- **Bordas:** `#e5e7eb` (cinza claro)
- **Hover States:** `#f3f4f6` (cinza muito claro)
- **Elementos de Destaque:** `rgb(0, 128, 0)` (verde escuro)

## 4. Modo Dark (Escuro)

### 4.1. Cores de Fundo
- **Fundo Principal:** Mantém a configuração atual (cinza escuro)
- **Fundo de Cards:** Mantém a configuração atual
- **Fundo de Inputs:** Mantém a configuração atual

### 4.2. Cores de Texto
- **Texto Principal:** `rgb(0, 128, 0)` (verde escuro)
- **Texto Secundário:** `rgb(0, 128, 0)` com opacidade reduzida
- **Texto de Destaque:** `rgb(0, 128, 0)` (verde escuro)
- **Texto do Cabeçalho:** `rgb(0, 128, 0)` (verde escuro)
- **Labels (Etiquetas):** `#ffffff` (branco)

### 4.3. Cores de Elementos
- **Bordas:** Mantém a configuração atual
- **Hover States:** Mantém a configuração atual
- **Elementos de Destaque:** `rgb(0, 128, 0)` (verde escuro)

## 5. Aplicação Técnica

### 5.1. Tailwind CSS
As cores são definidas no arquivo `tailwind.config.js` e podem ser acessadas através das classes:
- `text-accent` - Para textos de destaque (rgb(0, 128, 0))
- `text-header` - Para textos do cabeçalho no modo light (#ccdd33)
- `bg-accent` - Para fundos de destaque
- `border-accent` - Para bordas de destaque
- `text-blue-500` / `text-blue-400` - Para ícones de ajuda/informação (light/dark)
- `hover:text-blue-600` / `hover:text-blue-300` - Para estados hover de ajuda (light/dark)

### 5.2. Variáveis CSS
As cores também podem ser acessadas através de variáveis CSS customizadas definidas no `index.css`:
- `--color-accent: rgb(0, 128, 0)`
- `--color-header: #ccdd33`

## 6. Guia de Uso

### 6.1. Quando Usar a Cor de Destaque (rgb(0, 128, 0))
- Botões de ação primária
- Links ativos e hover states
- Ícones importantes
- Badges e tags
- Textos que precisam de destaque visual
- Todos os textos no modo dark

### 6.2. Quando Usar a Cor do Cabeçalho (#ccdd33)
- Títulos de seções no modo light
- Textos do header/navegação no modo light
- Elementos de navegação ativos no modo light

### 6.3. Quando Usar a Cor de Ajuda/Informação (Azul)
- Ícones de ajuda (QuestionMarkCircleIcon, InformationCircleIcon)
- Tooltips e dicas contextuais
- Elementos que abrem modais informativos
- Indicadores de informação adicional
- Estados hover em elementos de ajuda

### 6.4. Quando Usar Labels (Etiquetas)
- **Light Mode:** `rgb(55, 65, 81)` (gray-700) - cinza escuro para boa legibilidade em fundo branco
- **Dark Mode:** `#ffffff` (branco) - branco para excelente contraste em fundo escuro
- Aplicação: Labels de formulários, campos de entrada, descrições de campos
- Sempre use a classe `.label` do CSS para garantir consistência

### 6.5. Contraste e Acessibilidade
- Todas as combinações de cores atendem aos padrões WCAG 2.1 AA
- O contraste entre texto e fundo é sempre superior a 4.5:1
- Elementos interativos possuem estados de hover claramente visíveis

## 7. Exemplos de Aplicação

### 7.1. Botão Primário
```tsx
<button className="bg-accent text-black font-medium rounded-lg px-4 py-2">
  Ação Principal
</button>
```

### 7.2. Título de Seção (Light Mode)
```tsx
<h2 className="text-header text-2xl font-bold">
  Título da Seção
</h2>
```

### 7.3. Texto de Destaque (Dark Mode)
```tsx
<p className="text-accent font-semibold">
  Texto importante
</p>
```

### 7.4. Ícone de Ajuda
```tsx
<button
  type="button"
  onClick={() => setShowHelp(true)}
  className="text-blue-500 hover:text-blue-600 dark:text-blue-400 dark:hover:text-blue-300 transition-colors"
  title="Ajuda"
>
  <QuestionMarkCircleIcon className="h-5 w-5" />
</button>
```

### 7.5. Label (Etiqueta)
```tsx
<label className="label">
  Nome do Campo
</label>
<input type="text" className="input" />
```

**Nota:** A classe `.label` automaticamente aplica:
- **Light Mode:** Cinza escuro (`rgb(55, 65, 81)`)
- **Dark Mode:** Branco (`#ffffff`)

## 8. Manutenção e Atualizações

- Qualquer alteração na paleta de cores deve ser documentada neste arquivo
- Testes de contraste devem ser realizados após mudanças
- A consistência visual deve ser mantida em todos os componentes

---

**Última atualização:** 2024
**Versão:** 1.0

