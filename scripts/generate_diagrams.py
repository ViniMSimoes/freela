import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = r"C:\Users\06165\Desktop\FreeLA\docs\img"

def desenhar_tabela(ax, x, y, w, h, nome, cols):
    rect = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.08",
        facecolor='#FFFFFF', edgecolor='#111827', linewidth=1.3
    )
    ax.add_patch(rect)

    header_h = 0.44
    header_rect = patches.FancyBboxPatch(
        (x, y + h - header_h), w, header_h,
        boxstyle="round,pad=0.04,rounding_size=0.08",
        facecolor='#F3F4F6', edgecolor='#111827', linewidth=1.1
    )
    ax.add_patch(header_rect)
    ax.text(x + w / 2, y + h - header_h / 2, nome, color='#111827',
            fontsize=9.5, fontweight='bold', ha='center', va='center', fontfamily='sans-serif')

    n = len(cols)
    avail_h = h - header_h - 0.14
    step = avail_h / max(n, 1)
    cur_y = y + h - header_h - step * 0.55

    for key_type, col_name, col_type in cols:
        if key_type == 'PK':
            ax.text(x + 0.14, cur_y, 'PK', color='#92400E', fontsize=7, fontweight='bold', va='center')
        elif key_type == 'FK':
            ax.text(x + 0.14, cur_y, 'FK', color='#1D4ED8', fontsize=7, fontweight='bold', va='center')
        elif key_type == 'UK':
            ax.text(x + 0.14, cur_y, 'UK', color='#047857', fontsize=7, fontweight='bold', va='center')
        else:
            ax.text(x + 0.18, cur_y, '·', color='#6B7280', fontsize=9, va='center')

        ax.text(x + 0.52, cur_y, col_name, color='#111827', fontsize=7.6, fontweight='bold', va='center')
        ax.text(x + w - 0.12, cur_y, col_type, color='#4B5563', fontsize=7.0, ha='right', va='center')
        cur_y -= step


def gerar_diagrama_der():
    fig, ax = plt.subplots(figsize=(17, 12.5), dpi=200)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 12.5)
    ax.axis('off')

    ax.text(8.5, 12.05, 'FreeLA — Diagrama Entidade-Relacionamento Lógico (DER em 3FN)',
            fontsize=15.5, fontweight='bold', color='#111827', ha='center', va='center')
    ax.text(8.5, 11.65, 'Alinhado integralmente a src/database/schema.sql (8 tabelas • SQLite 3 nativo • PRAGMA foreign_keys = ON)',
            fontsize=9.8, color='#4B5563', ha='center', va='center')

    tabelas = [
        (0.5, 6.2, 4.9, 4.95, 'USUARIOS', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('', 'nome', 'TEXT NOT NULL'),
            ('UK', 'email', 'TEXT UNIQUE NOT NULL'),
            ('', 'papel', "TEXT CHECK ('CLIENTE','PRESTADOR','ADMIN')"),
            ('', 'telefone', 'TEXT'),
            ('', 'especialidade', 'TEXT'),
            ('', 'reputacao', 'REAL DEFAULT 5.0'),
            ('', 'saldo_disponivel', 'REAL DEFAULT 0.0'),
            ('', 'saldo_custodia', 'REAL DEFAULT 0.0'),
            ('', 'verificado', 'INTEGER DEFAULT 0'),
            ('', 'senha_hash', 'TEXT (scrypt + salt)'),
            ('', 'documento_url', 'TEXT'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (6.1, 5.55, 5.1, 5.6, 'ORDENS_SERVICO', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'cliente_id', 'INTEGER NOT NULL -> usuarios(id)'),
            ('FK', 'prestador_id', 'INTEGER NULL -> usuarios(id)'),
            ('', 'categoria', 'TEXT NOT NULL'),
            ('', 'titulo', 'TEXT NOT NULL'),
            ('', 'descricao', 'TEXT NOT NULL'),
            ('', 'cep', 'TEXT NOT NULL'),
            ('', 'endereco', 'TEXT NOT NULL'),
            ('', 'urgencia', "TEXT CHECK ('BAIXA'..'EMERGENCIAL')"),
            ('', 'status', 'TEXT CHECK (9 estados) DEFAULT PENDENTE'),
            ('', 'valor_mao_obra', 'REAL DEFAULT 0.0'),
            ('', 'taxa_plataforma', 'REAL DEFAULT 0.0'),
            ('', 'valor_total', 'REAL DEFAULT 0.0'),
            ('', 'metodo_pagamento', 'TEXT'),
            ('', 'foto_avaria', 'TEXT'),
            ('', 'foto_conclusao', 'TEXT'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP'),
            ('', 'atualizado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (11.9, 8.2, 4.6, 2.95, 'PROPOSTAS', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'ordem_id', 'INTEGER NOT NULL -> ordens_servico(id)'),
            ('FK', 'prestador_id', 'INTEGER NOT NULL -> usuarios(id)'),
            ('', 'valor', 'REAL NOT NULL'),
            ('', 'prazo_estimado', 'TEXT NOT NULL'),
            ('', 'mensagem', 'TEXT'),
            ('', 'status', "TEXT CHECK ('PENDENTE','ACEITA','RECUSADA')"),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (11.9, 4.85, 4.6, 2.75, 'TRANSACOES_CUSTODIA', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'ordem_id', 'INTEGER NOT NULL -> ordens_servico(id)'),
            ('', 'valor', 'REAL NOT NULL'),
            ('', 'tipo', "TEXT CHECK ('BLOQUEIO_ESCROW',...)"),
            ('', 'status', "TEXT DEFAULT 'CONFIRMADO'"),
            ('', 'detalhes', 'TEXT'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (0.5, 3.1, 4.9, 2.45, 'PORTFOLIO_ITENS', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'prestador_id', 'INTEGER NOT NULL -> usuarios(id)'),
            ('', 'titulo', 'TEXT NOT NULL'),
            ('', 'categoria', 'TEXT NOT NULL'),
            ('', 'descricao', 'TEXT'),
            ('', 'foto_url', 'TEXT'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (0.5, 0.55, 4.9, 2.05, 'CUPONS (Tabela Independente)', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('UK', 'codigo', 'TEXT UNIQUE NOT NULL'),
            ('', 'desconto_percentual', 'INTEGER CHECK (1..100)'),
            ('', 'ativo', 'INTEGER DEFAULT 1'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (6.1, 0.55, 5.1, 2.65, 'AVALIACOES (1:N Bilateral)', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'ordem_id', 'INTEGER NOT NULL -> ordens_servico(id)'),
            ('FK', 'avaliador_id', 'INTEGER NOT NULL -> usuarios(id)'),
            ('FK', 'avaliado_id', 'INTEGER NOT NULL -> usuarios(id)'),
            ('', 'nota', 'INTEGER CHECK (1..5) NOT NULL'),
            ('', 'comentario', 'TEXT'),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ]),
        (11.9, 0.55, 4.6, 3.05, 'NOTIFICACOES_LOG', [
            ('PK', 'id', 'INTEGER AUTOINCREMENT'),
            ('FK', 'usuario_id', 'INTEGER NULL -> usuarios(id)'),
            ('', 'canal', "TEXT CHECK ('WHATSAPP','EMAIL','PUSH')"),
            ('', 'destinatario', 'TEXT NOT NULL'),
            ('', 'assunto', 'TEXT'),
            ('', 'mensagem', 'TEXT NOT NULL'),
            ('', 'status', "TEXT DEFAULT 'ENVIADO'"),
            ('', 'criado_em', 'DATETIME CURRENT_TIMESTAMP')
        ])
    ]

    for x, y, w, h, nome, cols in tabelas:
        desenhar_tabela(ax, x, y, w, h, nome, cols)

    # Relacionamentos com cardinalidades explícitas
    rel_style = dict(arrowstyle="->", color="#374151", lw=1.3)
    # usuarios -> ordens_servico
    ax.annotate('', xy=(6.1, 8.8), xytext=(5.4, 8.8), arrowprops=rel_style)
    ax.text(5.75, 9.02, '1 : N', fontsize=8, fontweight='bold', color='#111827', ha='center')

    # usuarios -> portfolio_itens
    ax.annotate('', xy=(2.95, 5.55), xytext=(2.95, 6.2), arrowprops=rel_style)
    ax.text(3.35, 5.88, '1 : N', fontsize=8, fontweight='bold', color='#111827', ha='center')

    # ordens_servico -> propostas
    ax.annotate('', xy=(11.9, 9.6), xytext=(11.2, 9.6), arrowprops=rel_style)
    ax.text(11.55, 9.82, '1 : N', fontsize=8, fontweight='bold', color='#111827', ha='center')

    # ordens_servico -> transacoes_custodia
    ax.annotate('', xy=(11.9, 6.4), xytext=(11.2, 6.4), arrowprops=rel_style)
    ax.text(11.55, 6.62, '1 : N', fontsize=8, fontweight='bold', color='#111827', ha='center')

    # ordens_servico -> avaliacoes (1:N mútua)
    ax.annotate('', xy=(8.65, 3.2), xytext=(8.65, 5.55), arrowprops=rel_style)
    ax.text(9.45, 4.35, '1 : N (mútua)', fontsize=8, fontweight='bold', color='#111827', ha='center')

    # usuarios -> avaliacoes (contornando pela borda sem cruzar texto)
    ax.annotate('', xy=(6.1, 2.0), xytext=(5.4, 6.35),
                arrowprops=dict(arrowstyle="->", color="#6B7280", lw=1.1, ls='--', connectionstyle="arc3,rad=0.14"))

    # usuarios -> notificacoes_log (rota limpa no corredor entre ordens_servico e avaliacoes)
    ax.plot([5.4, 5.75, 5.75, 11.55, 11.55], [6.55, 6.55, 3.95, 3.95, 3.4], color="#6B7280", lw=1.1, ls='--')
    ax.annotate('', xy=(11.9, 3.4), xytext=(11.55, 3.4), arrowprops=dict(arrowstyle="->", color="#6B7280", lw=1.1))
    ax.text(8.65, 4.08, 'usuarios 1 : N notificacoes_log', fontsize=7.5, color='#4B5563', ha='center',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='none'))

    plt.tight_layout()
    out_path = f"{OUTPUT_DIR}/diagrama_der.png"
    plt.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print("✓ Diagrama DER atualizado:", out_path)


def gerar_diagrama_componentes():
    fig, ax = plt.subplots(figsize=(15.5, 8.5), dpi=200)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.set_xlim(0, 15.5)
    ax.set_ylim(0, 8.5)
    ax.axis('off')

    ax.text(7.75, 8.05, 'FreeLA — Diagrama Arquitetural de Componentes e Serviços',
            fontsize=15, fontweight='bold', color='#111827', ha='center', va='center')
    ax.text(7.75, 7.62, 'Arquitetura em 3 Camadas • Autenticação Bearer e Isolamento Multi-Tenant • Escrow ACID Desacoplado',
            fontsize=9.6, color='#4B5563', ha='center', va='center')

    camadas = [
        ("1. CAMADA DE APRESENTAÇÃO (public/)", 0.35, 1.3, 4.05, 5.8, "#F9FAFB", "#111827"),
        ("2. CAMADA DE SERVIÇOS E API REST (src/)", 5.3, 1.3, 5.5, 5.8, "#F9FAFB", "#111827"),
        ("3. PERSISTÊNCIA E INTEGRAÇÕES", 11.7, 1.3, 3.45, 5.8, "#F9FAFB", "#111827")
    ]
    for nome, x, y, w, h, bg, border in camadas:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.1",
                                      facecolor=bg, edgecolor=border, linewidth=1.4)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.35, nome, color='#111827', fontsize=9.2, fontweight='bold', ha='center', va='center')

    blocos_front = [
        ("Marcação Semântica SPA\n(public/index.html)", 0.62, 5.5, 3.5, 0.9),
        ("Controlador e Delegação CSP-Safe\n(public/js/app.js)", 0.62, 4.2, 3.5, 0.95),
        ("Folha de Estilos CSS3 Pura\n(public/css/style.css)", 0.62, 2.9, 3.5, 0.95),
        ("Armazenamento de Sessão\n(Bearer Token em localStorage)", 0.62, 1.65, 3.5, 0.9)
    ]
    for txt, x, y, w, h in blocos_front:
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                   facecolor='#FFFFFF', edgecolor='#374151', lw=1.1)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, txt, color='#111827', fontsize=8.3, ha='center', va='center')

    blocos_back = [
        ("Proteção de Borda HTTP: Helmet CSP, CORS e Rate Limit (src/server.js)", 5.5, 5.9, 5.0, 0.68),
        ("Roteador RESTful — 28 Endpoints (src/routes/api.js)", 5.5, 5.05, 5.0, 0.65),
        ("Auth scrypt, Token HMAC, Portfólio e Admin\n(src/controllers/platformController.js)", 5.5, 4.0, 5.0, 0.82),
        ("Orquestrador de Ordens e Isolamento por Conta\n(src/controllers/ordensController.js)", 5.5, 2.95, 5.0, 0.82),
        ("Motor Escrow ACID\n(src/services/escrowService.js)", 5.5, 1.65, 2.4, 1.0),
        ("Serviço de Mensageria\n(notificationService.js)", 8.1, 1.65, 2.4, 1.0)
    ]
    for txt, x, y, w, h in blocos_back:
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                   facecolor='#FFFFFF', edgecolor='#111827', lw=1.15)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, txt, color='#111827', fontsize=8.1, fontweight='bold', ha='center', va='center')

    blocos_infra = [
        ("Adaptador SQLite Nativo\n(connection.js • node:sqlite)", 11.92, 5.5, 3.0, 0.9),
        ("Banco Relacional freela.db\n(schema.sql • 8 tabelas • FK ON)", 11.92, 4.25, 3.0, 0.95),
        ("Gateway de Pagamentos\n(Simulador PIX e Cartão)", 11.92, 2.95, 3.0, 0.95),
        ("Despacho Externo Auditado\n(WhatsApp e E-mail)", 11.92, 1.65, 3.0, 0.95)
    ]
    for txt, x, y, w, h in blocos_infra:
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                   facecolor='#FFFFFF', edgecolor='#374151', lw=1.1)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, txt, color='#111827', fontsize=8.1, ha='center', va='center')

    # Setas entre camadas
    ax.annotate('', xy=(5.3, 4.65), xytext=(4.4, 4.65), arrowprops=dict(arrowstyle="<->", color="#111827", lw=1.5))
    ax.text(4.85, 5.02, "HTTP/JSON\n+ Bearer", fontsize=7.5, fontweight='bold', color='#111827', ha='center')

    ax.annotate('', xy=(11.7, 4.75), xytext=(10.8, 4.75), arrowprops=dict(arrowstyle="<->", color="#111827", lw=1.5))
    ax.text(11.25, 5.05, "SQL / ACID", fontsize=7.5, fontweight='bold', color='#111827', ha='center')

    ax.annotate('', xy=(11.7, 3.4), xytext=(10.8, 2.3), arrowprops=dict(arrowstyle="->", color="#374151", lw=1.2))
    ax.annotate('', xy=(11.7, 2.1), xytext=(10.8, 2.1), arrowprops=dict(arrowstyle="->", color="#374151", lw=1.2))

    ax.text(7.75, 0.65, 'Fonte: Elaborado pelos autores (2026). Coerente 1:1 com a Tabela 1 do Manual Técnico Parcial.',
            fontsize=8.5, color='#4B5563', ha='center', va='center')

    plt.tight_layout()
    out_path = f"{OUTPUT_DIR}/diagrama_componentes.png"
    plt.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close()
    print("✓ Diagrama de Componentes atualizado:", out_path)


if __name__ == '__main__':
    gerar_diagrama_der()
    gerar_diagrama_componentes()
