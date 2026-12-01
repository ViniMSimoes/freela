# CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)
## CURSO DE ENGENHARIA DE SOFTWARE
### PRÁTICAS EXTENSIONISTAS INTEGRADORAS III

**PROJETO FREELA — REGISTRO DE EVIDÊNCIAS EXTENSIONISTAS**  
**CRITÉRIO DE AVALIAÇÃO C6 (REUNIÕES DE 04/12 E 11/12)**

* **Equipe:** Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel
* **Docente Orientadora:** Profa. Ma. Laila Alves Santos
* **Parceiro Extensionista:** Moradores Contratantes e Profissionais Autônomos de Volta Redonda/RJ
* **Data:** 01 de dezembro de 2026

---

## 1 CONTEXTO DA PARCERIA EXTENSIONISTA

O projeto FreeLA atua junto a moradores e prestadores autônomos de serviços residenciais (eletricistas, encanadores e pintores) de Volta Redonda/RJ. O contato com o público-alvo orientou diretamente a modelagem do fluxo de pagamento em custódia (*Escrow*), a transparência de taxas regionais e os canais de comprovação por celular.

---

## 2 REGISTRO DAS REUNIÕES REALIZADAS COM O PARCEIRO

### 2.1 Reunião 1 — Escuta de Dores e Validação do Fluxo Inicial (`05/11/2026`)
* **Participantes:** Integrantes da equipe de Engenharia de Software (UBM), moradores contratantes da região da Vila Santa Cecília / Aterrado e dois prestadores autônomos das áreas elétrica e hidráulica.
* **Atividades:** Apresentação da proposta inicial de retenção de pagamento e levantamento das principais inseguranças enfrentadas em orçamentos e obras residenciais.

### 2.2 Reunião 2 — Demonstração Assistida e Validação das Melhorias (`20/11/2026`)
* **Participantes:** Equipe do projeto e representantes consultados no primeiro encontro.
* **Atividades:** Navegação guiada na plataforma em funcionamento, validando a nova carteira de saque via PIX, os avisos de WhatsApp/e-mail, a tabela de faixas de preço de Volta Redonda e a separação individual das contas cadastradas.

---

## 3 FEEDBACK RECEBIDO E MUDANÇAS CONCRETAS NO PROJETO

A Tabela 1 comprova a relação direta entre cada apontamento coletado junto ao parceiro e as implementações efetivadas no código-fonte, no banco de dados e no Product Backlog.

Tabela 1: Rastreabilidade entre o feedback do parceiro e as alterações implementadas no FreeLA.

| Feedback Recebido do Parceiro | Mudança Efetuada no Projeto | Evidência Direta no Repositório |
|---|---|---|
| **Prestadores:** receio de sair para atendimento sem confirmação real de que o cliente pagou | Criação de disparo imediato de confirmação de custódia via WhatsApp e e-mail antes do deslocamento | `src/services/notificationService.js`, tabela `notificacoes_log` e Item 19 do Backlog |
| **Prestadores:** necessidade de sacar o valor aprovado logo após a vistoria via chave PIX | Desmembramento e entrega prioritária da Carteira PIX com transferência imediata | `escrowService.processarSaque`, rota `POST /api/prestador/saque` e Item 10 do Backlog |
| **Moradores:** dúvida sobre quanto custa em média um reparo em Volta Redonda e qual é a taxa da plataforma | Inclusão de faixas referenciais de mão de obra da região na página inicial e no formulário, além de discriminação exata da taxa no checkout | Seção de valores regionais em `public/index.html`, estimador em `public/js/app.js` e cálculo em `escrowService.js` |
| **Moradores e Prestadores:** necessidade de cadastro próprio com histórico individual isolado e selo de confiança | Cadastro com `verificado = 0` até análise documental pelo Admin, portfólio público de obras e isolamento multi-tenant por conta | `platformController.js`, `ordensController.js`, tabelas `portfolio_itens` e `usuarios`, Itens 11, 12 e 20 |

Fonte: Elaborado pelos autores (2026).

---

## 4 EVIDÊNCIAS VISUAIS DAS MUDANÇAS ENTREGUES

### Carteira PIX do Prestador (Resposta ao Feedback de Liquidez Pós-Vistoria)
![Figura 1: Carteira PIX do Prestador](img/print_carteira.png)

### Registro Auditável de Avisos WhatsApp e E-mail (Resposta ao Feedback de Comprovação)
![Figura 2: Histórico de Notificações](img/print_notificacoes.png)

---

## REFERÊNCIAS

BRASIL. Ministério da Educação. **Resolução CNE/CES nº 7, de 18 de dezembro de 2018:** Diretrizes para a Extensão na Educação Superior Brasileira. Brasília: MEC, 2018.
