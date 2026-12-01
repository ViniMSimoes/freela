# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**MANUAL TÉCNICO PARCIAL — PROJETO FREELA**

* **Versão:** 2.0 (Entrega Final do Semestre)
* **Data:** 01 de dezembro de 2026
* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Repositório Oficial:** https://github.com/ViniMSimoes/freela

---

## 1 PÚBLICO-ALVO E TAREFAS

Este manual técnico destina-se a desenvolvedores, engenheiros de software e avaliadores técnicos responsáveis pela manutenção evolutiva, auditoria de segurança e integração de novos clientes à plataforma **FreeLA**.

Ao concluir a leitura deste documento, o profissional estará apto a:
1. Compreender a arquitetura em três camadas da plataforma, a divisão exata de responsabilidades entre controladores e serviços de negócio e o funcionamento da máquina de estados de custódia financeira (Seção 2 — Arquitetura Básica, Opção C).
2. Autenticar sessões via token Bearer, respeitar as regras de isolamento multi-tenant por conta e consumir os **28 endpoints** reais da API RESTful do sistema (Seção 3 — Referência da API, Opção B1).
3. Conhecer o escopo das seções complementares previstas para a operação em nuvem e integração bancária externa (Seção 4 — Próximas Seções Previstas).

---

## 2 ARQUITETURA BÁSICA (OPÇÃO C)

### 2.1 Visão Geral

O FreeLA organiza-se em uma arquitetura web de três camadas desacopladas: **Apresentação (Frontend SPA)**, **Serviços e Regras de Negócio (Backend REST)** e **Persistência Relacional (SQLite 3)**.

Na camada de apresentação (`public/`), uma Single Page Application escrita em HTML5, CSS3 puro e JavaScript ES6+ comunica-se com o servidor exclusivamente via JSON sobre HTTP. Todos os eventos interativos utilizam delegação centralizada por atributos `data-action`, operando em conformidade com a política de segurança de conteúdo (`Content-Security-Policy`) aplicada pelo servidor.

Na camada de negócio (`src/`), o roteador Express separa responsabilidades administrativas e de autenticação (`platformController.js`) da orquestração operacional de ordens (`ordensController.js`). Toda movimentação financeira — bloqueio de pagamento no checkout, repasse pós-vistoria, estorno em arbitragem e saque via PIX — reside isolada na classe `EscrowService` (`src/services/escrowService.js`), que executa blocos transacionais explícitos (`BEGIN TRANSACTION` / `COMMIT` / `ROLLBACK`). Os disparos de avisos via WhatsApp e e-mail ficam encapsulados em `NotificationService` (`src/services/notificationService.js`).

```mermaid
flowchart TD
    subgraph Apresentacao ["1. Camada de Apresentacao (public/)"]
        HTML["Marcação Semântica (index.html)"]
        JS["Controlador SPA + Delegação CSP (app.js)"]
        CSS["Folha de Estilos Modular CSS3 (style.css)"]
        HTML --> JS
        CSS --> HTML
    end

    subgraph Negocio ["2. Camada de Negocio e API REST (src/)"]
        Edge["Segurança HTTP: Helmet, CORS, RateLimit (server.js)"]
        Router["Roteador Central: 28 Rotas (routes/api.js)"]
        PlatCtrl["Auth scrypt/Bearer, Portfólio e Admin (platformController.js)"]
        OrdCtrl["Orquestração e Isolamento por Conta (ordensController.js)"]
        Escrow["Motor de Custódia ACID (services/escrowService.js)"]
        Notif["Mensageria Multicanal (services/notificationService.js)"]

        Edge --> Router
        Router --> PlatCtrl
        Router --> OrdCtrl
        OrdCtrl --> Escrow
        OrdCtrl --> Notif
        PlatCtrl --> Notif
    end

    subgraph Dados ["3. Camada de Persistencia e Integracoes"]
        Conn["Adaptador node:sqlite + FK ON (database/connection.js)"]
        DB[("freela.db — 8 Tabelas Relacionais (schema.sql)")]
        Gateway["Simulador Gateway PIX / Cartão"]
        Canais["Despacho Auditado WhatsApp / E-mail"]

        PlatCtrl --> Conn
        OrdCtrl --> Conn
        Escrow --> Conn
        Escrow --> Gateway
        Notif --> Conn
        Notif --> Canais
        Conn --> DB
    end

    JS <-->|"JSON + Authorization: Bearer"| Edge
```

Figura 1: Fluxo arquitetural entre as três camadas implementadas no FreeLA.  
Fonte: Elaborado pelos autores (2026).

---

### 2.2 Componentes e Responsabilidades

A Tabela 1 relaciona cada componente presente no diagrama arquitetural ao seu arquivo real no código-fonte.

Tabela 1: Componentes implementados e localização exata no repositório.

| Componente | Responsabilidade Técnica | Tecnologia | Arquivo no Código |
|---|---|---|---|
| **Interface SPA** | Renderiza página pública, autenticação e painel operacional por perfil | HTML5 e CSS3 Puro | `public/index.html`, `public/css/style.css` |
| **Controlador Client-Side** | Gerencia sessão Bearer, delega 33 ações de UI e consome a API REST | JavaScript ES6+ | `public/js/app.js` |
| **Servidor e Proteção de Borda** | Configura Helmet (CSP, `nosniff`, `SAMEORIGIN`), CORS, limite de 100 KB e Rate Limit | Express 4.21, Helmet 8.0, Rate Limit 7.5 | `src/server.js` |
| **Roteador RESTful** | Expõe e organiza os 28 endpoints sob o prefixo `/api` | Express Router | `src/routes/api.js` |
| **Controlador de Plataforma** | Realiza cadastro/login (`scrypt` + HMAC-SHA256), perfil, portfólio, cupons e métricas admin | Node.js (`node:crypto`) | `src/controllers/platformController.js` |
| **Controlador de Ordens** | Valida entradas contra XSS, isola dados por usuário autenticado e orquestra chamados | JavaScript CommonJS | `src/controllers/ordensController.js` |
| **Motor de Custódia (Escrow)** | Executa retenção, liberação pós-vistoria, arbitragem, saque PIX e avaliação mútua com ACID | Serviço de Domínio Desacoplado | `src/services/escrowService.js` |
| **Gateway de Pagamentos** | Simula liquidação instantânea PIX e autorização de cartão dentro do fluxo de custódia | Rotina Transacional Interna | Integrado a `src/services/escrowService.js` |
| **Serviço de Mensageria** | Emite avisos transacionais de WhatsApp e e-mail e grava auditoria em `notificacoes_log` | Serviço de Domínio | `src/services/notificationService.js` |
| **Adaptador Relacional** | Lê `DB_PATH`, executa `PRAGMA foreign_keys = ON`, aplica `schema.sql` e seed inicial | SQLite 3 Nativo (`node:sqlite`) | `src/database/connection.js`, `src/database/schema.sql` |

Fonte: Elaborado pelos autores (2026).

---

### 2.3 Diagrama de Componentes

![Figura 2: Diagrama Arquitetural de Componentes](img/diagrama_componentes.png)

Figura 2: Diagrama de componentes correspondente aos módulos em `public/` e `src/`.  
Fonte: Elaborado pelos autores (2026).

---

### 2.4 Decisões Técnicas

1. **Banco Nativo `node:sqlite` com Integridade Referencial Ativa:** O uso do módulo nativo introduzido no Node.js 22.5 dispensa compiladores externos C++ (`node-gyp`), facilitando a execução imediata por avaliadores e pela pipeline de CI. Como o SQLite mantém chaves estrangeiras desligadas por padrão, `connection.js` executa `PRAGMA foreign_keys = ON` em toda conexão aberta.
2. **Isolamento do Motor Financeiro (`EscrowService`):** Separar as regras monetárias de `ordensController.js` garante que nenhuma rota HTTP manipule saldos fora de uma transação atômica `BEGIN TRANSACTION ... COMMIT`, eliminando condições de pagamento duplicado (*double-spending*) e repasse prematuro sem vistoria.
3. **Autenticação com `scrypt` e Token Assinado + Isolamento Multi-Tenant:** Senhas de contas cadastradas recebem derivação criptográfica `crypto.scryptSync` com salt aleatório de 16 bytes. O login emite um token assinado via HMAC-SHA256 (`Authorization: Bearer <token>`), utilizado pelo backend para isolar estritamente ordens, livro-razão e notificações de cada conta no primeiro acesso e nas sessões subsequentes.
4. **CSS3 Puro e Delegação de Eventos Compatível com CSP:** A adoção de CSS3 sem pré-processadores e de ouvintes centralizados em `app.js` elimina atributos `onclick` inline e mantém compatibilidade direta com cabeçalhos rígidos do Helmet.

---

## 3 REFERÊNCIA DA API (OPÇÃO B1)

### 3.1 Convenções Gerais, Autenticação e Controle de Acesso

* **URL Base:** `http://localhost:3000/api`
* **Formato de Dados:** `Content-Type: application/json; charset=utf-8` (limite máximo de 100 KB por requisição).
* **Envelope Padrão de Resposta:**
  ```json
  {
    "sucesso": true,
    "mensagem": "Descrição objetiva do resultado.",
    "dados": {}
  }
  ```
* **Autenticação e Isolamento Multi-Tenant:**
  * As rotas `/api/auth/register` e `/api/auth/login` devolvem um token HMAC-SHA256 com validade de 24 horas.
  * Quando o cliente envia o cabeçalho `Authorization: Bearer <token>`, `GET /api/ordens`, `GET /api/ordens/:id`, `GET /api/transacoes` e `GET /api/notificacoes` filtram os registros exclusivamente pela titularidade e papel (`CLIENTE`, `PRESTADOR` ou `ADMIN`). Tentativas de leitura de ordem pertencente a terceiro retornam `HTTP 403 Forbidden`.
  * Rotas administrativas (`/api/admin/*`) validam explicitamente o perfil `ADMIN`, rejeitando perfis comuns com `HTTP 403 Forbidden`.
  * A rota crítica `POST /api/ordens/:id/aprovar` exige simultaneamente `status === 'AGUARDANDO_VISTORIA'` (retornando `HTTP 400` caso esteja em `EM_EXECUCAO`) e coincidência estrita entre `cliente_id` e o titular da ordem (retornando `HTTP 403` para terceiros).

---

### 3.2 Endpoints de Autenticação, Sessão e Perfil (`platformController.js`)

| Método e Rota | Entrada (Body / Header / Params) | Saída de Sucesso e Regras |
|---|---|---|
| `POST /api/auth/register` | JSON: `{ nome, email, senha (>=6 chars), papel ("CLIENTE"\|"PRESTADOR"), telefone?, especialidade? }` | `201 Created` — Cria conta com `verificado: 0`, grava `senha_hash` (`scrypt`) e retorna `{ sucesso, token, dados }`. Retorna `400` se e-mail já existir. |
| `POST /api/auth/login` | JSON: `{ email, senha }` | `200 OK` — Verifica hash `scrypt` (ou credencial `demo123` nas contas seed) e retorna `{ sucesso, token, dados }`. Retorna `401` se inválido. |
| `GET /api/auth/me` | Header: `Authorization: Bearer <token>` | `200 OK` — Retorna dados atualizados do usuário autenticado. Retorna `401` sem token válido. |
| `PATCH /api/auth/perfil` | Header `Bearer`; JSON: `{ nome, telefone, especialidade?, nova_senha? }` | `200 OK` — Atualiza dados cadastrais e opcionalmente recalcula `senha_hash`. Retorna `401` se desautenticado. |
| `POST /api/usuarios/:id/verificar-documento` | Param `id`; JSON: `{ documento_url }` | `200 OK` — Anexa URL comprobatória ao cadastro para fila de homologação administrativa. |
| `GET /api/usuarios` | Nenhum | `200 OK` — Lista usuários cadastrados (omitindo `senha_hash`). |
| `GET /api/stats` | Nenhum | `200 OK` — Retorna indicadores públicos agregados (`total_ordens`, `ordens_concluidas`, `saldo_em_custodia`, `total_repassado`, `prestadores_ativos`). |

---

### 3.3 Endpoints de Ordens, Propostas e Custódia Escrow (`ordensController.js`)

| Método e Rota | Entrada (Body / Query / Header) | Saída de Sucesso e Regras |
|---|---|---|
| `GET /api/ordens` | Query opcional: `status`, `categoria`, `cliente_id`, `prestador_id`; Header `Bearer` opcional | `200 OK` — Lista ordens. Com token `CLIENTE`, retorna somente ordens do próprio titular; com `PRESTADOR`, retorna mural aberto mais contratos próprios. |
| `POST /api/ordens` | JSON: `{ cliente_id, categoria, titulo (>=5), descricao (>=10), cep, endereco, urgencia }` | `201 Created` — Sanitiza tags HTML contra XSS e cria chamado com `status: "PENDENTE"`. Retorna `400` para dados inválidos. |
| `GET /api/ordens/:id` | Param `id`; Header `Bearer` opcional | `200 OK` — Retorna ordem detalhada com `propostas`, `transacoes` e `avaliacao`. Retorna `403` se pertencer a outro cliente/prestador ou `404` se inexistente. |
| `POST /api/ordens/:id/propostas` | Param `id`; JSON: `{ prestador_id, valor (>0), prazo_estimado, mensagem? }` | `201 Created` — Registra orçamento de usuário `PRESTADOR` e avança ordem `PENDENTE` para `PROPOSTA_RECEBIDA`. Retorna `400` para valor `<= 0`. |
| `POST /api/ordens/:id/checkout` | Param `id`; JSON: `{ proposta_id, metodo_pagamento ("PIX"\|"CARTAO_CREDITO"), cupom? }` | `200 OK` — Transação ACID: aceita proposta, calcula taxa (8%, mín. R$ 15, abatendo cupom ativo), trava status em `EM_CUSTODIA`, grava `BLOQUEIO_ESCROW` e envia avisos. Retorna `400` em tentativa duplicada. |
| `PATCH /api/ordens/:id/status` | Param `id`; JSON: `{ novo_status ("A_CAMINHO"\|"EM_EXECUCAO"\|"AGUARDANDO_VISTORIA"), foto_conclusao? }` | `200 OK` — Evolui etapa operacional de ordem contratada e notifica partes. |
| `POST /api/ordens/:id/aprovar` | Param `id`; JSON: `{ cliente_id, nota (1..5), comentario? }` | `200 OK` — Exige `AGUARDANDO_VISTORIA` (`400` caso contrário) e titularidade exata (`403` caso contrário). Transfere `valor_mao_obra` ao `saldo_disponivel` do prestador, grava `LIBERACAO_REPASSE`, registra avaliação e recalcula reputação. |
| `POST /api/ordens/:id/avaliar-cliente` | Param `id`; JSON: `{ prestador_id, nota (1..5), comentario? }` | `201 Created` — Registra avaliação bilateral do prestador sobre o cliente em ordem `CONCLUIDO` e atualiza reputação do cliente. |
| `POST /api/ordens/:id/disputa` | Param `id`; JSON: `{ motivo, detalhes? }` | `200 OK` — Congela ordem ativa em `EM_DISPUTA` e registra evento `ESTORNO_DISPUTA` (`EM_ANALISE`) no livro-razão. |

---

### 3.4 Endpoints de Carteira PIX, Portfólio, Livro-Razão, Disputas e Avisos

| Método e Rota | Entrada (Body / Query / Header) | Saída de Sucesso e Regras |
|---|---|---|
| `GET /api/transacoes` | Header `Bearer` opcional | `200 OK` — Retorna lançamentos de `transacoes_custodia` isolados por conta (ou visão global para `ADMIN`). |
| `POST /api/prestador/saque` | JSON: `{ prestador_id, valor (>0), chave_pix }` | `200 OK` — Debita `saldo_disponivel` em transação atômica e emite comprovante PIX por WhatsApp e e-mail. Retorna `400` se saldo insuficiente. |
| `POST /api/disputas/:id/resolver` | Param `id`; JSON: `{ decisao ("REPASSE_PRESTADOR"\|"ESTORNO_CLIENTE"), justificativa }` | `200 OK` — Arbitra ordem `EM_DISPUTA`, liquidando repasse ao prestador (`CONCLUIDO`) ou estornando custódia ao cliente (`CANCELADO`). |
| `GET /api/notificacoes` | Header `Bearer` opcional | `200 OK` — Lista histórico de `notificacoes_log` filtrado pelo usuário autenticado (ou global para `ADMIN`). |
| `GET /api/prestadores` | Nenhum | `200 OK` — Lista prestadores ordenados por verificação e reputação, anexando itens de `portfolio_itens`. |
| `POST /api/prestadores/:id/portfolio` | Param `id`; JSON: `{ titulo, categoria, descricao?, foto_url? }` | `201 Created` — Publica nova obra realizada no portfólio técnico do prestador. |
| `GET /api/avaliacoes` | Query opcional: `avaliado_id` | `200 OK` — Lista avaliações mútuas registradas com identificação de avaliador, avaliado e ordem. |

---

### 3.5 Endpoints de Governança Administrativa e Cupons (`platformController.js`)

| Método e Rota | Entrada (Body / Params) | Saída de Sucesso e Regras |
|---|---|---|
| `GET /api/cupons` | Nenhum | `200 OK` — Lista cupons promocionais cadastrados na tabela `cupons`. |
| `POST /api/admin/cupons` | JSON: `{ admin_id, codigo, desconto_percentual (1..100) }` | `201 Created` — Cria cupom dinâmico (exige perfil `ADMIN`; retorna `403` para demais perfis). |
| `PATCH /api/admin/cupons/:id/toggle` | Param `id`; JSON: `{ admin_id }` | `200 OK` — Ativa ou desativa um cupom existente (`403` se não for `ADMIN`). |
| `PATCH /api/admin/usuarios/:id/aprovar` | Param `id`; JSON: `{ admin_id }` | `200 OK` — Homologa documentação do usuário (`verificado = 1`) e envia notificação WhatsApp (`403` se não for `ADMIN`). |
| `GET /api/admin/metricas` | Nenhum | `200 OK` — Calcula taxa de conversão percentual, ticket médio, receita acumulada de taxas e proporção de prestadores verificados. |

---

## 4 PRÓXIMAS SEÇÕES PREVISTAS

Na evolução do produto para operação comercial em nuvem, este manual técnico receberá quatro seções complementares:

1. **Seção 5 — Guia de Implantação em Contêineres e Migração PostgreSQL 16:** Documentará o `Dockerfile` multi-stage, orquestração com proxy reverso TLS 1.3 (Nginx) e scripts de migração do schema SQLite para PostgreSQL 16 com colunas monetárias em centavos inteiros (`BIGINT`) e pool de conexões (`pg.Pool`).
2. **Seção 6 — Integração com Provedores Bancários PIX (BaaS e Webhooks):** Especificará a substituição do simulador interno por APIs de instituições de pagamento autorizadas pelo Banco Central (geração de QR Code dinâmico PIX Cobrança, contas *split/escrow* e validação criptográfica de webhooks de liquidação).
3. **Seção 7 — Armazenamento Externo de Evidências Fotográficas (Object Storage):** Detalhará o upload assinado (*presigned URLs*) de fotos de avaria, conclusão de obra e documentos de identidade em buckets compatíveis com S3, com políticas de retenção e conformidade LGPD.
4. **Seção 8 — Observabilidade, Auditoria e Resposta a Incidentes:** Descreverá a coleta estruturada de logs, métricas de latência por percentil (p95/p99), alertas operacionais de filas de disputa e rotina de cópias de segurança automatizadas.

---

## REFERÊNCIAS

ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 6024:** Informação e documentação — Numeração progressiva das seções de um documento. Rio de Janeiro: ABNT, 2012.

FIELDING, Roy Thomas. **Architectural Styles and the Design of Network-based Software Architectures**. Tese (Doutorado) — University of California, Irvine, 2000.

OPEN WEB APPLICATION SECURITY PROJECT (OWASP). **OWASP API Security Top 10**. OWASP Foundation, 2023.
