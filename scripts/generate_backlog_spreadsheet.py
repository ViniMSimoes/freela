import os
import xlwt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ITEMS = [
    (1, "História de Usuário",
     "Como cliente residencial, quero cadastrar um chamado de reparo informando especialidade, resumo, descrição, CEP e urgência para receber orçamentos de profissionais da região.",
     "Dado que estou autenticado como cliente, quando preencho os campos obrigatórios na tela Solicitar reparo e confirmo o envio, então a ordem é gravada no banco com status PENDENTE.",
     "Must", "Alto valor / Baixo esforço",
     "Base de entrada do fluxo operacional (v1.0). Sem a abertura do chamado nenhum orçamento ocorre.",
     "Concluído", "Testes 4, 5 e 25"),

    (2, "História de Usuário",
     "Como prestador autônomo, quero visualizar os chamados abertos na região e enviar proposta com valor de mão de obra e prazo estimado para disputar o atendimento.",
     "Dado um chamado com status PENDENTE ou PROPOSTA_RECEBIDA, quando informo valor positivo e prazo estimado, então a proposta é vinculada à ordem e visível ao cliente titular.",
     "Must", "Alto valor / Baixo esforço",
     "Pré-requisito direto para formação de preço antes da contratação (v1.0).",
     "Concluído", "Testes 6 e 7"),

    (3, "Item Habilitador",
     "(Item Habilitador) Implementar o motor transacional desacoplado de custódia financeira (escrowService.js) e o livro-razão auditável (transacoes_custodia).",
     "Dado o aceite de proposta, vistoria ou arbitragem, quando acionado pelo controlador, então o serviço executa transação ACID (BEGIN/COMMIT) e registra o evento no livro-razão.",
     "Must", "Alto valor / Alto esforço",
     "Separado do Item 4 após revisão docente para isolar a infraestrutura de domínio financeiro da história de interface.",
     "Concluído", "Testes 8, 9 e 13"),

    (4, "História de Usuário",
     "Como cliente, quero contratar uma proposta pagando via PIX ou Cartão de Crédito com valor retido em custódia para proteger meu dinheiro até a entrega do reparo.",
     "Dado que escolho uma proposta recebida no chamado, quando confirmo o pagamento no checkout, então o status muda para EM_CUSTODIA e as propostas concorrentes passam a RECUSADA.",
     "Must", "Alto valor / Médio esforço",
     "História central de proposta de valor do FreeLA voltada ao morador contratante (v1.0).",
     "Concluído", "Testes 8 e 9"),

    (5, "História de Usuário",
     "Como prestador contratado, quero atualizar o andamento presencial da obra (A_CAMINHO, EM_EXECUCAO e AGUARDANDO_VISTORIA com foto opcional) para formalizar a conclusão.",
     "Dado uma ordem em EM_CUSTODIA atribuída a mim, quando registro o término do reparo no local, então o status avança para AGUARDANDO_VISTORIA e notifica o cliente.",
     "Must", "Alto valor / Baixo esforço",
     "Conecta a retenção financeira à etapa obrigatória de inspeção presencial (v1.0).",
     "Concluído", "Testes 10 e 11"),

    (6, "História de Usuário",
     "Como cliente titular da ordem, quero aprovar a vistoria presencial do serviço concluído para autorizar a transferência imediata do valor ao prestador.",
     "Dado uma ordem estritamente em AGUARDANDO_VISTORIA, quando o cliente titular aprova a entrega, então o valor da mão de obra é transferido ao saldo_disponivel do prestador e bloqueia aprovações prematuras (HTTP 400) ou de terceiros (HTTP 403).",
     "Must", "Alto valor / Baixo esforço",
     "Reforçada validação estrita de status e titularidade após apontamento na revisão de 13/11.",
     "Concluído", "Testes 10, 11 e 12"),

    (7, "RNF Transversal",
     "(RNF Transversal) Assegurar tempo médio de resposta inferior a 2,0 segundos sob carga concorrente e cobertura automatizada de integração da API REST.",
     "Dado um lote de 10 requisições simultâneas (100 requisições medidas via performance.now()), quando processadas pela API, então 100% respondem com HTTP 200 abaixo de 2.000 ms (média real: 28,2 ms; p99: 46,1 ms) e 26 testes automatizados aprovados.",
     "Must", "Alto valor / Alto esforço",
     "Protocolo experimental e concorrência documentados formalmente após revisão de 13/11.",
     "Concluído", "Testes 1 a 26"),

    (8, "História de Usuário",
     "Como cliente, quero abrir uma contestação formal caso o reparo apresente defeito técnico para congelar o saldo em custódia até mediação.",
     "Dado uma ordem com custódia ativa e inconformidade no local, quando envio o motivo da disputa, então o status muda para EM_DISPUTA e impede qualquer repasse automático.",
     "Should", "Alto valor / Médio esforço",
     "Salvaguarda essencial para casos de falha na execução (v1.0).",
     "Concluído", "Fluxo Escrow"),

    (9, "História de Usuário",
     "Como cliente e como prestador, queremos avaliar mutuamente o atendimento com nota de 1 a 5 e comentário qualitativo após a conclusão.",
     "Dado uma ordem com status CONCLUIDO, quando o cliente avalia o prestador e o prestador avalia o cliente, então ambas as avaliações (1:N por ordem) são persistidas e atualizam as médias de reputação.",
     "Should", "Médio valor / Baixo esforço",
     "Expandido na Sprint 2 para avaliação mútua bilateral coerente com a cardinalidade 1:N do DER.",
     "Concluído", "Testes 12, 21 e 24"),

    (10, "História de Usuário",
     "Como prestador, quero transferir meu saldo disponível pós-vistoria para minha chave PIX imediatamente para ter liquidez rápida do trabalho entregue.",
     "Dado saldo_disponivel positivo na carteira, quando informo valor válido e chave PIX, então o sistema debita o saldo de forma atômica e registra os comprovantes.",
     "Should", "Alto valor / Médio esforço",
     "Desmembrado do antigo Item 10 e antecipado após pedido dos autônomos na reunião de 05/11.",
     "Concluído", "Teste 14"),

    (11, "História de Usuário",
     "Como prestador, quero publicar títulos, áreas e descrições de obras realizadas no meu portfólio público para aumentar minha credibilidade junto aos moradores.",
     "Dado acesso à seção Meu portfólio como prestador, quando cadastro uma nova obra, então o item é gravado em portfolio_itens e exibido no catálogo de profissionais.",
     "Could", "Médio valor / Médio esforço",
     "Desmembrado do antigo Item 10 para manter histórias atômicas (critério INVEST).",
     "Concluído", "Teste 20"),

    (12, "História de Usuário",
     "Como usuário recém-cadastrado, quero enviar o comprovante de documento para análise administrativa a fim de obter o selo de conta verificada.",
     "Dado que toda conta nova inicia com verificado = 0, quando envio a referência do documento e um administrador aprova, então meu cadastro passa a verificado = 1.",
     "Should", "Médio valor / Médio esforço",
     "Corrigido valor padrão inicial verificado = 0 e fluxo RBAC de aprovação na Sprint 2.",
     "Concluído", "Testes 17 e 18"),

    (13, "História de Usuário",
     "Como administrador, quero criar, listar e ativar/desativar cupons percentuais de desconto sobre a taxa de custódia para incentivar contratações.",
     "Dado acesso com perfil ADMIN, quando crio um cupom ativo na tabela cupons, então o cliente obtém abatimento automático na taxa ao informá-lo no checkout.",
     "Could", "Baixo valor / Baixo esforço",
     "Evoluído de cupom fixo para tabela dinâmica gerenciada no painel administrativo (Sprint 2).",
     "Concluído", "Testes 8 e 19"),

    (14, "História de Usuário",
     "Como administrador, quero visualizar indicadores gerenciais de taxa de conversão, ticket médio, receita de taxas e proporção de prestadores homologados.",
     "Dado acesso à aba Governança com perfil ADMIN, quando consulto o painel, então os indicadores consolidados são calculados em tempo real a partir do banco.",
     "Could", "Médio valor / Médio esforço",
     "Implementado na Sprint 2 para apoiar a gestão operacional da plataforma.",
     "Concluído", "Teste 22"),

    (15, "Item Habilitador",
     "(Item Habilitador) Configurar cabeçalhos HTTP de proteção OWASP com Helmet (CSP, X-Content-Type-Options, X-Frame-Options), sanitização anti-XSS e delegação de eventos sem JS inline.",
     "Dado qualquer requisição à aplicação, quando inspecionada a resposta e submetido texto com <script>, então o payload malicioso é limpo e os cabeçalhos seguros estão ativos.",
     "Must", "Alto valor / Médio esforço",
     "Adicionado na auditoria de segurança e refinado para compatibilidade integral com CSP no navegador.",
     "Concluído", "Testes 2, 5 e 25"),

    (16, "Item Habilitador",
     "(Item Habilitador) Enforçar integridade referencial ativa no SQLite (PRAGMA foreign_keys = ON) e bloqueio atômico contra pagamento duplicado (anti double-spending).",
     "Dado uma tentativa de segundo pagamento na mesma ordem ou inserção com chave estrangeira inexistente, quando executada, então o banco rejeita a operação preservando os saldos.",
     "Must", "Alto valor / Médio esforço",
     "Reforçado após revisão do banco de dados de 13/11.",
     "Concluído", "Testes 9 e 16"),

    (17, "RNF Transversal",
     "(RNF Transversal) Limitar a taxa de chamadas por endereço IP (máximo de 200 requisições por janela de 15 minutos) e restringir payloads JSON a 100 KB.",
     "Dado excesso de chamadas acima de 200 requisições em 15 minutos por um mesmo IP, quando recebido em /api, então o servidor responde com HTTP 429 Too Many Requests.",
     "Should", "Médio valor / Baixo esforço",
     "Requisito não funcional de proteção contra força bruta e exaustão de memória.",
     "Concluído", "Configurado em server.js"),

    (18, "História de Usuário",
     "Como administrador, quero arbitrar ordens em disputa emitindo decisão fundamentada entre repasse integral ao prestador ou estorno integral ao cliente.",
     "Dado uma ordem em EM_DISPUTA, quando submeto o parecer administrativo em /api/disputas/:id/resolver, então o motor liquida o repasse (CONCLUIDO) ou estorna (CANCELADO).",
     "Should", "Alto valor / Médio esforço",
     "Incluído explicitamente no backlog após revisão de 13/11 para rastrear a rota de arbitragem.",
     "Concluído", "Rota /disputas/:id/resolver"),

    (19, "Item Habilitador",
     "(Item Habilitador) Implementar o serviço multicanal de notificações (notificationService.js) para envio automático via WhatsApp e e-mail com auditoria em notificacoes_log.",
     "Dado eventos de bloqueio em custódia, avanço operacional, homologação documental ou saque PIX, quando concluídos, então o aviso é despachado e persistido em banco.",
     "Should", "Alto valor / Médio esforço",
     "Criado a partir do feedback direto de moradores e prestadores de Volta Redonda (05/11).",
     "Concluído", "Teste 15"),

    (20, "Item Habilitador",
     "(Item Habilitador) Implementar autenticação com hash criptográfico scrypt, sessão via token Bearer HMAC-SHA256 e isolamento multi-tenant de dados por conta.",
     "Dado um usuário recém-cadastrado em seu primeiro acesso, quando consulta visão geral, ordens, livro-razão e avisos, então visualiza apenas seus próprios registros (0 iniciais) e recebe HTTP 403 em ordens de terceiros.",
     "Must", "Alto valor / Alto esforço",
     "Adicionado na entrega final SaaS para garantir privacidade estrita entre contas.",
     "Concluído", "Testes 17, 23 e 26")
]

EVOLUCAO_ROWS = [
    ("16/10/2026 — Versão 1.0 (Aula 8)", "13 itens teóricos iniciais", "Derivados dos diagramas de Casos de Uso, Classes, BPMN e Componentes."),
    ("05/11/2026 — Reunião Parceiro 1", "Priorização do Saque PIX (Item 10) e criação da Mensageria WhatsApp/E-mail (Item 19)", "Demanda direta de eletricistas, encanadores e moradores de Volta Redonda/RJ."),
    ("13/11/2026 — Revisão Docente (C1–C4)", "Separação de Habilitador x História (Itens 3 e 4), desmembramento dos Itens 10 e 11, inclusão da Arbitragem (Item 18) e métrica do Item 7", "Atendimento integral aos apontamentos da Profa. Ma. Laila Alves Santos."),
    ("20/11/2026 — Reunião Parceiro 2", "Validação assistida da Carteira PIX, estimador de preços regionais e avisos no celular", "Homologação prática do fluxo com representantes da comunidade."),
    ("26/11 a 01/12/2026 — Entrega Final SaaS", "Conclusão de 100% dos 20 itens (Sprint 1 + Sprint 2), login scrypt/Bearer, isolamento por conta (Item 20), CI GitHub Actions e 26 testes", "Versão final consolidada para entrega no AVA e defesa de 04/12.")
]


def gerar_xlsx(caminho_xlsx):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Backlog"

    font_title = Font(name="Arial", size=12, bold=True, color="111827")
    font_sub = Font(name="Arial", size=10, color="374151")
    font_hdr = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    font_cell = Font(name="Arial", size=9.5, color="111827")
    font_bold = Font(name="Arial", size=9.5, bold=True, color="111827")

    fill_hdr = PatternFill("solid", fgColor="1F2937")
    fill_zebra = PatternFill("solid", fgColor="F9FAFB")
    fill_panel_hdr = PatternFill("solid", fgColor="374151")
    fill_must = PatternFill("solid", fgColor="FEF3C7")
    fill_done = PatternFill("solid", fgColor="DCFCE7")

    thin = Side(border_style="thin", color="D1D5DB")
    border_all = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "PRODUCT BACKLOG ATUALIZADO — PROJETO FREELA (VERSÃO FINAL DO SEMESTRE)"
    ws["A1"].font = font_title
    ws["A2"] = "Práticas Extensionistas Integradoras III — Engenharia de Software (UBM) • Orientação: Profa. Ma. Laila Alves Santos • Data: 01/12/2026"
    ws["A2"].font = font_sub

    headers = [
        "Nº",
        "Tipo",
        "Item (História de Usuário / Habilitador / RNF)",
        "Critério de Aceitação (Dado / Quando / Então)",
        "MoSCoW",
        "Valor × Esforço",
        "Justificativa da Ordem / Mudança desde a Entrega Anterior",
        "Status Atual",
        "Cobertura de Testes"
    ]

    start_row = 4
    for col_idx, h in enumerate(headers, start=1):
        c = ws.cell(start_row, col_idx, h)
        c.font = font_hdr
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="center" if col_idx in (1, 2, 5, 8) else "left", vertical="center", wrap_text=True)
        c.border = border_all
    ws.row_dimensions[start_row].height = 28

    last_item_row = start_row + len(ITEMS)
    for idx, item in enumerate(ITEMS):
        r = start_row + 1 + idx
        ws.row_dimensions[r].height = 54
        for c_idx, val in enumerate(item, start=1):
            cell = ws.cell(r, c_idx, val)
            cell.font = font_bold if c_idx in (1, 5, 8) else font_cell
            cell.border = border_all
            if idx % 2 == 1:
                cell.fill = fill_zebra
            if c_idx == 5 and val == "Must":
                cell.fill = fill_must
            if c_idx == 8:
                cell.fill = fill_done
            horiz = "center" if c_idx in (1, 2, 5, 8) else "left"
            cell.alignment = Alignment(horizontal=horiz, vertical="top", wrap_text=True)

    # Painel lateral de acompanhamento com fórmulas reais (Colunas K, L, M)
    ws.cell(4, 11, "PAINEL DE ACOMPANHAMENTO").font = font_hdr
    ws.cell(4, 11).fill = fill_panel_hdr
    ws.merge_cells("K4:M4")
    ws.cell(4, 11).alignment = Alignment(horizontal="center", vertical="center")

    for c_i, lbl in enumerate(["Indicador", "Valor Atual", "Mínimo Rubrica"], start=11):
        ce = ws.cell(5, c_i, lbl)
        ce.font = font_bold
        ce.fill = PatternFill("solid", fgColor="E5E7EB")
        ce.border = border_all
        ce.alignment = Alignment(horizontal="center", vertical="center")

    painel_linhas = [
        ("Total de itens (1 a N)", f"=COUNTA(C5:C{last_item_row})", 10),
        ("Itens concluídos no código", f'=COUNTIF(H5:H{last_item_row},"Concluído")', "Coerente c/ código"),
        ("Percentual concluído", f'=COUNTIF(H5:H{last_item_row},"Concluído")/COUNTA(C5:C{last_item_row})', "—"),
        ("Prioridade Must", f'=COUNTIF(E5:E{last_item_row},"Must")', 5),
        ("Prioridade Should", f'=COUNTIF(E5:E{last_item_row},"Should")', "—"),
        ("Prioridade Could", f'=COUNTIF(E5:E{last_item_row},"Could")', "—"),
        ("Habilitadores Técnicos", f'=COUNTIF(B5:B{last_item_row},"Item Habilitador")', 1),
        ("Requisitos Não Funcionais (RNF)", f'=COUNTIF(B5:B{last_item_row},"RNF Transversal")', 1),
    ]
    for offset, (ind, formula, minimo) in enumerate(painel_linhas, start=6):
        c1 = ws.cell(offset, 11, ind)
        c2 = ws.cell(offset, 12, formula)
        c3 = ws.cell(offset, 13, minimo)
        for cc in (c1, c2, c3):
            cc.font = font_cell
            cc.border = border_all
            cc.alignment = Alignment(horizontal="left" if cc == c1 else "center", vertical="center")
        c2.font = font_bold
        if "Percentual" in ind:
            c2.number_format = "0.0%"

    widths = {1: 6, 2: 19, 3: 48, 4: 50, 5: 11, 6: 24, 7: 38, 8: 14, 9: 18, 10: 3, 11: 28, 12: 14, 13: 16}
    for col_i, w in widths.items():
        ws.column_dimensions[get_column_letter(col_i)].width = w

    ws.freeze_panes = "A5"

    # Aba 2: Evolução desde a entrega anterior
    ws_ev = wb.create_sheet("Evolucao_Changelog")
    ws_ev["A1"] = "HISTÓRICO DE EVOLUÇÃO DO PRODUCT BACKLOG (16/10/2026 -> 01/12/2026)"
    ws_ev["A1"].font = font_title
    for idx_h, h in enumerate(["Marco / Data", "Mudança Realizada no Backlog", "Motivação e Evidência"], start=1):
        c = ws_ev.cell(3, idx_h, h)
        c.font = font_hdr
        c.fill = fill_hdr
        c.border = border_all
    for i, (marco, mud, mot) in enumerate(EVOLUCAO_ROWS, start=4):
        ws_ev.row_dimensions[i].height = 36
        for c_i, v in enumerate((marco, mud, mot), start=1):
            c = ws_ev.cell(i, c_i, v)
            c.font = font_bold if c_i == 1 else font_cell
            c.border = border_all
            c.alignment = Alignment(vertical="center", wrap_text=True)
    ws_ev.column_dimensions["A"].width = 34
    ws_ev.column_dimensions["B"].width = 54
    ws_ev.column_dimensions["C"].width = 56

    # Aba 3: Instruções originais preservadas
    ws_in = wb.create_sheet("Instruções")
    instrucoes = [
        "BACKLOG DERIVADO DA ARQUITETURA E ATUALIZADO NO SEMESTRE — PROJETO FREELA",
        "Práticas Extensionistas Integradoras III — Engenharia de Software (UBM)",
        "Equipe: Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto, Lucas Gabriel",
        "Repositório GitHub: https://github.com/ViniMSimoes/freela",
        "",
        "Checklist de Conformidade Atendido nesta Versão Final:",
        "• 20 itens numerados sequencialmente de 1 a 20 por ordem de prioridade (mínimo exigido: 10).",
        "• 10 itens classificados como Must (mínimo exigido: 5).",
        "• 5 itens habilitadores técnicos explicitamente declarados (Itens 3, 15, 16, 19 e 20).",
        "• 2 requisitos não funcionais transversais com métricas verificáveis (Itens 7 e 17).",
        "• Zero duplicidade ou sobreposição entre histórias de usuário e habilitadores.",
        "• 100% dos 20 itens implementados no código e cobertos por 26 testes automatizados (npm test)."
    ]
    for r_i, line in enumerate(instrucoes, start=1):
        c = ws_in.cell(r_i, 1, line)
        c.font = font_title if r_i == 1 else font_cell
    ws_in.column_dimensions["A"].width = 105

    wb.save(caminho_xlsx)
    print("✓ Planilha XLSX gerada:", caminho_xlsx)


def gerar_xls(caminho_xls):
    wb = xlwt.Workbook(encoding="utf-8")
    ws = wb.add_sheet("Backlog")

    style_title = xlwt.easyxf("font: name Arial, height 240, bold on; align: vert center;")
    style_sub = xlwt.easyxf("font: name Arial, height 190, colour gray80; align: vert center;")
    style_hdr = xlwt.easyxf(
        "font: name Arial, height 190, bold on, colour white; "
        "pattern: pattern solid, fore_colour gray80; "
        "align: wrap on, vert center, horiz center; "
        "borders: left thin, right thin, top thin, bottom thin;"
    )
    style_cell = xlwt.easyxf(
        "font: name Arial, height 180; "
        "align: wrap on, vert top, horiz left; "
        "borders: left thin, right thin, top thin, bottom thin;"
    )
    style_center = xlwt.easyxf(
        "font: name Arial, height 180, bold on; "
        "align: wrap on, vert top, horiz center; "
        "borders: left thin, right thin, top thin, bottom thin;"
    )
    style_must = xlwt.easyxf(
        "font: name Arial, height 180, bold on; "
        "pattern: pattern solid, fore_colour light_yellow; "
        "align: wrap on, vert top, horiz center; "
        "borders: left thin, right thin, top thin, bottom thin;"
    )
    style_done = xlwt.easyxf(
        "font: name Arial, height 180, bold on; "
        "pattern: pattern solid, fore_colour ice_blue; "
        "align: wrap on, vert top, horiz center; "
        "borders: left thin, right thin, top thin, bottom thin;"
    )

    ws.write(0, 0, "PRODUCT BACKLOG ATUALIZADO — PROJETO FREELA (VERSÃO FINAL DO SEMESTRE)", style_title)
    ws.write(1, 0, "Práticas Extensionistas Integradoras III — Engenharia de Software (UBM) • Profa. Ma. Laila Alves Santos • 01/12/2026", style_sub)

    headers = [
        "Nº",
        "Tipo",
        "Item (História de Usuário / Habilitador / RNF)",
        "Critério de Aceitação (Dado / Quando / Então)",
        "MoSCoW",
        "Valor × Esforço",
        "Justificativa da Ordem / Mudança desde a Entrega Anterior",
        "Status Atual",
        "Cobertura de Testes"
    ]
    for c_i, h in enumerate(headers):
        ws.write(3, c_i, h, style_hdr)

    start_r = 4
    for idx, item in enumerate(ITEMS):
        r = start_r + idx
        ws.row(r).height_mismatch = True
        ws.row(r).height = 256 * 4
        for c_i, val in enumerate(item):
            if c_i == 4 and val == "Must":
                st = style_must
            elif c_i == 7:
                st = style_done
            elif c_i in (0, 1, 4):
                st = style_center
            else:
                st = style_cell
            ws.write(r, c_i, val, st)

    last_excel_row = start_r + len(ITEMS)
    ws.write_merge(3, 3, 10, 12, "PAINEL DE ACOMPANHAMENTO", style_hdr)
    ws.write(4, 10, "Indicador", style_center)
    ws.write(4, 11, "Valor Atual", style_center)
    ws.write(4, 12, "Mínimo", style_center)

    painel_xls = [
        ("Total de itens (1 a N)", xlwt.Formula(f"COUNTA(C5:C{last_excel_row})"), "10"),
        ("Itens concluídos no código", xlwt.Formula(f'COUNTIF(H5:H{last_excel_row},"Concluído")'), "20 (100%)"),
        ("Prioridade Must", xlwt.Formula(f'COUNTIF(E5:E{last_excel_row},"Must")'), "5"),
        ("Prioridade Should", xlwt.Formula(f'COUNTIF(E5:E{last_excel_row},"Should")'), "—"),
        ("Prioridade Could", xlwt.Formula(f'COUNTIF(E5:E{last_excel_row},"Could")'), "—"),
        ("Habilitadores Técnicos", xlwt.Formula(f'COUNTIF(B5:B{last_excel_row},"Item Habilitador")'), "1"),
        ("Requisitos Não Funcionais", xlwt.Formula(f'COUNTIF(B5:B{last_excel_row},"RNF Transversal")'), "1"),
    ]
    for off, (ind, form, min_v) in enumerate(painel_xls, start=5):
        ws.write(off, 10, ind, style_cell)
        ws.write(off, 11, form, style_center)
        ws.write(off, 12, min_v, style_center)

    col_widths_chars = [6, 20, 48, 50, 11, 24, 38, 14, 18, 3, 28, 14, 14]
    for c_i, ch in enumerate(col_widths_chars):
        ws.col(c_i).width = 256 * ch

    # Aba 2: Evolução
    ws_ev = wb.add_sheet("Evolucao_Changelog")
    ws_ev.write(0, 0, "HISTÓRICO DE EVOLUÇÃO DO PRODUCT BACKLOG (16/10/2026 -> 01/12/2026)", style_title)
    for c_i, h in enumerate(["Marco / Data", "Mudança Realizada no Backlog", "Motivação e Evidência"]):
        ws_ev.write(2, c_i, h, style_hdr)
    for i, (m1, m2, m3) in enumerate(EVOLUCAO_ROWS, start=3):
        ws_ev.row(i).height_mismatch = True
        ws_ev.row(i).height = 256 * 3
        ws_ev.write(i, 0, m1, style_center)
        ws_ev.write(i, 1, m2, style_cell)
        ws_ev.write(i, 2, m3, style_cell)
    ws_ev.col(0).width = 256 * 34
    ws_ev.col(1).width = 256 * 54
    ws_ev.col(2).width = 256 * 56

    # Aba 3: Instruções
    ws_in = wb.add_sheet("Instrucoes")
    ws_in.write(0, 0, "BACKLOG ATUALIZADO — PROJETO FREELA (ENGENHARIA DE SOFTWARE UBM)", style_title)
    ws_in.write(2, 0, "Repositório oficial: https://github.com/ViniMSimoes/freela", style_cell)
    ws_in.write(3, 0, "Todos os 20 itens estão numerados de 1 a 20, priorizados por MoSCoW e 100% implementados e testados (26 testes).", style_cell)
    ws_in.col(0).width = 256 * 105

    wb.save(caminho_xls)
    print("✓ Planilha XLS gerada:", caminho_xls)


if __name__ == "__main__":
    desktop_ava = r"C:\Users\06165\Desktop\Entrega_Final_FreeLA_Sexta"
    os.makedirs(desktop_ava, exist_ok=True)
    gerar_xls(os.path.join(desktop_ava, "FreeLA_Product_Backlog_Atualizado.xls"))
    gerar_xlsx(os.path.join(desktop_ava, "FreeLA_Product_Backlog_Atualizado.xlsx"))
