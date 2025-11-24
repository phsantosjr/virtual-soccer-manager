#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

const envPath = path.join(__dirname, '.env');

if (!fs.existsSync(envPath)) {
  console.error('❌ Arquivo .env não encontrado!');
  console.log('📝 Criando arquivo .env a partir do .env.example...');
  process.exit(1);
}

const envContent = fs.readFileSync(envPath, 'utf8');
const lines = envContent.split('\n');

let hasIssues = false;
const requiredVars = {
  'VITE_AUTH0_DOMAIN': false,
  'VITE_AUTH0_CLIENT_ID': false,
  'VITE_AUTH0_AUDIENCE': false,
  'VITE_API_BASE_URL': false,
};

lines.forEach((line, index) => {
  const trimmed = line.trim();
  if (!trimmed || trimmed.startsWith('#')) return;
  
  const [key, ...valueParts] = trimmed.split('=');
  const value = valueParts.join('=');
  
  if (requiredVars.hasOwnProperty(key)) {
    requiredVars[key] = true;
    
    if (key === 'VITE_AUTH0_AUDIENCE' && (value === 'your-auth0-audience' || value === '')) {
      console.log(`⚠️  ${key} está vazio ou com valor placeholder. Isso está OK se você não criou uma API no Auth0.`);
    } else if (key === 'VITE_AUTH0_AUDIENCE' && value) {
      console.log(`✅ ${key} está configurado: ${value}`);
    }
    
    if (!value || value === 'your-auth0-domain.auth0.com' || value === 'your-auth0-client-id' || value === 'your-auth0-audience') {
      console.error(`❌ ${key} não está configurado corretamente na linha ${index + 1}`);
      hasIssues = true;
    }
  }
});

console.log('\n📋 Resumo da configuração:');
Object.entries(requiredVars).forEach(([key, isSet]) => {
  const line = lines.find(l => l.trim().startsWith(key + '='));
  const value = line ? line.split('=').slice(1).join('=') : 'NÃO DEFINIDO';
  console.log(`  ${isSet ? '✅' : '❌'} ${key}: ${value.substring(0, 50)}${value.length > 50 ? '...' : ''}`);
});

if (hasIssues) {
  console.log('\n⚠️  Por favor, corrija as variáveis de ambiente no arquivo .env');
  process.exit(1);
} else {
  console.log('\n✅ Todas as variáveis de ambiente estão configuradas!');
}

