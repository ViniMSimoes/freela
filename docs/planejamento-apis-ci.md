# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**PROJETO FREELA — PLANEJAMENTO DAS APIS E DA INTEGRAÇÃO CONTÍNUA**  
**CRITÉRIO DE AVALIAÇÃO C5 (REUNIÕES DE 04/12 E 11/12)**

* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Data:** 01 de dezembro de 2026
* **Repositório Oficial:** https://github.com/ViniMSimoes/freela

---

## 1 ESCOPO DO DOCUMENTO

Este documento apresenta os contratos dos endpoints principais da API RESTful do FreeLA (rota, método HTTP, dados de entrada e dados de saída) e descreve a estratégia de Integração Contínua (CI) configurada em `.github/workflows/ci.yml`.

---

## 2 ENDPOINTS PRINCIPAIS DA API RESTFUL (`/api`)

A plataforma expõe **28 rotas REST** no total (detalhadas integralmente no Manual Técnico Parcial). A Tabela 1 consolida os endpoints centrais do ciclo de autenticação, contratação com custódia (*Escrow*), vistoria, saque PIX e governança administrativa.

Tabela 1: Contratos principais da API FreeLA (rota, método, entrada e saída).

| Método | Rota | Dados de Entrada (JSON / Header) | Dados de Saída (Sucesso e Erros) |
|---|---|---|---|
| `POST` | `/api/auth/register` | `{ nome, email, senha, papel, telefone, especialidade? }` | `201 Created`: `{ sucesso, token, dados }` (`verificado: 0`). `400` se e-mail duplicado. |
| `POST` | `/api/auth/login` | `{ email, senha }` | `200 OK`: `{ sucesso, token, dados }`. `401` para credenciais inválidas. |
| `GET` | `/api/auth/me` | Header `Authorization: Bearer <token>` | `200 OK`: `{ sucesso, dados }`. `401` se ausente ou expirado. |
| `GET` | `/api/ordens` | Query opcional `status`, `categoria`; Header `Bearer` | `200 OK`: `{ sucesso, total, dados }` isolados por conta autenticada. |
| `POST` | `/api/ordens` | `{ cliente_id, categoria, titulo, descricao, cep, endereco, urgencia }` | `201 Created`: ordem `PENDENTE` com texto sanitizado contra XSS. |
| `POST` | `/api/ordens/:id/propostas` | Param `id`; `{ prestador_id, valor, prazo_estimado, mensagem }` | `201 Created`: `{ sucesso, proposta_id }`. `400` se `valor <= 0`. |
| `POST` | `/api/ordens/:id/checkout` | Param `id`; `{ proposta_id, metodo_pagamento, cupom? }` | `200 OK`: `{ ordem_id, status: "EM_CUSTODIA", valor_total }`. `400` se duplicado. |
| `PATCH` | `/api/ordens/:id/status` | Param `id`; `{ novo_status, foto_conclusao? }` | `200 OK`: avança para `A_CAMINHO`, `EM_EXECUCAO` ou `AGUARDANDO_VISTORIA`. |
| `POST` | `/api/ordens/:id/aprovar` | Param `id`; `{ cliente_id, nota, comentario? }` | `200 OK`: `{ valor_liberado, status: "CONCLUIDO" }`. `400` antes de vistoria; `403` para não-titular. |
| `POST` | `/api/ordens/:id/avaliar-cliente` | Param `id`; `{ prestador_id, nota, comentario? }` | `201 Created`: avaliação bilateral do prestador sobre o cliente. |
| `POST` | `/api/ordens/:id/disputa` | Param `id`; `{ motivo, detalhes? }` | `200 OK`: `{ status: "EM_DISPUTA" }` com saldo congelado. |
| `POST` | `/api/disputas/:id/resolver` | Param `id`; `{ decisao, justificativa }` | `200 OK`: liquida repasse (`CONCLUIDO`) ou estorno (`CANCELADO`). |
| `POST` | `/api/prestador/saque` | `{ prestador_id, valor, chave_pix }` | `200 OK`: `{ novo_saldo, dados }`. `400` se exceder saldo disponível. |
| `GET` | `/api/transacoes` | Header `Bearer` | `200 OK`: lançamentos de `transacoes_custodia` da conta autenticada. |
| `PATCH` | `/api/admin/usuarios/:id/aprovar` | Param `id`; `{ admin_id }` | `200 OK`: concede selo `verificado = 1` (`403` se não for `ADMIN`). |

Fonte: Elaborado pelos autores (2026).

---

## 3 ESTRATÉGIA DE INTEGRAÇÃO CONTÍNUA (GITHUB ACTIONS CI)

O repositório executa verificação contínua a cada `push` ou `pull_request` direcionado à branch `main` por meio do arquivo `.github/workflows/ci.yml`:

1. **Ambiente Limpo e Matriz de Versões:** O runner `ubuntu-latest` instancia duas execuções paralelas em **Node.js 22.x** e **Node.js 24.x**, comprovando compatibilidade nas duas séries LTS que oferecem `node:sqlite`.
2. **Instalação Determinística:** O passo `npm ci` instala as versões exatas travadas em `package-lock.json`.
3. **Isolamento da Base de Teste:** A suíte `tests/api.test.js` instancia um banco SQLite exclusivo e descartável (`freela_test_suite.db`) com `PRAGMA foreign_keys = ON`, preservando a integridade do ambiente.
4. **Portão de Qualidade (26 Cenários):** O comando `npm test` valida os **26 testes de integração** (segurança OWASP/Helmet/CSP, anti-XSS, anti *double-spending*, bloqueio de repasse prematuro `400`, titularidade `403`, integridade referencial `FOREIGN KEY`, autenticação Bearer, RBAC administrativo, avaliação mútua, delegação de 33 ações da SPA e isolamento multi-tenant de contas novas). Qualquer falha retorna código diferente de `0` e bloqueia a integração.

![Figura 1: Pipeline de Integração Contínua do FreeLA](img/diagrama_ci_cd.png)

Figura 1: Etapas automatizadas do workflow `.github/workflows/ci.yml`.  
Fonte: Elaborado pelos autores (2026).

---

## REFERÊNCIAS

FOWLER, Martin. **Continuous Integration**. 2006. Disponível em: https://martinfowler.com/articles/continuousIntegration.html.

GITHUB. **GitHub Actions Documentation**. GitHub Inc., 2026.
