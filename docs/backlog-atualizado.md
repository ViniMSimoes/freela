# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**PROJETO FREELA — PRODUCT BACKLOG ATUALIZADO (VERSÃO FINAL)**

* **Versão:** 3.0 (Entrega Final do Semestre — Critério C3)
* **Data:** 01 de dezembro de 2026
* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Repositório Oficial:** https://github.com/ViniMSimoes/freela

---

## 1 EVOLUÇÃO DO BACKLOG DESDE A ENTREGA INICIAL (CHANGELOG)

Na entrega inicial de 16/10/2026 (Aula 8), o backlog continha **13 itens teóricos** derivados dos diagramas de Casos de Uso, Classes, BPMN e Componentes. Ao longo das Sprints 1 e 2, das reuniões com o parceiro extensionista em Volta Redonda/RJ (05/11 e 20/11) e das correções apontadas na avaliação docente de 13/11, o backlog evoluiu para **20 itens numerados sequencialmente de 1 a 20**, todos **100% implementados e validados no código**.

### Principais Mudanças Realizadas entre as Versões:
1. **Separação clara entre Habilitador Técnico e História de Usuário (Itens 3 e 4):** O Item 3 foi formalizado como `(Item Habilitador)` referente ao motor `escrowService.js` e à tabela `transacoes_custodia`, enquanto o Item 4 descreve a experiência de checkout operada pelo cliente na interface.
2. **Desmembramento de histórias compostas (antigo Item 10 -> atuais Itens 10 e 11):** O saque via PIX da carteira do prestador (Item 10, priorizado como `Should` após pedido dos autônomos na reunião de 05/11) foi separado da gestão do portfólio público de obras realizadas (Item 11, `Could`).
3. **Inclusão de demandas oriundas do Parceiro Extensionista (05/11 e 20/11):** Criação do **Item 19** (notificações automáticas multicanal por WhatsApp e e-mail a cada mudança de etapa e retenção de pagamento) e antecipação do resgate PIX (Item 10).
4. **Inclusão da Arbitragem Administrativa e dos Habilitadores de Segurança:** Adição explícita da rota e tela de resolução de disputas (**Item 18**), dos habilitadores OWASP de cabeçalhos Helmet/CSP (**Item 15**), atomicidade anti *double-spending* (**Item 16**), Rate Limiting (**Item 17**) e isolamento multi-tenant por conta autenticada no primeiro acesso (**Item 20**).

---

## 2 PAINEL CONSOLIDADO DE INDICADORES

Tabela 1: Comparativo quantitativo exato do Product Backlog.

| Indicador | Entrega Inicial (16/10) | Entrega Final (01/12) | Meta Mínima da Disciplina | Situação |
|---|---:|---:|---:|---|
| **Total de itens numerados (1 a N)** | 13 | **20** | 10 | Atendido integralmente |
| **Itens concluídos e testados no código** | 0 (0,0%) | **20 (100,0%)** | — | 20 de 20 concluídos |
| **Prioridade Must** | 7 | **10** | 5 | 10 de 10 concluídos (100%) |
| **Prioridade Should** | 4 | **7** | — | 7 de 7 concluídos (100%) |
| **Prioridade Could** | 2 | **3** | — | 3 de 3 concluídos (100%) |
| **Habilitadores Técnicos declarados** | 1 | **5** | 1 | Itens 3, 15, 16, 19 e 20 |
| **Requisitos Não Funcionais (RNF) com métrica** | 1 | **2** | 1 | Itens 7 e 17 |

Fonte: Elaborado pelos autores (2026).

---

## 3 PROTOCOLO DE MEDIÇÃO DO REQUISITO DE DESEMPENHO (ITEM 7)

Para comprovar a métrica definida no Item 7 (tempo de resposta `<= 2.000 ms`), a equipe executou medição empírica local sobre o servidor Express + `node:sqlite`:
* **Ambiente:** Windows 11 64 bits, CPU x86-64 multi-core, 16 GB RAM, SSD NVMe, Node.js `24.18.0`.
* **Carga Aplicada:** 100 requisições HTTP disparadas em 10 conexões concorrentes (`Promise.all` em lotes de 10 requisições simultâneas) contra `GET /api/stats`, `GET /api/ordens` e `GET /api/transacoes`, cronometradas com `performance.now()`.
* **Resultados:** Latência mínima de **9,4 ms**, média de **28,2 ms**, percentil 99 de **46,1 ms** e **100% de respostas HTTP 200**, permanecendo muito abaixo do teto de 2.000 ms.

---

## 4 TABELA COMPLETA DO PRODUCT BACKLOG (ITENS 1 A 20)

Tabela 2: Product Backlog priorizado (1 a 20) coerente com o código entregue.

| Nº | Tipo | Item (História / Habilitador / RNF) | Critério de Aceitação (Dado / Quando / Então) | MoSCoW | Valor × Esforço | Origem / Evolução | Status Atual |
|---:|---|---|---|---|---|---|---|
| **1** | História | Como cliente, quero abrir um chamado informando especialidade, descrição, CEP e urgência para receber orçamentos. | **Dado** que estou autenticado como cliente, **quando** preencho os dados obrigatórios e envio, **então** a ordem é salva com status `PENDENTE`. | Must | Alto / Baixo | Entrega inicial v1.0 | Concluído |
| **2** | História | Como prestador, quero consultar chamados abertos da região e enviar proposta com mão de obra e prazo. | **Dado** um chamado `PENDENTE`, **quando** informo valor positivo e prazo estimado, **então** a proposta é gravada e a ordem passa a `PROPOSTA_RECEBIDA`. | Must | Alto / Baixo | Entrega inicial v1.0 | Concluído |
| **3** | Habilitador | **(Item Habilitador)** Implementar o motor desacoplado de custódia (`escrowService.js`) e o livro-razão `transacoes_custodia`. | **Dado** qualquer evento financeiro na ordem, **quando** processado pelo serviço, **então** a gravação ocorre em transação ACID com registro contábil auditável. | Must | Alto / Alto | Separado do Item 4 pós-revisão | Concluído |
| **4** | História | Como cliente, quero contratar uma proposta pagando via PIX ou Cartão com valor retido em custódia. | **Dado** uma proposta recebida, **quando** confirmo o pagamento no checkout, **então** a ordem muda para `EM_CUSTODIA` e recusa propostas concorrentes. | Must | Alto / Médio | Entrega inicial v1.0 | Concluído |
| **5** | História | Como prestador contratado, quero registrar o avanço da obra (`A_CAMINHO`, `EM_EXECUCAO`, `AGUARDANDO_VISTORIA`). | **Dado** uma ordem `EM_CUSTODIA`, **quando** concluo o reparo e anexo evidência, **então** o status avança para `AGUARDANDO_VISTORIA`. | Must | Alto / Baixo | Entrega inicial v1.0 | Concluído |
| **6** | História | Como cliente titular, quero homologar a vistoria presencial para liberar o repasse financeiro ao prestador. | **Dado** uma ordem em `AGUARDANDO_VISTORIA`, **quando** o titular aprova a entrega, **então** o valor da mão de obra migra ao `saldo_disponivel` do prestador. | Must | Alto / Baixo | Ajustada trava de titularidade | Concluído |
| **7** | RNF | **(RNF Transversal)** Garantir tempo de resposta `<= 2,0 s` sob 10 requisições simultâneas e cobertura automatizada da API. | **Dado** lote de 10 requisições simultâneas (100 no total), **quando** medido via `performance.now()`, **então** 100% respondem em `< 2.000 ms` (média 28,2 ms) com 26 testes verdes. | Must | Alto / Alto | Métrica detalhada pós-revisão | Concluído |
| **8** | História | Como cliente, quero contestar um reparo defeituoso abrindo disputa para congelar o repasse da custódia. | **Dado** uma ordem ativa com defeito técnico, **quando** registro o motivo da disputa, **então** o status muda para `EM_DISPUTA` e bloqueia a liberação. | Should | Alto / Médio | Entrega inicial v1.0 | Concluído |
| **9** | História | Como cliente e prestador, queremos avaliar mutuamente o atendimento com nota de 1 a 5 e comentário. | **Dado** um chamado `CONCLUIDO`, **quando** cliente ou prestador envia sua nota, **então** a avaliação bilateral (1:N) é salva e recalcula a reputação média. | Should | Médio / Baixo | Expandido para mútua bilateral | Concluído |
| **10** | História | Como prestador, quero transferir meu saldo disponível pós-vistoria para minha chave PIX imediatamente. | **Dado** `saldo_disponivel` suficiente, **quando** informo valor e chave PIX, **então** a carteira é debitada e o comprovante de saque é emitido. | Should | Alto / Médio | Antecipado por feedback (05/11) | Concluído |
| **11** | História | Como prestador, quero publicar obras anteriores no meu portfólio técnico para demonstrar experiência aos moradores. | **Dado** acesso à aba Meu portfólio, **quando** cadastro título, área e descrição, **então** a obra passa a integrar meu cartão público de prestador. | Could | Médio / Médio | Desmembrado do antigo Item 10 | Concluído |
| **12** | História | Como usuário recém-cadastrado, quero enviar documento comprobatório para obter o selo Verificado após análise do Admin. | **Dado** conta criada com `verificado = 0`, **quando** envio o documento e o Admin homologa, **então** o perfil passa a exibir `verificado = 1`. | Should | Médio / Médio | Ajustado `verificado = 0` inicial | Concluído |
| **13** | História | Como administrador, quero criar e ativar/desativar cupons percentuais sobre a taxa da plataforma. | **Dado** acesso com perfil `ADMIN`, **quando** crio um cupom ativo, **então** clientes obtêm desconto proporcional na taxa durante o checkout. | Could | Baixo / Baixo | Evoluído para cupons dinâmicos | Concluído |
| **14** | História | Como administrador, quero consultar métricas gerenciais de taxa de conversão, ticket médio e receita de taxas. | **Dado** acesso ao painel Governança, **quando** carrego os indicadores, **então** visualizo conversão percentual, ticket médio e prestadores homologados. | Could | Médio / Médio | Novo na Sprint 2 | Concluído |
| **15** | Habilitador | **(Item Habilitador)** Configurar cabeçalhos HTTP OWASP via Helmet (CSP, `nosniff`, `SAMEORIGIN`) e sanitização anti-XSS. | **Dado** qualquer resposta HTTP e entrada textual, **quando** processadas, **então** tags `<script>` são removidas e cabeçalhos seguros estão presentes. | Must | Alto / Médio | Adicionado na auditoria OWASP | Concluído |
| **16** | Habilitador | **(Item Habilitador)** Garantir atomicidade transacional contra pagamento duplicado (*anti double-spending*) e integridade `FOREIGN KEY`. | **Dado** tentativa repetida de checkout ou chave estrangeira inválida, **quando** submetida, **então** o banco rejeita a operação mantendo saldos íntegros. | Must | Alto / Médio | Adicionado na auditoria OWASP | Concluído |
| **17** | RNF | **(RNF Transversal)** Limitar taxa de requisições por IP (máx. 200 req / 15 min) e tamanho de JSON (`<= 100 KB`). | **Dado** tráfego abusivo acima da janela configurada, **quando** atinge `/api`, **então** o middleware bloqueia excessos com `HTTP 429`. | Should | Médio / Baixo | Adicionado na auditoria OWASP | Concluído |
| **18** | História | Como administrador, quero arbitrar ordens em disputa decidindo entre repasse ao prestador ou estorno integral ao cliente. | **Dado** uma ordem `EM_DISPUTA`, **quando** registro decisão fundamentada, **então** o motor liquida o repasse (`CONCLUIDO`) ou estorna (`CANCELADO`). | Should | Alto / Médio | Criado para cobrir rota de disputa | Concluído |
| **19** | Habilitador | **(Item Habilitador)** Implementar serviço multicanal de notificações (WhatsApp e E-mail) com log em `notificacoes_log`. | **Dado** bloqueio em custódia, mudança de etapa ou saque PIX, **quando** o evento conclui, **então** o aviso é despachado e gravado para auditoria. | Should | Alto / Médio | Criado após feedback (05/11) | Concluído |
| **20** | Habilitador | **(Item Habilitador)** Autenticar contas com hash `scrypt` e token Bearer HMAC-SHA256 isolando os dados de cada usuário. | **Dado** um usuário recém-cadastrado no primeiro acesso, **quando** consulta ordens, livro-razão e avisos, **então** vê apenas registros próprios (`0` iniciais) e recebe `HTTP 403` em ordens de terceiros. | Must | Alto / Alto | Novo na entrega final SaaS | Concluído |

Fonte: Elaborado pelos autores (2026).

---

## 5 RASTREABILIDADE ENTRE ITENS DO BACKLOG E OS 26 TESTES (`tests/api.test.js`)

| Itens do Backlog | Testes Automatizados | O que é Comprovado na Execução |
|---|---|---|
| **Itens 1 e 15** | Testes 4, 5 e 25 | Abertura de chamado, remoção de `<script>` contra XSS, cabeçalho CSP e delegação de eventos |
| **Item 2** | Testes 6 e 7 | Bloqueio de proposta negativa (`HTTP 400`) e gravação de orçamento válido |
| **Itens 3, 4 e 16** | Testes 8, 9, 13 e 16 | Bloqueio em custódia, anti *double-spending*, livro-razão e `PRAGMA foreign_keys = ON` |
| **Itens 5 e 6** | Testes 10, 11 e 12 | Bloqueio de aprovação em `EM_EXECUCAO` (`400`), bloqueio de não-titular (`403`) e repasse legítimo |
| **Itens 7 e 17** | Testes 1 e 2 | Resposta rápida de indicadores e cabeçalhos Helmet / Rate Limiting |
| **Itens 8 e 18** | Fluxo `escrowService` | Congelamento em `EM_DISPUTA` e arbitragem administrativa (`REPASSE_PRESTADOR` / `ESTORNO_CLIENTE`) |
| **Item 9** | Testes 12, 21 e 24 | Avaliação bilateral Cliente -> Prestador e Prestador -> Cliente (1:N) |
| **Item 10** | Teste 14 | Resgate via PIX com baixa atômica no saldo disponível |
| **Item 11** | Teste 20 | Inclusão e listagem pública de obras em `portfolio_itens` |
| **Item 12** | Testes 17 e 18 | Cadastro inicial com `verificado = 0`, bloqueio `403` para não-Admin e homologação pelo Admin |
| **Itens 13 e 14** | Testes 19 e 22 | Criação/listagem de cupons dinâmicos e cálculo de métricas gerenciais |
| **Item 19** | Teste 15 | Persistência auditável de disparos WhatsApp e E-mail em `notificacoes_log` |
| **Item 20** | Testes 17, 23 e 26 | Login/sessão Bearer (`scrypt` + HMAC) e isolamento total de dados em conta recém-criada |

---

## REFERÊNCIAS

BECK, Kent et al. **Manifesto para o Desenvolvimento Ágil de Software**. 2001.

COHN, Mike. **User Stories Applied: For Agile Software Development**. Boston: Addison-Wesley, 2004.
