# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**PROJETO FREELA — ESTRUTURA DO BANCO DE DADOS E MODELO RELACIONAL**

* **Versão:** 2.0 (Entrega Final do Semestre — Critério C4)
* **Data:** 01 de dezembro de 2026
* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Repositório Oficial:** https://github.com/ViniMSimoes/freela

---

## 1 INTRODUÇÃO E PERSISTÊNCIA RELACIONAL

O FreeLA persiste seus dados no banco relacional **SQLite 3** por meio do módulo nativo `node:sqlite` (disponível a partir do Node.js `22.5.0`), lendo dinamicamente o caminho configurado na variável `DB_PATH` (padrão `./freela.db`).

O modelo lógico descrito em `src/database/schema.sql` encontra-se estruturado na **Terceira Forma Normal (3FN)** e compreende **8 tabelas**: `usuarios`, `ordens_servico`, `propostas`, `transacoes_custodia`, `avaliacoes`, `notificacoes_log`, `cupons` e `portfolio_itens`.

Como o SQLite mantém a verificação de chaves estrangeiras desabilitada por padrão em novas conexões, o módulo `src/database/connection.js` executa obrigatoriamente na abertura da base:

```sql
PRAGMA foreign_keys = ON;
```

Essa instrução ativa a integridade referencial estrita em todas as chaves `FOREIGN KEY` declaradas no `schema.sql`, impedindo inserções órfãs (comprovado automaticamente pelo **Teste 16** de `tests/api.test.js`).

---

## 2 DIAGRAMA ENTIDADE-RELACIONAMENTO (DER)

### 2.1 Modelo Lógico Completo das 8 Tabelas

![Figura 1: Diagrama Entidade-Relacionamento Lógico do FreeLA](img/diagrama_der.png)

Figura 1: Diagrama Entidade-Relacionamento lógico espelhando integralmente `src/database/schema.sql`.  
Fonte: Elaborado pelos autores (2026).

---

### 2.2 Representação Estrutural em Mermaid

```mermaid
erDiagram
    USUARIOS ||--o{ ORDENS_SERVICO : "abre como cliente ou assume como prestador"
    USUARIOS ||--o{ PROPOSTAS : "submete orcamento"
    USUARIOS ||--o{ PORTFOLIO_ITENS : "publica obras realizadas"
    USUARIOS ||--o{ AVALIACOES : "avalia ou recebe nota"
    USUARIOS ||--o{ NOTIFICACOES_LOG : "recebe aviso auditado"
    ORDENS_SERVICO ||--o{ PROPOSTAS : "agrega propostas concorrentes"
    ORDENS_SERVICO ||--o{ TRANSACOES_CUSTODIA : "registra eventos escrow"
    ORDENS_SERVICO ||--o{ AVALIACOES : "comporta avaliacao mutua 1:N"

    USUARIOS {
        INTEGER id PK
        TEXT nome
        TEXT email UK
        TEXT papel "CHECK ('CLIENTE','PRESTADOR','ADMIN')"
        TEXT telefone
        TEXT especialidade
        REAL reputacao "DEFAULT 5.0"
        REAL saldo_disponivel "DEFAULT 0.0"
        REAL saldo_custodia "DEFAULT 0.0"
        INTEGER verificado "DEFAULT 0"
        TEXT senha_hash "scrypt + salt"
        TEXT documento_url
        DATETIME criado_em
    }

    ORDENS_SERVICO {
        INTEGER id PK
        INTEGER cliente_id FK
        INTEGER prestador_id FK
        TEXT categoria
        TEXT titulo
        TEXT descricao
        TEXT cep
        TEXT endereco
        TEXT urgencia "CHECK ('BAIXA','MEDIA','ALTA','EMERGENCIAL')"
        TEXT status "CHECK (9 estados operacionais)"
        REAL valor_mao_obra "DEFAULT 0.0"
        REAL taxa_plataforma "DEFAULT 0.0"
        REAL valor_total "DEFAULT 0.0"
        TEXT metodo_pagamento
        TEXT foto_avaria
        TEXT foto_conclusao
        DATETIME criado_em
        DATETIME atualizado_em
    }

    PROPOSTAS {
        INTEGER id PK
        INTEGER ordem_id FK
        INTEGER prestador_id FK
        REAL valor
        TEXT prazo_estimado
        TEXT mensagem
        TEXT status "CHECK ('PENDENTE','ACEITA','RECUSADA')"
        DATETIME criado_em
    }

    TRANSACOES_CUSTODIA {
        INTEGER id PK
        INTEGER ordem_id FK
        REAL valor
        TEXT tipo "CHECK ('BLOQUEIO_ESCROW','LIBERACAO_REPASSE','ESTORNO_DISPUTA')"
        TEXT status "DEFAULT 'CONFIRMADO'"
        TEXT detalhes
        DATETIME criado_em
    }

    AVALIACOES {
        INTEGER id PK
        INTEGER ordem_id FK
        INTEGER avaliador_id FK
        INTEGER avaliado_id FK
        INTEGER nota "CHECK (1..5)"
        TEXT comentario
        DATETIME criado_em
    }

    NOTIFICACOES_LOG {
        INTEGER id PK
        INTEGER usuario_id FK
        TEXT canal "CHECK ('WHATSAPP','EMAIL','PUSH')"
        TEXT destinatario
        TEXT assunto
        TEXT mensagem
        TEXT status "DEFAULT 'ENVIADO'"
        DATETIME criado_em
    }

    PORTFOLIO_ITENS {
        INTEGER id PK
        INTEGER prestador_id FK
        TEXT titulo
        TEXT categoria
        TEXT descricao
        TEXT foto_url
        DATETIME criado_em
    }

    CUPONS {
        INTEGER id PK
        TEXT codigo UK
        INTEGER desconto_percentual "CHECK (1..100)"
        INTEGER ativo "DEFAULT 1"
        DATETIME criado_em
    }
```

Figura 2: Notação Entidade-Relacionamento correspondente ao arquivo `src/database/schema.sql`.  
Fonte: Elaborado pelos autores (2026).

---

## 3 DICIONÁRIO DE DADOS DAS 8 TABELAS (`schema.sql`)

### 3.1 Tabela `usuarios`

Armazena clientes residenciais, prestadores autônomos e administradores. Novas contas cadastradas via `/api/auth/register` iniciam obrigatoriamente com `verificado = 0` até homologação documental pelo perfil `ADMIN`.

Tabela 1: Dicionário da tabela `usuarios`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `nome` | `TEXT` | Não | — | Nome completo do usuário |
| `email` | `TEXT` | Não | UNIQUE | Identificador único de login e canal de e-mail transacional |
| `papel` | `TEXT` | Não | — | `CHECK(papel IN ('CLIENTE', 'PRESTADOR', 'ADMIN'))` |
| `telefone` | `TEXT` | Sim | — | Número com DDD para notificações via WhatsApp |
| `especialidade` | `TEXT` | Sim | — | Área principal de atuação quando `papel = 'PRESTADOR'` |
| `reputacao` | `REAL` | Sim | — | Média aritmética das notas recebidas (`DEFAULT 5.0`) |
| `saldo_disponivel` | `REAL` | Sim | — | Saldo líquido liberado para saque PIX (`DEFAULT 0.0`) |
| `saldo_custodia` | `REAL` | Sim | — | Saldo reservado em ordens em andamento (`DEFAULT 0.0`) |
| `verificado` | `INTEGER` | Sim | — | Selo documental (`0` pendente no cadastro inicial; `1` homologado pelo Admin) |
| `senha_hash` | `TEXT` | Sim | — | Hash criptográfico `scrypt` + salt hexadecimal (`salt:hash`) |
| `documento_url` | `TEXT` | Sim | — | URL de referência do documento enviado para verificação cadastral |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.2 Tabela `ordens_servico`

Registra todo o ciclo de vida operacional e financeiro do reparo residencial.

Tabela 2: Dicionário da tabela `ordens_servico`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `cliente_id` | `INTEGER` | Não | FK | `FOREIGN KEY (cliente_id) REFERENCES usuarios(id)` |
| `prestador_id` | `INTEGER` | Sim | FK | `FOREIGN KEY (prestador_id) REFERENCES usuarios(id)` (preenchido no checkout) |
| `categoria` | `TEXT` | Não | — | Especialidade (`Elétrica`, `Hidráulica`, `Pintura`, `Alvenaria`, `Climatização`) |
| `titulo` | `TEXT` | Não | — | Resumo objetivo do reparo solicitado |
| `descricao` | `TEXT` | Não | — | Relato detalhado do problema observado no imóvel |
| `cep` | `TEXT` | Não | — | CEP do local de atendimento |
| `endereco` | `TEXT` | Não | — | Logradouro, número, bairro e município |
| `urgencia` | `TEXT` | Sim | — | `CHECK(urgencia IN ('BAIXA', 'MEDIA', 'ALTA', 'EMERGENCIAL')) DEFAULT 'MEDIA'` |
| `status` | `TEXT` | Sim | — | `CHECK` nos 9 estados: `PENDENTE`, `PROPOSTA_RECEBIDA`, `EM_CUSTODIA`, `A_CAMINHO`, `EM_EXECUCAO`, `AGUARDANDO_VISTORIA`, `CONCLUIDO`, `EM_DISPUTA`, `CANCELADO` |
| `valor_mao_obra` | `REAL` | Sim | — | Valor acordado para o prestador (`DEFAULT 0.0`) |
| `taxa_plataforma` | `REAL` | Sim | — | Taxa de custódia e intermediação (`DEFAULT 0.0`) |
| `valor_total` | `REAL` | Sim | — | Soma retida em custódia (`valor_mao_obra + taxa_plataforma`, `DEFAULT 0.0`) |
| `metodo_pagamento` | `TEXT` | Sim | — | `PIX` ou `CARTAO_CREDITO` |
| `foto_avaria` | `TEXT` | Sim | — | URL opcional da foto inicial do defeito |
| `foto_conclusao` | `TEXT` | Sim | — | URL opcional da foto anexada pelo prestador ao pedir vistoria |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |
| `atualizado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` (atualizado a cada transição) |

---

### 3.3 Tabela `propostas`

Armazena os orçamentos concorrentes enviados pelos prestadores para cada ordem aberta.

Tabela 3: Dicionário da tabela `propostas`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `ordem_id` | `INTEGER` | Não | FK | `FOREIGN KEY (ordem_id) REFERENCES ordens_servico(id)` |
| `prestador_id` | `INTEGER` | Não | FK | `FOREIGN KEY (prestador_id) REFERENCES usuarios(id)` |
| `valor` | `REAL` | Não | — | Valor proposto para a mão de obra |
| `prazo_estimado` | `TEXT` | Não | — | Estimativa textual de execução |
| `mensagem` | `TEXT` | Sim | — | Escopo técnico, materiais ou observações |
| `status` | `TEXT` | Sim | — | `CHECK(status IN ('PENDENTE', 'ACEITA', 'RECUSADA')) DEFAULT 'PENDENTE'` |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.4 Tabela `transacoes_custodia`

Livro-razão contábil imutável das movimentações do motor *Escrow*.

Tabela 4: Dicionário da tabela `transacoes_custodia`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `ordem_id` | `INTEGER` | Não | FK | `FOREIGN KEY (ordem_id) REFERENCES ordens_servico(id)` |
| `valor` | `REAL` | Não | — | Valor financeiro registrado no evento |
| `tipo` | `TEXT` | Não | — | `CHECK(tipo IN ('BLOQUEIO_ESCROW', 'LIBERACAO_REPASSE', 'ESTORNO_DISPUTA'))` |
| `status` | `TEXT` | Sim | — | Estado contábil (`DEFAULT 'CONFIRMADO'`, ou `'EM_ANALISE'` / `'ESTORNADO'`) |
| `detalhes` | `TEXT` | Sim | — | Histórico auditável da operação (método, cupom ou parecer de arbitragem) |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.5 Tabela `avaliacoes`

Suporta avaliação mútua bilateral (`1:N` por ordem de serviço: avaliação do cliente sobre o prestador na vistoria e avaliação do prestador sobre o cliente após a conclusão).

Tabela 5: Dicionário da tabela `avaliacoes`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `ordem_id` | `INTEGER` | Não | FK | `FOREIGN KEY (ordem_id) REFERENCES ordens_servico(id)` |
| `avaliador_id` | `INTEGER` | Não | FK | `FOREIGN KEY (avaliador_id) REFERENCES usuarios(id)` |
| `avaliado_id` | `INTEGER` | Não | FK | `FOREIGN KEY (avaliado_id) REFERENCES usuarios(id)` |
| `nota` | `INTEGER` | Não | — | `CHECK(nota BETWEEN 1 AND 5)` |
| `comentario` | `TEXT` | Sim | — | Comentário qualitativo registrado |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.6 Tabela `notificacoes_log`

Persiste o rastro auditável das notificações automáticas enviadas a cada usuário.

Tabela 6: Dicionário da tabela `notificacoes_log`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `usuario_id` | `INTEGER` | Sim | FK | `FOREIGN KEY (usuario_id) REFERENCES usuarios(id)` |
| `canal` | `TEXT` | Não | — | `CHECK(canal IN ('WHATSAPP', 'EMAIL', 'PUSH'))` |
| `destinatario` | `TEXT` | Não | — | Número telefônico ou endereço de e-mail |
| `assunto` | `TEXT` | Sim | — | Assunto utilizado quando `canal = 'EMAIL'` |
| `mensagem` | `TEXT` | Não | — | Conteúdo integral enviado |
| `status` | `TEXT` | Sim | — | `DEFAULT 'ENVIADO'` |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.7 Tabela `cupons`

Tabela administrativa de cupons dinâmicos aplicáveis sobre a taxa de intermediação no checkout.

Tabela 7: Dicionário da tabela `cupons`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `codigo` | `TEXT` | Não | UNIQUE | Código promocional alfanumérico em caixa alta (ex: `FREELA10`) |
| `desconto_percentual` | `INTEGER` | Não | — | `CHECK(desconto_percentual BETWEEN 1 AND 100)` |
| `ativo` | `INTEGER` | Sim | — | Flag de vigência (`1` ativo, `0` inativo; `DEFAULT 1`) |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

### 3.8 Tabela `portfolio_itens`

Armazena as obras anteriores publicadas no catálogo público de cada prestador.

Tabela 8: Dicionário da tabela `portfolio_itens`.

| Coluna | Tipo SQLite | Nulo? | Chave | Restrições e Finalidade |
|---|---|:---:|:---:|---|
| `id` | `INTEGER` | Não | PK | `PRIMARY KEY AUTOINCREMENT` |
| `prestador_id` | `INTEGER` | Não | FK | `FOREIGN KEY (prestador_id) REFERENCES usuarios(id)` |
| `titulo` | `TEXT` | Não | — | Título resumido do serviço executado |
| `categoria` | `TEXT` | Não | — | Especialidade técnica correspondente |
| `descricao` | `TEXT` | Sim | — | Materiais e procedimentos realizados |
| `foto_url` | `TEXT` | Sim | — | URL ilustrativa da obra |
| `criado_em` | `DATETIME` | Sim | — | `DEFAULT CURRENT_TIMESTAMP` |

---

## 4 RELACIONAMENTOS E CARDINALIDADES

1. **`usuarios` 1 : N `ordens_servico`:** Um cliente abre zero ou várias ordens (`cliente_id`); um prestador assume zero ou várias ordens contratadas (`prestador_id`).
2. **`ordens_servico` 1 : N `propostas` e `usuarios` 1 : N `propostas`:** Cada chamado aberto recebe propostas concorrentes de distintos prestadores. No checkout, uma única proposta passa a `ACEITA` e as demais passam a `RECUSADA`.
3. **`ordens_servico` 1 : N `transacoes_custodia`:** Uma ordem gera múltiplos eventos contábeis sequenciais (`BLOQUEIO_ESCROW` na contratação, seguido de `LIBERACAO_REPASSE` na vistoria ou `ESTORNO_DISPUTA` na mediação).
4. **`ordens_servico` 1 : N `avaliacoes` (Bilateral):** Sem restrição `UNIQUE(ordem_id)`, permitindo dois registros independentes sobre a mesma ordem concluída (`Cliente -> Prestador` e `Prestador -> Cliente`), ambos com chaves estrangeiras verificadas para `usuarios(id)`.
5. **`usuarios` 1 : N `portfolio_itens` e `usuarios` 1 : N `notificacoes_log`:** Vinculam o acervo técnico do prestador e o histórico individual de mensageria ao respectivo cadastro.

---

## 5 COERÊNCIA COM OS DIAGRAMAS DE ENGENHARIA DO PROJETO

* **Diagrama de Classes (Aula 5):** As especializações `Cliente`, `Prestador` e `Administrador` consolidam-se em herança por tabela única (`Single Table Inheritance`) em `usuarios` via coluna `papel`. A composição entre Ordem e Custódia materializa-se em `transacoes_custodia`.
* **Diagrama BPMN 2.0 (Aula 6):** Os 9 estados de `ordens_servico.status` reproduzem fielmente as raias operacionais entre Cliente, Plataforma, Prestador e Arbitragem.
* **Diagrama de Componentes (Aula 7):** O módulo `src/database/connection.js` isola o driver `node:sqlite` e garante a execução automática de `schema.sql` e `PRAGMA foreign_keys = ON`.

---

## 6 DECISÕES TÉCNICAS: VALORES MONETÁRIOS E MIGRAÇÃO PARA POSTGRESQL

### 6.1 Representação Monetária (`REAL` no Protótipo vs. `BIGINT` em Centavos em Produção)

No protótipo atual em SQLite (`schema.sql`), os campos financeiros (`saldo_disponivel`, `saldo_custodia`, `valor_mao_obra`, `taxa_plataforma`, `valor_total` e `valor`) utilizam o tipo `REAL` com arredondamento explícito de duas casas decimais em `escrowService.js` (`Math.round(valor * 100) / 100`).

Em sistemas financeiros de grande escala, tipos binários de ponto flutuante IEEE 754 (`REAL`/`FLOAT`) acumulam resíduos de representação binária (como `0.1 + 0.2`). Por essa razão, na migração para produção, todas as colunas monetárias serão convertidas para **`BIGINT` representando centavos inteiros** (ex.: `R$ 270,00` armazenado como `27000`), eliminando qualquer erro de ponto flutuante em somatórios contábeis e divisões de taxa.

### 6.2 Requisitos Reais de Migração do SQLite para PostgreSQL 16

Migrar de SQLite embutido para PostgreSQL 16 exige refatoração estrutural além da troca da string de conexão:
1. **Reescrita de DDL e Tipos Nativos:** Substituição de `INTEGER PRIMARY KEY AUTOINCREMENT` por `BIGINT GENERATED ALWAYS AS IDENTITY`, conversão de flags `INTEGER (0/1)` para `BOOLEAN`, adoção de `TIMESTAMPTZ` em UTC e troca dos valores monetários `REAL` por `BIGINT` em centavos.
2. **Transição de API Síncrona para Pool Assíncrono:** O módulo `node:sqlite` opera com chamadas síncronas (`stmt.get()`, `stmt.run()`). O driver `pg` exige refatoração dos métodos de `escrowService.js` e dos controladores para `async/await` sobre um pool de conexões (`pg.Pool`) e troca de placeholders posicionais `?` por `$1, $2, ...`.
3. **Concorrência MVCC e Isolamento Transacional:** Substituição do bloqueio de escrita em arquivo único do SQLite pelo controle multiversão (MVCC) do PostgreSQL, utilizando `SELECT ... FOR UPDATE` ou nível de isolamento `SERIALIZABLE` nas rotinas `bloquearCustodia` e `liberarRepasse`.

---

## REFERÊNCIAS

DATE, C. J. **Introdução a Sistemas de Bancos de Dados**. 8. ed. Rio de Janeiro: Elsevier, 2004.

ELMASRI, Ramez; NAVATHE, Shamkant B. **Sistemas de Banco de Dados**. 7. ed. São Paulo: Pearson, 2018.

IEEE COMPUTER SOCIETY. **IEEE Standard for Floating-Point Arithmetic (IEEE 754-2019)**. New York: IEEE, 2019.
