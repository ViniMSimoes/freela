import os
import re
import html
import subprocess
import tempfile

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_DIR = r"C:\Users\06165\Desktop\FreeLA"
DOCS_DIR = os.path.join(BASE_DIR, "docs")
IMG_DIR = os.path.join(DOCS_DIR, "img")
DESKTOP_ROOT = r"C:\Users\06165\Desktop\Entrega_Final_FreeLA_Sexta"
DESKTOP_DEFESA = os.path.join(DESKTOP_ROOT, "Apoio_Apresentacao_Sexta_C5_C6_C7")


def format_inline(text):
    s = html.escape(text)
    # Links markdown [label](url)
    def repl_link(m):
        lbl, url = m.group(1), m.group(2)
        if url.startswith("http"):
            return f'<a href="{url}">{lbl}</a>'
        return f"<strong>{lbl}</strong>"
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', repl_link, s)
    # Bold **...**
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    # Italic *...*
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
    # Inline code `...`
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    # Bare URLs
    s = re.sub(r'(?<!href=")(https://[^\s<)]+)', r'<a href="\1">\1</a>', s)
    return s


def md_to_abnt_html(md_text, img_base_dir, drop_top_header=True):
    lines = md_text.splitlines()
    if drop_top_header:
        # Remove cabeçalho institucional repetido até o primeiro '---' antes de '## 1'
        for idx, ln in enumerate(lines[:20]):
            if ln.strip().startswith("## 1"):
                lines = lines[idx:]
                break

    out = []
    in_code = False
    code_lang = ""
    code_buf = []
    in_ul = False
    in_ol = False
    table_buf = []

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_table():
        nonlocal table_buf
        if not table_buf:
            return
        rows = []
        for raw in table_buf:
            trimmed = raw.strip().strip("|")
            cells = [c.replace(r"\|", " ou ").strip() for c in re.split(r'(?<!\\)\|', trimmed)]
            # Ignora linha separadora |---|---|
            if all(re.match(r'^:?-{2,}:?$', c) for c in cells if c != ""):
                continue
            rows.append(cells)
        table_buf = []
        if not rows:
            return
        out.append('<table class="abnt-table">')
        out.append("<thead><tr>")
        for h in rows[0]:
            out.append(f"<th>{format_inline(h)}</th>")
        out.append("</tr></thead><tbody>")
        for r in rows[1:]:
            out.append("<tr>")
            for c in r:
                out.append(f"<td>{format_inline(c)}</td>")
            out.append("</tr>")
        out.append("</tbody></table>")

    for ln in lines:
        stripped = ln.strip()

        # Bloco de código cercado
        if stripped.startswith("```"):
            close_lists()
            flush_table()
            if not in_code:
                in_code = True
                code_lang = stripped[3:].strip().lower()
                code_buf = []
            else:
                in_code = False
                if code_lang != "mermaid":
                    escaped_code = html.escape("\n".join(code_buf))
                    out.append(f'<pre class="code-block"><code>{escaped_code}</code></pre>')
                code_buf = []
                code_lang = ""
            continue

        if in_code:
            code_buf.append(ln)
            continue

        # Tabelas markdown
        if stripped.startswith("|") and stripped.endswith("|"):
            close_lists()
            table_buf.append(stripped)
            continue
        else:
            flush_table()

        if not stripped or stripped == "---":
            close_lists()
            continue

        # Ignora linhas ou subtítulos exclusivos de blocos Mermaid omitidos no PDF impresso
        if "mermaid" in stripped.lower():
            continue

        # Imagens ![alt](path)
        m_img = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)$', stripped)
        if m_img:
            close_lists()
            alt_txt, rel_p = m_img.group(1), m_img.group(2)
            clean_rel = rel_p.replace("docs/img/", "").replace("img/", "")
            abs_img = os.path.join(IMG_DIR, clean_rel).replace("\\", "/")
            if os.path.exists(os.path.join(IMG_DIR, clean_rel)):
                out.append(
                    f'<figure class="abnt-figure">'
                    f'<div class="fig-caption">{html.escape(alt_txt)}</div>'
                    f'<img src="file:///{abs_img}" alt="{html.escape(alt_txt)}">'
                    f'<div class="fig-source">Fonte: Elaborado pelos autores (2026).</div>'
                    f'</figure>'
                )
            continue

        # Evita legenda duplicada logo abaixo da imagem
        if stripped.startswith("Figura ") or stripped.startswith("Fonte:"):
            continue
        if stripped.startswith("Tabela "):
            close_lists()
            out.append(f'<div class="table-caption">{format_inline(stripped)}</div>')
            continue

        # Títulos
        if stripped.startswith("# "):
            close_lists()
            out.append(f'<h2 class="sec-h2">{format_inline(stripped[2:])}</h2>')
            continue
        if stripped.startswith("## "):
            close_lists()
            out.append(f'<h2 class="sec-h2">{format_inline(stripped[3:])}</h2>')
            continue
        if stripped.startswith("### "):
            close_lists()
            out.append(f'<h3 class="sec-h3">{format_inline(stripped[4:])}</h3>')
            continue
        if stripped.startswith("#### "):
            close_lists()
            out.append(f'<h4 class="sec-h4">{format_inline(stripped[5:])}</h4>')
            continue

        # Blockquote / nota
        if stripped.startswith(">"):
            close_lists()
            q_txt = stripped.lstrip(">").strip()
            if q_txt.startswith("[!"):
                continue
            out.append(f'<div class="note-box">{format_inline(q_txt)}</div>')
            continue

        # Lista não ordenada
        if re.match(r'^[*•\-]\s+', stripped):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append('<ul class="abnt-list">')
                in_ul = True
            item_txt = re.sub(r'^[*•\-]\s+', '', stripped)
            out.append(f"<li>{format_inline(item_txt)}</li>")
            continue

        # Lista ordenada preservando o número real do passo (1., 2., 3., 4.)
        m_ol = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if m_ol:
            num_passo = int(m_ol.group(1))
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append(f'<ol class="abnt-list" start="{num_passo}">')
                in_ol = True
            out.append(f'<li value="{num_passo}">{format_inline(m_ol.group(2))}</li>')
            continue

        close_lists()
        out.append(f'<p class="body-p">{format_inline(stripped)}</p>')

    close_lists()
    flush_table()
    return "\n".join(out)


ABNT_CSS = """
@page {
  size: A4 portrait;
  margin: 3cm 2cm 2cm 3cm;
  @top-right {
    content: counter(page);
    font-family: Arial, Helvetica, sans-serif;
    font-size: 10pt;
    color: #000000;
  }
}
@page :first {
  @top-right {
    content: none;
  }
}
* {
  box-sizing: border-box;
}
body {
  font-family: Arial, Helvetica, sans-serif;
  font-size: 12pt;
  line-height: 1.5;
  color: #000000;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
a {
  color: #000000;
  text-decoration: underline;
}
.cover-page {
  min-height: 24.4cm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: center;
  page-break-after: always;
}
.cover-inst {
  font-size: 12pt;
  font-weight: bold;
  line-height: 1.4;
  text-transform: uppercase;
}
.cover-authors {
  margin-top: 1.6cm;
  font-size: 12pt;
  line-height: 1.45;
}
.cover-title-box {
  margin: 2.2cm 0;
}
.cover-title {
  font-size: 14pt;
  font-weight: bold;
  text-transform: uppercase;
  line-height: 1.4;
}
.cover-subtitle {
  margin-top: 0.4cm;
  font-size: 12pt;
  line-height: 1.4;
}
.cover-natureza {
  margin-left: 7cm;
  text-align: justify;
  font-size: 10pt;
  line-height: 1.3;
}
.cover-foot {
  font-size: 12pt;
  font-weight: bold;
  line-height: 1.4;
  text-transform: uppercase;
}
.toc-page {
  page-break-after: always;
}
.toc-title {
  text-align: center;
  font-size: 12pt;
  font-weight: bold;
  text-transform: uppercase;
  margin-bottom: 1cm;
}
.toc-list {
  list-style: none;
  padding: 0;
  margin: 0;
}
.toc-list li {
  padding: 6px 0;
  border-bottom: 1px dotted #9ca3af;
  font-size: 11.5pt;
  display: flex;
  justify-content: space-between;
}
.part-banner {
  page-break-before: always;
  border-top: 2pt solid #000000;
  border-bottom: 1pt solid #000000;
  padding: 10px 0;
  margin-bottom: 18px;
}
.part-banner.no-break {
  page-break-before: auto;
}
.part-kicker {
  font-size: 10pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.part-heading {
  font-size: 13pt;
  font-weight: bold;
  text-transform: uppercase;
  margin-top: 4px;
}
.sec-h2 {
  font-size: 12pt;
  font-weight: bold;
  text-transform: uppercase;
  margin: 20px 0 10px 0;
  page-break-after: avoid;
}
.sec-h3 {
  font-size: 12pt;
  font-weight: bold;
  margin: 16px 0 8px 0;
  page-break-after: avoid;
}
.sec-h4 {
  font-size: 11.5pt;
  font-weight: bold;
  font-style: italic;
  margin: 12px 0 6px 0;
  page-break-after: avoid;
}
.body-p {
  margin: 0 0 8px 0;
  text-align: justify;
  text-indent: 1.25cm;
}
.abnt-list {
  margin: 6px 0 12px 1.25cm;
  padding-left: 0.5cm;
}
.abnt-list li {
  margin-bottom: 5px;
  text-align: justify;
}
.note-box {
  margin: 10px 0 12px 1.25cm;
  padding: 8px 12px;
  border-left: 2.5pt solid #000000;
  background: #f9fafb;
  font-size: 10.5pt;
  line-height: 1.35;
  text-align: justify;
}
code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 10pt;
  background: #f3f4f6;
  padding: 1px 4px;
}
.code-block {
  font-family: Consolas, "Courier New", monospace;
  font-size: 9pt;
  line-height: 1.28;
  background: #f9fafb;
  border: 0.75pt solid #d1d5db;
  padding: 10px 12px;
  margin: 10px 0 14px 0;
  white-space: pre-wrap;
  word-break: break-word;
  page-break-inside: avoid;
}
.code-block code {
  background: transparent;
  padding: 0;
  font-size: 9pt;
}
.table-caption {
  font-size: 10pt;
  font-weight: bold;
  margin: 14px 0 4px 0;
  page-break-after: avoid;
}
.abnt-table {
  width: 100%;
  border-collapse: collapse;
  margin: 6px 0 14px 0;
  font-size: 9.5pt;
  line-height: 1.25;
}
.abnt-table thead tr {
  border-top: 1.5pt solid #000000;
  border-bottom: 1pt solid #000000;
  background: #f3f4f6;
}
.abnt-table th {
  text-align: left;
  padding: 6px 7px;
  font-weight: bold;
  vertical-align: top;
}
.abnt-table td {
  padding: 5px 7px;
  border-bottom: 0.5pt solid #d1d5db;
  vertical-align: top;
  text-align: left;
}
.abnt-table tbody tr:last-child td {
  border-bottom: 1.5pt solid #000000;
}
.abnt-table tr {
  page-break-inside: avoid;
}
.abnt-figure {
  margin: 14px 0 16px 0;
  text-align: center;
  page-break-inside: avoid;
}
.abnt-figure img {
  max-width: 100%;
  max-height: 10.5cm;
  border: 0.75pt solid #d1d5db;
}
.fig-caption {
  font-size: 10pt;
  font-weight: bold;
  margin-bottom: 6px;
}
.fig-source {
  font-size: 10pt;
  margin-top: 4px;
}
.repo-box {
  border: 1.2pt solid #000000;
  padding: 14px 16px;
  margin: 12px 0 18px 0;
  background: #f9fafb;
}
"""


def render_pdf_from_html(html_str, output_pdf_path):
    os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_str)
        temp_html = tf.name

    try:
        subprocess.run([
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={output_pdf_path}",
            f"file:///{temp_html.replace(os.sep, '/')}"
        ], check=True)
        print("✓ PDF gerado com sucesso:", output_pdf_path)
    finally:
        if os.path.exists(temp_html):
            os.remove(temp_html)


def gerar_pdf_itens_1_2_4():
    readme_md = open(os.path.join(BASE_DIR, "README.md"), encoding="utf-8").read()
    manual_md = open(os.path.join(DOCS_DIR, "manual-tecnico-parcial.md"), encoding="utf-8").read()
    banco_md = open(os.path.join(DOCS_DIR, "estrutura-banco-de-dados.md"), encoding="utf-8").read()

    # Remove o título principal H1 do README para encaixar sob o cabeçalho da Parte II
    readme_lines = [ln for ln in readme_md.splitlines() if not ln.startswith("# FreeLA")]
    readme_html = md_to_abnt_html("\n".join(readme_lines), IMG_DIR, drop_top_header=False)
    manual_html = md_to_abnt_html(manual_md, IMG_DIR, drop_top_header=True)
    banco_html = md_to_abnt_html(banco_md, IMG_DIR, drop_top_header=True)

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>FreeLA — Entrega Final do Semestre (Itens 1, 2 e 4)</title>
<style>{ABNT_CSS}</style>
</head>
<body>

  <section class="cover-page">
    <div>
      <div class="cover-inst">
        CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)<br>
        CURSO DE GRADUAÇÃO EM ENGENHARIA DE SOFTWARE<br>
        PRÁTICAS EXTENSIONISTAS INTEGRADORAS III
      </div>
      <div class="cover-authors">
        VINICIUS MARCELLO SIMÕES<br>
        KAIQUE · CAIO · YAGO<br>
        LUCAS AUGUSTO · LUCAS GABRIEL
      </div>
    </div>

    <div class="cover-title-box">
      <div class="cover-title">PROJETO FREELA: PLATAFORMA SAAS DE SERVIÇOS RESIDENCIAIS COM CUSTÓDIA FINANCEIRA (ESCROW)</div>
      <div class="cover-subtitle">Documentação Consolidada da Versão Final do Semestre<br>(Itens 1, 2 e 4 — Repositório GitHub, README, Manual Técnico Parcial e Estrutura do Banco de Dados)</div>
    </div>

    <div class="cover-natureza">
      Documentação técnica final apresentada à disciplina de Práticas Extensionistas Integradoras III do Curso de Engenharia de Software do Centro Universitário de Barra Mansa (UBM), sob orientação da Profa. Ma. Laila Alves Santos.<br><br>
      <strong>Nota:</strong> O Item 3 (Product Backlog Atualizado) segue anexado separadamente em formato de planilha (<code>.xls</code> / <code>.xlsx</code>), conforme instrução de envio no AVA.
    </div>

    <div class="cover-foot">
      BARRA MANSA / VOLTA REDONDA — RJ<br>
      DEZEMBRO DE 2026
    </div>
  </section>

  <section class="toc-page">
    <div class="toc-title">SUMÁRIO DA ENTREGA FINAL</div>
    <ul class="toc-list">
      <li><span><strong>ITEM 1 — LINK OFICIAL DO REPOSITÓRIO NO GITHUB (CRITÉRIO C1)</strong></span><span>Parte I</span></li>
      <li><span><strong>ITEM 2A — README DO PROJETO (CRITÉRIO C2)</strong></span><span>Parte II</span></li>
      <li><span><strong>ITEM 2B — MANUAL TÉCNICO PARCIAL — SEGUINDO O TEMPLATE (CRITÉRIO C2)</strong></span><span>Parte III</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;1. Público-alvo e tarefas</span><span>Seção 1</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;2. Arquitetura Básica (Opção C)</span><span>Seção 2</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;3. Referência da API RESTful (Opção B1 — 28 Rotas)</span><span>Seção 3</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;4. Próximas seções previstas</span><span>Seção 4</span></li>
      <li><span><strong>ITEM 4 — ESTRUTURA DO BANCO DE DADOS E DER (CRITÉRIO C4)</strong></span><span>Parte IV</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;1. Persistência SQLite Nativa e Integridade Referencial</span><span>Seção 1</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;2. Diagrama Entidade-Relacionamento (8 Tabelas)</span><span>Seção 2</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;3. Dicionário de Dados Completo (schema.sql)</span><span>Seção 3</span></li>
      <li><span>&nbsp;&nbsp;&nbsp;&nbsp;4. Cardinalidades, Coerência e Migração PostgreSQL 16</span><span>Seções 4–6</span></li>
    </ul>
  </section>

  <!-- ITEM 1 -->
  <div class="part-banner no-break">
    <div class="part-kicker">ITEM 1 DA ENTREGA FINAL — CRITÉRIO C1</div>
    <div class="part-heading">LINK DO REPOSITÓRIO OFICIAL NO GITHUB E FICHA TÉCNICA</div>
  </div>

  <div class="repo-box">
    <div><strong>Repositório Público Oficial no GitHub:</strong></div>
    <div style="font-size: 13pt; margin: 6px 0;"><a href="https://github.com/ViniMSimoes/freela">https://github.com/ViniMSimoes/freela</a></div>
    <div style="font-size: 10.5pt; margin-top: 6px;">
      <strong>Branch Principal:</strong> <code>main</code> &nbsp;|&nbsp;
      <strong>Integração Contínua:</strong> <code>.github/workflows/ci.yml</code> (Node.js 22.x e 24.x) &nbsp;|&nbsp;
      <strong>Testes Automatizados:</strong> 26/26 aprovados (<code>npm test</code>)
    </div>
  </div>

  <p class="body-p">O repositório acima concentra todo o código-fonte funcional da plataforma FreeLA (camada de apresentação SPA em <code>public/</code>, API REST e motor de custódia em <code>src/</code>, modelo relacional DDL em <code>src/database/schema.sql</code>, suíte automatizada em <code>tests/api.test.js</code> e documentação de engenharia em <code>docs/</code>).</p>
  <p class="body-p">Todas as observações registradas na reunião de acompanhamento de 13/11/2026 foram integralmente saneadas no código e nos documentos: exigência explícita do Node.js <code>&gt;= 22.5.0</code> com aviso experimental documentado, carregamento real do arquivo <code>.env</code> via <code>dotenv</code>, leitura dinâmica de <code>DB_PATH</code>, ativação de <code>PRAGMA foreign_keys = ON</code>, bloqueio de aprovação prematura em <code>EM_EXECUCAO</code> (<code>HTTP 400</code>), verificação estrita de titularidade (<code>HTTP 403</code>), autenticação <code>scrypt</code> com isolamento multi-tenant por conta e remoção de cópias binárias de dentro de <code>docs/</code>.</p>

  <!-- ITEM 2A: README -->
  <div class="part-banner">
    <div class="part-kicker">ITEM 2 (PARTE A) DA ENTREGA FINAL — CRITÉRIO C2</div>
    <div class="part-heading">README DO PROJETO (INSTALAÇÃO, EXECUÇÃO, TESTES E CAPTURAS REAIS)</div>
  </div>
  {readme_html}

  <!-- ITEM 2B: MANUAL TÉCNICO PARCIAL -->
  <div class="part-banner">
    <div class="part-kicker">ITEM 2 (PARTE B) DA ENTREGA FINAL — CRITÉRIO C2</div>
    <div class="part-heading">MANUAL TÉCNICO PARCIAL (SEGUINDO INTEGRALMENTE O TEMPLATE DA DISCIPLINA)</div>
  </div>
  {manual_html}

  <!-- ITEM 4: ESTRUTURA DO BANCO DE DADOS -->
  <div class="part-banner">
    <div class="part-kicker">ITEM 4 DA ENTREGA FINAL — CRITÉRIO C4</div>
    <div class="part-heading">ESTRUTURA DO BANCO DE DADOS, DER E DICIONÁRIO DAS 8 TABELAS</div>
  </div>
  {banco_html}

</body>
</html>
"""
    out_pdf = os.path.join(DESKTOP_ROOT, "FreeLA_Entrega_Final_Itens_1_2_4.pdf")
    render_pdf_from_html(html_doc, out_pdf)


def gerar_pdf_defesa_c5_c6_c7():
    c5_md = open(os.path.join(DOCS_DIR, "planejamento-apis-ci.md"), encoding="utf-8").read()
    c6_md = open(os.path.join(DOCS_DIR, "evidencias-extensionistas.md"), encoding="utf-8").read()
    c7_md = open(os.path.join(DOCS_DIR, "roteiro-apresentacao-defesa.md"), encoding="utf-8").read()

    c5_html = md_to_abnt_html(c5_md, IMG_DIR, drop_top_header=True)
    c6_html = md_to_abnt_html(c6_md, IMG_DIR, drop_top_header=True)
    c7_html = md_to_abnt_html(c7_md, IMG_DIR, drop_top_header=True)

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>FreeLA — Critérios C5, C6 e C7 (Apresentação e Defesa Final)</title>
<style>{ABNT_CSS}</style>
</head>
<body>

  <section class="cover-page">
    <div>
      <div class="cover-inst">
        CENTRO UNIVERSITÁRIO DE BARRA MANSA (UBM)<br>
        CURSO DE GRADUAÇÃO EM ENGENHARIA DE SOFTWARE<br>
        PRÁTICAS EXTENSIONISTAS INTEGRADORAS III
      </div>
      <div class="cover-authors">
        VINICIUS MARCELLO SIMÕES<br>
        KAIQUE · CAIO · YAGO<br>
        LUCAS AUGUSTO · LUCAS GABRIEL
      </div>
    </div>

    <div class="cover-title-box">
      <div class="cover-title">PROJETO FREELA — CRITÉRIOS FINAIS C5, C6 E C7</div>
      <div class="cover-subtitle">Planejamento das APIs e Integração Contínua (C5), Evidências Extensionistas (C6) e Roteiro de Apresentação e Defesa Técnica (C7)</div>
    </div>

    <div class="cover-natureza">
      Caderno técnico de apoio para as reuniões finais de avaliação e defesa do projeto FreeLA (04/12 e 11/12/2026), sob orientação da Profa. Ma. Laila Alves Santos.
    </div>

    <div class="cover-foot">
      BARRA MANSA / VOLTA REDONDA — RJ<br>
      DEZEMBRO DE 2026
    </div>
  </section>

  <div class="part-banner no-break">
    <div class="part-kicker">CRITÉRIO C5 (1,5 PONTO)</div>
    <div class="part-heading">PLANEJAMENTO DAS APIS E ESTRATÉGIA DE INTEGRAÇÃO CONTÍNUA</div>
  </div>
  {c5_html}

  <div class="part-banner">
    <div class="part-kicker">CRITÉRIO C6 (1,5 PONTO)</div>
    <div class="part-heading">EVIDÊNCIAS EXTENSIONISTAS E RASTREABILIDADE DE MUDANÇAS</div>
  </div>
  {c6_html}

  <div class="part-banner">
    <div class="part-kicker">CRITÉRIO C7 (2,0 PONTOS)</div>
    <div class="part-heading">ROTEIRO DE APRESENTAÇÃO FINAL E BANCO DE RESPOSTAS DA DEFESA</div>
  </div>
  {c7_html}

</body>
</html>
"""
    out_pdf = os.path.join(DESKTOP_DEFESA, "FreeLA_Defesa_Sexta_C5_C6_C7.pdf")
    render_pdf_from_html(html_doc, out_pdf)


def gerar_instrucoes_txt():
    txt_path = os.path.join(DESKTOP_ROOT, "COMO_ENVIAR_NO_AVA_SEXTA.txt")
    conteudo = """========================================================================
 GUIA RÁPIDO DE ENVIO NO AVA (VERSÃO FINAL DO SEMESTRE — SEXTA 04/12)
========================================================================

Conforme a instrução publicada pela Profa. Ma. Laila Alves Santos:
"gere um pdf com os itens 1, 2 e 4; anexe o pdf e o xls com o item 3."

ARQUIVOS PRONTOS NESTA PASTA PARA ANEXAR NO AVA:

1) FreeLA_Entrega_Final_Itens_1_2_4.pdf
   -> Contém consolidados e formatados no padrão ABNT:
      - Item 1: Link oficial do repositório no GitHub + ficha técnica
      - Item 2: README completo (com prints reais e 26 testes) + Manual Técnico Parcial (seguindo o template das Seções 1, 2, 3 e 4 com todas as 28 rotas)
      - Item 4: Estrutura completa do Banco de Dados (8 tabelas alinhadas 100% ao schema.sql, DER atualizado, PRAGMA foreign_keys = ON, cardinalidade 1:N mútua e migração PostgreSQL)

2) FreeLA_Product_Backlog_Atualizado.xls
   -> Contém o Item 3 (Product Backlog atualizado na versão atual da planilha):
      - 20 itens numerados de 1 a 20 (100% implementados e testados)
      - Fórmulas ativas no Painel de Acompanhamento (Must, Should, Could, Habilitadores e RNFs)
      - Aba dedicada de Evolução/Changelog mostrando o que mudou desde a entrega de 16/10
   (Observação: incluímos também "FreeLA_Product_Backlog_Atualizado.xlsx" caso prefira anexar ou abrir no Excel moderno.)

TEXTO SUGERIDO PARA COLAR NO CAMPO DE COMENTÁRIO DO AVA:
------------------------------------------------------------------------
Repositório oficial no GitHub (Item 1): https://github.com/ViniMSimoes/freela

Seguem em anexo:
1. PDF consolidado contendo os Itens 1 (Repositório), 2 (README e Manual Técnico Parcial seguindo o template) e 4 (Estrutura do Banco de Dados e DER atualizado).
2. Planilha (.xls) contendo o Item 3 (Product Backlog atualizado e priorizado, com histórico de evolução).

Equipe: Vinicius Marcello Simões, Kaique, Caio, Yago, Lucas Augusto e Lucas Gabriel.
------------------------------------------------------------------------

PASTA EXTRA PARA A REUNIÃO DE SEXTA-FEIRA (04/12):
- Veja a subpasta "Apoio_Apresentacao_Sexta_C5_C6_C7/FreeLA_Defesa_Sexta_C5_C6_C7.pdf"
  com o planejamento das APIs + CI (C5), evidências extensionistas (C6), divisão de falas entre os 6 integrantes e respostas prontas para as perguntas técnicas da professora (C7).
"""
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print("✓ Guia de envio gerado:", txt_path)


if __name__ == "__main__":
    gerar_pdf_itens_1_2_4()
    gerar_pdf_defesa_c5_c6_c7()
    gerar_instrucoes_txt()
