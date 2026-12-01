# FreeLA — Plataforma SaaS de Reparos Residenciais com Custódia Financeira (Escrow)

O **FreeLA** intermedia reparos residenciais (elétrica, hidráulica, pintura, alvenaria e climatização) entre moradores e profissionais autônomos de Volta Redonda/RJ. A plataforma retém o valor contratado em conta de custódia (*Escrow*) e libera o repasse via PIX ao prestador somente após a vistoria presencial e a homologação formal do cliente titular.

---

## 1. Visão Geral do Produto

Contratações informais de manutenção residencial expõem moradores ao risco de abandono de obra após adiantamento de sinal e expõem profissionais autônomos ao risco de inadimplência após a conclusão do serviço.

O fluxo operacional do FreeLA resolve essa assimetria em seis etapas auditáveis:
1. O morador cadastra sua conta e publica gratuitamente o chamado com especialidade, CEP, endereço e descrição do defeito.
2. Prestadores autônomos da região consultam o mural e enviam orçamentos concorrentes com valor de mão de obra e prazo estimado.
3. O cliente seleciona a proposta, aplica cupom promocional opcional sobre a taxa de intermediação e efetua o pagamento via PIX ou Cartão.
4. O motor transacional bloqueia o montante em custódia (`EM_CUSTODIA`), registra o lançamento no livro-razão (`transacoes_custodia`) e dispara comprovantes por WhatsApp e e-mail.
5. Após a execução presencial e solicitação de vistoria (`AGUARDANDO_VISTORIA`), o cliente titular aprova a entrega e o saldo migra instantaneamente para a carteira disponível do prestador para resgate via PIX.
6. Caso ocorra divergência técnica, a abertura de disputa congela preventivamente o saldo até decisão fundamentada da administração (`REPASSE_PRESTADOR` ou `ESTORNO_CLIENTE`).

**Parceiro Extensionista:** Comunidade de Moradores e Profissionais Autônomos de Volta Redonda/RJ — *Práticas Extensionistas Integradoras III*, Curso de Engenharia de Software, Centro Universitário de Barra Mansa (UBM, 2026).

---

## 2. Tecnologias Utilizadas

| Tecnologia | Versão | Papel na Arquitetura |
|---|---|---|
| **Node.js** | `>= 22.5.0` (LTS) | Ambiente de execução JavaScript no servidor |
| **Express** | `4.21.2` | Servidor HTTP e roteamento dos 28 endpoints da API REST |
| **SQLite (`node:sqlite`)** | Nativo | Banco relacional embutido com transações ACID e `PRAGMA foreign_keys = ON` |
| **Crypto (`node:crypto`)** | Nativo | Hash de senhas com `scrypt` + salt aleatório e assinatura HMAC-SHA256 de tokens Bearer |
| **Helmet** | `8.0.0` | Cabeçalhos HTTP de proteção OWASP (CSP, `nosniff`, `SAMEORIGIN`, omissão de `X-Powered-By`) |
| **Express Rate Limit** | `7.5.0` | Controle de taxa por IP (200 requisições a cada 15 minutos) contra sobrecarga e força bruta |
| **Dotenv** | `16.4.7` | Carregamento de variáveis de configuração a partir do arquivo `.env` |
| **CORS** | `2.8.5` | Política de compartilhamento de recursos e cabeçalhos autorizados (`Content-Type`, `Authorization`) |
| **HTML5 / CSS3 / JS ES6+** | Padrão W3C | Single Page Application (SPA) modular com delegação centralizada de eventos compatível com CSP |

---

## 3. Pré-requisitos de Ambiente

1. **Node.js versão `22.5.0` ou superior** (recomendado Node.js 22 LTS ou Node.js 24 LTS):
   * O módulo nativo `node:sqlite` exige no mínimo o Node.js `22.5.0`.
   * Confira a versão instalada no terminal com `node --version`.
   > **Nota sobre o Node.js 22:** Ao iniciar no Node.js 22.x, o terminal exibe o aviso informativo `ExperimentalWarning: SQLite is an experimental feature`. Esse aviso decorre do selo da API nativa nessa série do runtime, mantendo execução estável em todos os recursos utilizados pelo projeto.
2. **Git versão `2.x` ou superior** (`git --version`).
3. **Navegador Web atualizado** (Chrome, Edge, Firefox ou Safari).

---

## 4. Instalação e Configuração Passo a Passo

1. Clone o repositório oficial e acesse a pasta do projeto:
   ```bash
   git clone https://github.com/ViniMSimoes/freela.git
   cd freela
   ```

2. Instale as dependências listadas em `package.json`:
   ```bash
   npm install
   ```

3. Crie o arquivo local `.env` a partir do modelo `.env.example`:
   ```bash
   # Linux ou macOS:
   cp .env.example .env

   # Windows PowerShell:
   Copy-Item .env.example .env
   ```

4. Variáveis configuráveis no arquivo `.env`:

| Variável | Valor Padrão | Finalidade |
|---|---|---|
| `PORT` | `3000` | Porta TCP na qual o servidor Express escuta requisições HTTP |
| `NODE_ENV` | `development` | Identificação do ambiente operacional |
| `DB_PATH` | `./freela.db` | Caminho do arquivo de banco de dados SQLite (lido dinamicamente em `connection.js`) |
| `JWT_SECRET` | `freela-ubm-secret-key-2026` | Chave secreta HMAC-SHA256 para assinatura e verificação de tokens de sessão |
| `WHATSAPP_ENABLED` | `true` | Habilita o registro e despacho simulado de avisos via WhatsApp |
| `EMAIL_ENABLED` | `true` | Habilita o registro e despacho simulado de e-mails transacionais |

Na primeira inicialização, o módulo `src/database/connection.js` executa automaticamente `src/database/schema.sql`, ativa `PRAGMA foreign_keys = ON` e popula dados iniciais de homologação caso o banco esteja vazio.

---

## 5. Como Executar a Aplicação

Para iniciar o servidor:
```bash
npm start
```

Para desenvolvimento com recarga automática (`node --watch`):
```bash
npm run dev
```

Saída real exibida no terminal:
```text
====================================================
 FreeLA SaaS (Hardened) — Servidor Ativo na porta 3000
 Proteções ativas: Helmet, Rate Limiting, Sanitização
 Acesse no navegador: http://localhost:3000
====================================================
```

Acesse no navegador: **`http://localhost:3000`**

* Você pode **criar uma conta nova** de Cliente ou Prestador (iniciando com painel individual limpo e `verificado = 0`) ou utilizar na tela de login os atalhos das contas de homologação (`Maria Santos`, `Carlos Silva`, `Roberto Souza` e `Administração`, senha padrão `demo123`).

---

## 6. Capturas Reais do Sistema em Funcionamento

### Página Inicial Pública e Prévia de Custódia
![Página Inicial FreeLA](docs/img/print_landing.png)

### Visão Geral do Painel Autenticado
![Visão Geral do Painel](docs/img/print_overview.png)

### Mural de Ordens de Serviço e Filtros Operacionais
![Mural de Ordens](docs/img/print_mural.png)

### Livro-Razão de Custódia (Escrow Ledger)
![Livro-Razão Escrow](docs/img/print_escrow.png)

### Carteira PIX do Prestador
![Carteira PIX](docs/img/print_carteira.png)

### Registro Auditável de Notificações (WhatsApp e E-mail)
![Notificações Multicanal](docs/img/print_notificacoes.png)

### Governança Administrativa, Homologação Documental e Cupons
![Painel Administrativo](docs/img/print_admin.png)

---

## 7. Suíte de Testes Automatizados e Integração Contínua

O repositório conta com **26 testes automatizados de integração** em `tests/api.test.js` (executados sobre um arquivo SQLite temporário isolado `freela_test_suite.db`) e pipeline GitHub Actions em `.github/workflows/ci.yml` (matriz Node.js `22.x` e `24.x`).

Execute localmente com:
```bash
npm test
```

Saída real do terminal:
```text
======================================================
 SUÍTE DE TESTES RIGOROSOS — FREELA ESCROW SAAS (C1-C4)
======================================================

• Teste 1: GET /api/stats (Estatísticas do Dashboard)
• Teste 2: Verificação de Cabeçalhos HTTP de Segurança (Helmet & OWASP)
• Teste 3: GET /api/usuarios (Listagem de Usuários e Perfis)
• Teste 4: GET /api/ordens (Listagem de Chamados com Filtros)
• Teste 5: POST /api/ordens (Criação de Chamado com Defesa XSS)
• Teste 6: POST /api/ordens/:id/propostas (Validação Estrita de Valor Negativo)
• Teste 7: POST /api/ordens/:id/propostas (Registro de Proposta Válida)
• Teste 8: POST /api/ordens/:id/checkout (Bloqueio Transacional em Escrow)
• Teste 9: POST /api/ordens/:id/checkout (Proteção Anti Double-Spending)
• Teste 10: POST /api/ordens/:id/aprovar (Bloqueio de Aprovação em EM_EXECUCAO)
• Teste 11: POST /api/ordens/:id/aprovar (Validação de Titularidade - HTTP 403)
• Teste 12: POST /api/ordens/:id/aprovar (Homologação Legítima e Repasse)
• Teste 13: GET /api/transacoes (Livro-Razão Escrow Auditável)
• Teste 14: POST /api/prestador/saque (Resgate via PIX)
• Teste 15: GET /api/notificacoes (Log Auditável de Mensageria)
• Teste 16: PRAGMA foreign_keys = ON (Enforcement Estrito de Chaves Estrangeiras)
• Teste 17: POST /api/auth/register & /login (Cadastro com verificado=0 e Token)
• Teste 18: PATCH /api/admin/usuarios/:id/aprovar (Selo Verificado via ADMIN)
• Teste 19: POST /api/admin/cupons & GET /api/cupons (Cupons Dinâmicos)
• Teste 20: GET /api/prestadores & POST /api/prestadores/:id/portfolio
• Teste 21: POST /api/ordens/:id/avaliar-cliente (Avaliação Mútua Bilateral)
• Teste 22: GET /api/admin/metricas (Métricas de Conversão e Receita)
• Teste 23: GET /api/auth/me & PATCH /api/auth/perfil (Sessão Bearer Token)
• Teste 24: GET /api/avaliacoes (Histórico de Avaliações Mútuas)
• Teste 25: Integridade do Frontend SPA (CSP, Cache-Control e Delegação de Ações)
• Teste 26: Isolamento de Dados por Conta no Primeiro Acesso (Multi-Tenant)

======================================================
 TODOS OS 26 TESTES PASSARAM COM 100% DE SUCESSO!     
======================================================
```

---

## 8. Estrutura de Diretórios

```text
freela/
├── .github/workflows/ci.yml              # Pipeline CI GitHub Actions (Node 22.x e 24.x)
├── docs/
│   ├── img/                              # Diagramas de arquitetura, DER, CI e capturas reais
│   ├── manual-tecnico-parcial.md         # Manual Técnico Parcial (seguindo o template oficial)
│   ├── backlog-atualizado.md             # Product Backlog atualizado e rastreabilidade
│   ├── estrutura-banco-de-dados.md       # Estrutura relacional, DER e dicionário das 8 tabelas
│   ├── planejamento-apis-ci.md           # Planejamento de APIs e estratégia de CI (C5)
│   ├── evidencias-extensionistas.md      # Reuniões, feedback do parceiro e mudanças (C6)
│   └── roteiro-apresentacao-defesa.md    # Roteiro de apresentação e perguntas técnicas (C7)
├── public/
│   ├── css/style.css                     # Estilos modulares CSS3 da landing e do painel
│   ├── img/hero-workbench.webp           # Fotografia autoral otimizada da página inicial
│   ├── js/app.js                         # Controlador SPA com delegação de eventos CSP-safe
│   └── index.html                        # Interface semântica HTML5 (Landing, Auth e Painel)
├── scripts/                              # Utilitários Python de geração de diagramas e entregas
├── src/
│   ├── controllers/
│   │   ├── ordensController.js           # Controlador de ordens, propostas, saques e isolamento
│   │   └── platformController.js         # Autenticação scrypt/Bearer, portfólio, cupons e admin
│   ├── database/
│   │   ├── connection.js                 # Conexão SQLite via DB_PATH, FK ON e seed inicial
│   │   └── schema.sql                    # DDL completo das 8 tabelas relacionais em 3FN
│   ├── routes/api.js                     # Mapeamento central dos 28 endpoints REST
│   ├── services/
│   │   ├── escrowService.js              # Motor transacional ACID de custódia, repasse e disputa
│   │   └── notificationService.js        # Serviço multicanal de avisos (WhatsApp e E-mail)
│   └── server.js                         # Servidor Express com Helmet, CORS e Rate Limiting
├── tests/api.test.js                     # Suíte automatizada com 26 testes de integração
├── .env.example                          # Modelo das variáveis de ambiente
├── package.json                          # Manifesto Node.js e scripts npm
└── README.md                             # Guia principal do repositório
```

---

## 9. Documentação Técnica Complementar

* [Manual Técnico Parcial](docs/manual-tecnico-parcial.md)
* [Product Backlog Atualizado](docs/backlog-atualizado.md)
* [Estrutura do Banco de Dados e DER](docs/estrutura-banco-de-dados.md)
* [Planejamento das APIs e Integração Contínua (C5)](docs/planejamento-apis-ci.md)
* [Evidências Extensionistas (C6)](docs/evidencias-extensionistas.md)
* [Roteiro de Apresentação Final e Defesa (C7)](docs/roteiro-apresentacao-defesa.md)

---

## 10. Equipe de Desenvolvimento

| Integrante | Responsabilidade Principal no Projeto | GitHub |
|---|---|---|
| Vinicius Marcello Simões | Arquitetura Backend, Motor Escrow ACID e Integração Full-Stack | [@ViniMSimoes](https://github.com/ViniMSimoes) |
| Kaique | Modelagem de Processos BPMN 2.0, Mensageria e Articulação Extensionista | `@kaique-dev` (colaborador da equipe UBM) |
| Caio | Engenharia de Requisitos, Histórias de Usuário e Gestão do Product Backlog | `@caio-dev` (colaborador da equipe UBM) |
| Yago | Modelagem Relacional em 3FN, Dicionário de Dados e Integridade SQL | `@yago-dev` (colaborador da equipe UBM) |
| Lucas Augusto | Interface Web SPA, Usabilidade, Estilização CSS3 e Fluxos de Tela | `@lucasaugusto-dev` (colaborador da equipe UBM) |
| Lucas Gabriel | Suíte de Testes Automatizados, Segurança HTTP (OWASP) e Pipeline CI | `@lucasgabriel-dev` (colaborador da equipe UBM) |

---

## 11. Licença

Distribuído sob a licença [MIT](LICENSE).  
**Centro Universitário de Barra Mansa (UBM)** — Engenharia de Software — Práticas Extensionistas Integradoras III (2026)  
Orientação: **Profa. Ma. Laila Alves Santos**
