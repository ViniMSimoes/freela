# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**PROJETO FREELA — ROTEIRO DE APRESENTAÇÃO FINAL E DEFESA TÉCNICA**  
**CRITÉRIO DE AVALIAÇÃO C7 (REUNIÕES DE 04/12 E 11/12)**

* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Duração Prevista:** 12 a 15 minutos + arguição técnica
* **Data:** 01 de dezembro de 2026

---

## 1 DIVISÃO EQUILIBRADA DA APRESENTAÇÃO ENTRE OS 6 INTEGRANTES

Tabela 1: Sequência de fala e responsabilidades técnicas para a defesa de sexta-feira (04/12).

| Ordem | Integrante | Tempo | Bloco | Pontos Essenciais na Apresentação |
|---:|---|---|---|---|
| **1** | **Caio** | 2 min | Problema e Product Backlog (C3) | Dor de moradores e autônomos; evolução de 13 para **20 itens numerados (100% concluídos)**; diferença entre Item 3 (habilitador) e Item 4 (história); benchmark do Item 7 (média 28,2 ms em 10 conexões simultâneas). |
| **2** | **Kaique** | 2 min | Extensão e Impacto Real (C6) | Reuniões de 05/11 e 20/11 em Volta Redonda; como o feedback gerou a Carteira PIX (Item 10), os avisos WhatsApp/e-mail (Item 19), as faixas regionais de preço e o selo Verificado. |
| **3** | **Yago** | 2 min | Banco de Dados Relacional (C4) | **8 tabelas em 3FN** (`schema.sql`) via `node:sqlite`; ativação de `PRAGMA foreign_keys = ON`; cardinalidade `1:N` mútua em `avaliacoes`; explicação de `REAL` vs. `BIGINT` em centavos e migração para PostgreSQL 16. |
| **4** | **Vinicius Marcello Simões** | 3 min | Arquitetura, APIs e Escrow (C2 e C5) | Arquitetura em 3 camadas; **28 endpoints REST**; autenticação `scrypt` + Token Bearer com isolamento multi-tenant por conta; transações ACID em `escrowService.js`; travas de vistoria (`400`) e titularidade (`403`). |
| **5** | **Lucas Augusto** | 3 min | Demonstração ao Vivo (SPA) | Criar conta nova mostrando painel inicial zerado, abrir pedido de reparo, logar como Prestador e orçar, pagar em custódia com cupom `FREELA10`, concluir obra, aprovar vistoria e sacar via PIX. |
| **6** | **Lucas Gabriel** | 2 min | Segurança, Testes e CI (C1 e C5) | Helmet/CSP sem `onclick` inline, Rate Limit, anti-XSS; execução de `npm test` ao vivo (**26/26 testes aprovados**); workflow `.github/workflows/ci.yml` em Node `22.x` e `24.x`. |

---

## 2 PASSO A PASSO DA DEMONSTRAÇÃO PRÁTICA AO VIVO

1. **Subir o servidor:** rodar `npm start` e abrir `http://localhost:3000`.
2. **Landing e Cadastro Real:** clicar em **Solicitar reparo** na página inicial, criar uma conta nova de morador e mostrar que o primeiro acesso entra limpo (sem dados de terceiros) direto na tela de pedido.
3. **Publicar Chamado:** preencher um reparo elétrico em Volta Redonda e publicar (`PENDENTE`).
4. **Enviar Orçamento:** encerrar sessão, acessar como `Carlos Silva` (Prestador) e enviar proposta no chamado aberto (`PROPOSTA_RECEBIDA`).
5. **Bloquear em Custódia:** voltar à conta do morador (ou `Maria Santos`), contratar a proposta com o cupom `FREELA10` e mostrar o lançamento `BLOQUEIO_ESCROW` no **Livro-razão escrow**.
6. **Vistoria e Saque PIX:** avançar o serviço como prestador até `AGUARDANDO_VISTORIA`, aprovar como cliente titular, demonstrar o saldo liberado na **Carteira PIX** e realizar um saque.
7. **Executar Testes no Terminal:** rodar `npm test` exibindo os **26 testes aprovados**.

---

## 3 GUIA DE RESPOSTAS RÁPIDAS PARA A ARGUIÇÃO DA PROFESSORA

| Possível Pergunta na Defesa | Quem Responde | Resposta Técnica Direta |
|---|---|---|
| Por que o projeto exige Node `>= 22.5.0` e mostra `ExperimentalWarning` no Node 22? | Vinicius / Lucas Gabriel | Porque utiliza o módulo nativo `node:sqlite`, introduzido no Node 22.5. Na série 22 a API exibe aviso experimental informativo, operando de forma estável e testada em matriz 22.x e 24.x no CI. |
| Como impedem que alguém libere o dinheiro antes da obra terminar ou por outra conta? | Vinicius | Em `escrowService.liberarRepasse`, exigimos `status === 'AGUARDANDO_VISTORIA'` (retorna `HTTP 400` em `EM_EXECUCAO`) e comparamos `cliente_id` com `ordem.cliente_id` (retorna `HTTP 403` para não-titulares), validado nos Testes 10 e 11. |
| O que acontece quando um usuário novo cria conta pela primeira vez? | Lucas Augusto / Vinicius | A conta nasce com `verificado = 0` e token Bearer próprio. Os endpoints `/api/ordens`, `/api/transacoes` e `/api/notificacoes` filtram pelo usuário autenticado, exibindo painel zerado e bloqueando ordens alheias com `HTTP 403` (Teste 26). |
| Por que `PRAGMA foreign_keys = ON` é necessário no SQLite? | Yago | O SQLite inicia conexões com chaves estrangeiras desligadas por padrão. Ativamos a diretiva em `connection.js` para o motor rejeitar registros órfãos, o que é verificado no Teste 16. |
| Por que `avaliacoes` tem relação `1:N` com `ordens_servico`? | Yago / Caio | Porque a avaliação é mútua bilateral: o cliente avalia o prestador na aprovação da vistoria e o prestador avalia o cliente após a conclusão (`POST /ordens/:id/avaliar-cliente`), gerando até duas avaliações por ordem. |
| Por que dinheiro em produção usa inteiro em centavos e o que muda ao ir para PostgreSQL? | Yago | Ponto flutuante binário (`REAL` / IEEE 754) sofre imprecisões decimais; em produção usamos `BIGINT` em centavos. Além disso, PostgreSQL exige refatorar chamadas síncronas do `node:sqlite` para `async/await` com `pg.Pool`, placeholders `$1..$n`, tipos `BOOLEAN`/`TIMESTAMPTZ` e controle MVCC com `SERIALIZABLE`. |
| Quais mudanças vieram diretamente do parceiro extensionista? | Kaique / Caio | Das reuniões de 05/11 e 20/11 vieram a antecipação do saque via PIX (Item 10), os avisos automáticos por WhatsApp e e-mail (Item 19), a tabela de preços médios de Volta Redonda e o fluxo de selo Verificado (Item 12). |
