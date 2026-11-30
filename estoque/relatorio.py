"""
Geração de relatórios em PDF e CSV (RF07, UC-5).
Utiliza ReportLab para PDF e csv nativo do Python.
"""
import csv
import io
from datetime import date

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT


AZUL_REDE = colors.HexColor('#3AAEE0')
AZUL_ESCURO = colors.HexColor('#1A6A9A')
CINZA_CLARO = colors.HexColor('#F5F7FA')


def gerar_pdf_relatorio(movs, data_inicio=None, data_fim=None):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=2 * cm,
        bottomMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle(
        'titulo', parent=styles['Title'],
        textColor=AZUL_ESCURO, fontSize=16, spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        'sub', parent=styles['Normal'],
        textColor=colors.grey, fontSize=9, spaceAfter=12,
    )

    elementos = []

    # Cabeçalho
    elementos.append(Paragraph('Rede Easy Saúde', titulo_style))
    elementos.append(Paragraph('Sistema de Gestão de Estoque', sub_style))

    periodo = ''
    if data_inicio and data_fim:
        periodo = f'Período: {data_inicio.strftime("%d/%m/%Y")} a {data_fim.strftime("%d/%m/%Y")}'
    elif data_inicio:
        periodo = f'A partir de {data_inicio.strftime("%d/%m/%Y")}'
    elif data_fim:
        periodo = f'Até {data_fim.strftime("%d/%m/%Y")}'
    else:
        periodo = 'Período: todos os registros'

    elementos.append(Paragraph(f'Relatório de Movimentações  |  {periodo}', sub_style))
    elementos.append(Spacer(1, 0.3 * cm))

    # Tabela
    cabecalho = ['#', 'Data/Hora', 'Produto', 'SKU', 'Tipo', 'Quantidade', 'Usuário', 'Observação']
    dados = [cabecalho]

    tipo_cores = {'ENTRADA': colors.HexColor('#D4EDDA'), 'SAIDA': colors.HexColor('#F8D7DA'), 'AJUSTE': colors.HexColor('#FFF3CD')}

    for i, mov in enumerate(movs, 1):
        dados.append([
            str(i),
            mov.data_hora.strftime('%d/%m/%Y %H:%M'),
            mov.produto.nome[:30],
            mov.produto.codigo_sku or '—',
            mov.get_tipo_display(),
            str(mov.quantidade),
            mov.usuario.get_full_name() or mov.usuario.username,
            (mov.observacao[:40] + '...') if len(mov.observacao) > 40 else mov.observacao,
        ])

    col_widths = [1*cm, 3.5*cm, 6*cm, 2.5*cm, 2.5*cm, 2.5*cm, 4*cm, 5.5*cm]
    tabela = Table(dados, colWidths=col_widths, repeatRows=1)

    estilo = TableStyle([
        # Cabeçalho
        ('BACKGROUND', (0, 0), (-1, 0), AZUL_REDE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        # Dados
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (0, 1), (1, -1), 'CENTER'),
        ('ALIGN', (5, 1), (5, -1), 'CENTER'),
        ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ('TOPPADDING', (0, 1), (-1, -1), 5),
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDDDDD')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, CINZA_CLARO]),
    ])
    tabela.setStyle(estilo)
    elementos.append(tabela)

    # Rodapé
    elementos.append(Spacer(1, 0.5 * cm))
    rodape_style = ParagraphStyle('rodape', parent=styles['Normal'], fontSize=7, textColor=colors.grey, alignment=TA_LEFT)
    elementos.append(Paragraph(
        f'Gerado em {date.today().strftime("%d/%m/%Y")} · Total de registros: {movs.count()} · Rede Easy Saúde — Sistema de Gestão de Estoque',
        rodape_style
    ))

    doc.build(elementos)
    buffer.seek(0)
    return buffer


def gerar_csv_relatorio(movs):
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow(['#', 'Data/Hora', 'Produto', 'SKU', 'Tipo', 'Quantidade', 'Usuário', 'Observação'])
    for i, mov in enumerate(movs, 1):
        writer.writerow([
            i,
            mov.data_hora.strftime('%d/%m/%Y %H:%M'),
            mov.produto.nome,
            mov.produto.codigo_sku or '',
            mov.get_tipo_display(),
            mov.quantidade,
            mov.usuario.get_full_name() or mov.usuario.username,
            mov.observacao,
        ])
    return output.getvalue()
