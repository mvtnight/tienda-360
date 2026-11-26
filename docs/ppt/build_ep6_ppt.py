# -*- coding: utf-8 -*-
"""
Genera la presentación EP6 de Pedidos360 (DSY1107).

Uso:
    python docs/ppt/build_ep6_ppt.py

Salida:
    docs/EP6-Pedidos360-Presentacion.pptx
"""
from __future__ import annotations

import os
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
EVID = ROOT / "docs" / "evidencias"
OUT = ROOT / "docs" / "EP6-Pedidos360-Presentacion.pptx"

# ---------------------------------------------------------------- paleta
B900 = RGBColor(0x08, 0x1A, 0x2E)
B800 = RGBColor(0x0D, 0x2A, 0x47)
B700 = RGBColor(0x14, 0x44, 0x6F)
B600 = RGBColor(0x25, 0x63, 0xEB)
B500 = RGBColor(0x3B, 0x82, 0xF6)
ACC = RGBColor(0x06, 0xB6, 0xD4)
ACC_SOFT = RGBColor(0xA5, 0xF3, 0xFC)
BG = RGBColor(0xF5, 0xF8, 0xFC)
BG_ALT = RGBColor(0xEA, 0xF1, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE3, 0xEA, 0xF3)
BORDER_STRONG = RGBColor(0xCB, 0xD7, 0xE6)
TEXT = RGBColor(0x1B, 0x2A, 0x3D)
TEXT_STRONG = RGBColor(0x08, 0x1A, 0x2E)
MUTED = RGBColor(0x64, 0x74, 0x8B)
OK = RGBColor(0x0F, 0x8A, 0x4B)
OK_BG = RGBColor(0xE3, 0xF8, 0xEC)
WARN = RGBColor(0xA1, 0x5C, 0x00)
WARN_BG = RGBColor(0xFF, 0xF5, 0xDC)
DANGER = RGBColor(0xC6, 0x28, 0x28)
DANGER_BG = RGBColor(0xFD, 0xEC, 0xEF)
INFO = RGBColor(0x0B, 0x6E, 0xA8)
INFO_BG = RGBColor(0xE3, 0xF3, 0xFD)
TERM_BG = RGBColor(0x0B, 0x12, 0x20)
TERM_TXT = RGBColor(0xCB, 0xD5, 0xE1)
TERM_OK = RGBColor(0x4A, 0xDE, 0x80)
TERM_ACC = RGBColor(0x67, 0xE8, 0xF9)

FONT = "Segoe UI"
MONO = "Consolas"

SW, SH = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]

SLIDE_NO = {"n": 0}


# ---------------------------------------------------------------- helpers
def _noline(shape):
    shape.line.fill.background()


def solid(shape, rgb, alpha=None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb
    if alpha is not None:
        spPr = shape.fill._xPr
        sf = spPr.find(qn("a:solidFill"))
        if sf is not None:
            clr = sf.find(qn("a:srgbClr"))
            if clr is not None:
                a = etree.SubElement(clr, qn("a:alpha"))
                a.set("val", str(int(alpha * 1000)))


def rect(slide, x, y, w, h, fill, line=None, radius=0.06, alpha=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    solid(s, fill, alpha)
    if line is None:
        _noline(s)
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.text_frame.word_wrap = True
    return s


def tx(slide, x, y, w, h, text, size=16, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
       font=FONT, anchor=MSO_ANCHOR.TOP, spacing=None, line_spacing=None, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        if spacing is not None:
            r.font._rPr.set("spc", str(spacing))
    return tb


def para(tf, text, size=15, bold=False, color=TEXT, space_before=0, space_after=0,
         align=PP_ALIGN.LEFT, font=FONT, line_spacing=None, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if line_spacing:
        p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return p


def text_in(shape, lines, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.MIDDLE, font=FONT, space=4, margins=0.12):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margins)
    tf.margin_top = tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = anchor
    for i, item in enumerate(lines):
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("space", space))
        r = p.add_run()
        r.text = item["t"]
        r.font.name = item.get("font", font)
        r.font.size = Pt(item.get("size", size))
        r.font.bold = item.get("bold", bold)
        r.font.color.rgb = item.get("color", color)


def pill(slide, x, y, w, text, fill, fg, size=10.5, h=0.3, bold=True):
    s = rect(slide, x, y, w, h, fill, None, radius=0.5)
    text_in(s, [{"t": text, "size": size, "bold": bold, "color": fg, "align": PP_ALIGN.CENTER}],
            margins=0.04)
    return s


def arrow(slide, x, y, w, h, color=B500, shape=MSO_SHAPE.RIGHT_ARROW):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    solid(s, color)
    _noline(s)
    return s


def pic_fit(slide, path, x, y, max_w, max_h, border=True):
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    left = x + (max_w - w) / 2
    top = y + (max_h - h) / 2
    pic = slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(w))
    if border:
        pic.line.color.rgb = BORDER_STRONG
        pic.line.width = Pt(0.75)
    return pic


def new_slide(bg=BG, footer=True, dark=False):
    s = prs.slides.add_slide(BLANK)
    bgr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bgr.shadow.inherit = False
    solid(bgr, bg)
    _noline(bgr)
    SLIDE_NO["n"] += 1
    if footer:
        line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(6.98), Inches(11.93), Pt(1))
        line.shadow.inherit = False
        solid(line, BORDER_STRONG if not dark else B700)
        _noline(line)
        tx(s, 0.7, 7.08, 6, 0.25, "Pedidos360 · DSY1107 · EP6", 9,
           color=MUTED if not dark else ACC_SOFT)
        tx(s, 10.6, 7.08, 2.03, 0.25, f"{SLIDE_NO['n']:02d}", 9,
           color=MUTED if not dark else ACC_SOFT, align=PP_ALIGN.RIGHT)
    return s


def header(s, kicker, title, sub=None):
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(0.62), Inches(0.055), Inches(0.52))
    bar.shadow.inherit = False
    solid(bar, ACC)
    _noline(bar)
    tx(s, 0.9, 0.58, 10.5, 0.25, kicker.upper(), 10.5, True, ACC, spacing=140)
    tx(s, 0.9, 0.84, 11.6, 0.5, title, 27, True, TEXT_STRONG)
    if sub:
        tx(s, 0.9, 1.36, 11.6, 0.35, sub, 12.5, False, MUTED)


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def card(s, x, y, w, h, title=None, fill=WHITE, line=BORDER, title_color=TEXT_STRONG,
         title_size=13, pad=0.18, accent=None):
    c = rect(s, x, y, w, h, fill, line, radius=0.05)
    if accent:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.12), Inches(0.045), Inches(h - 0.24))
        bar.shadow.inherit = False
        solid(bar, accent)
        _noline(bar)
    if title:
        tx(s, x + pad, y + 0.14, w - 2 * pad, 0.3, title, title_size, True, title_color)
    return c


def kpi(s, x, y, w, value, label, color=B600, h=0.92):
    c = rect(s, x, y, w, h, WHITE, BORDER, radius=0.06)
    tx(s, x + 0.14, y + 0.09, w - 0.28, 0.4, value, 19, True, color)
    tx(s, x + 0.14, y + 0.5, w - 0.28, 0.3, label, 9.2, False, MUTED)
    return c


def table(s, x, y, w, rows, col_widths, header_fill=B900, font_size=10.5, row_h=0.32,
          header_size=10, aligns=None, bold_first_col=False):
    nrows, ncols = len(rows), len(rows[0])
    gf = s.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(row_h * nrows))
    tbl = gf.table
    tbl.first_row = False
    tbl.horz_banding = False
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h if r else row_h + 0.04)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else RGBColor(0xF1, 0xF5, 0xFB)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = (aligns[c] if aligns else PP_ALIGN.LEFT)
            run = p.add_run()
            run.text = str(val)
            run.font.name = FONT
            run.font.size = Pt(header_size if r == 0 else font_size)
            run.font.bold = (r == 0) or (bold_first_col and c == 0)
            run.font.color.rgb = WHITE if r == 0 else TEXT
    return tbl


def terminal(s, x, y, w, h, lines, title="PowerShell", size=10.5):
    rect(s, x, y, w, h, TERM_BG, None, radius=0.04)
    bar = rect(s, x, y, w, 0.28, RGBColor(0x16, 0x22, 0x36), None, radius=0.12)
    for i, col in enumerate((RGBColor(0xF8, 0x71, 0x71), RGBColor(0xFB, 0xBF, 0x24), RGBColor(0x34, 0xD3, 0x99))):
        d = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.12 + i * 0.16), Inches(y + 0.09), Inches(0.1), Inches(0.1))
        d.shadow.inherit = False
        solid(d, col)
        _noline(d)
    tx(s, x + 0.62, y + 0.05, w - 0.8, 0.2, title, 8.5, False, RGBColor(0x94, 0xA3, 0xB8), font=MONO)
    tb = s.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.38), Inches(w - 0.32), Inches(h - 0.46))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(lines):
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(item.get("space", 1.5))
        r = p.add_run()
        r.text = item["t"]
        r.font.name = MONO
        r.font.size = Pt(item.get("size", size))
        r.font.bold = item.get("bold", False)
        r.font.color.rgb = item.get("color", TERM_TXT)
    return tb


def bullets(s, x, y, w, h, items, size=13.5, color=TEXT, gap=7, bullet_color=ACC, line_spacing=1.05):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(item.get("gap", gap))
        p.line_spacing = line_spacing
        r1 = p.add_run()
        r1.text = "•  "
        r1.font.name = FONT
        r1.font.size = Pt(item.get("size", size))
        r1.font.bold = True
        r1.font.color.rgb = item.get("bullet", bullet_color)
        parts = item["t"].split("|")
        for j, part in enumerate(parts):
            r = p.add_run()
            r.text = part
            r.font.name = FONT
            r.font.size = Pt(item.get("size", size))
            r.font.bold = (j == 0 and len(parts) > 1) or item.get("bold", False)
            r.font.color.rgb = item.get("color", color) if j == 0 else MUTED
    return tb


# ================================================================ SLIDE 1
s = new_slide(B900, footer=False)
# decoración
for (cx, cy, d, col, a) in [(11.2, -1.2, 4.6, B700, 55), (12.4, 5.6, 3.2, B600, 22), (-1.0, 5.9, 2.6, ACC, 14)]:
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(d), Inches(d))
    o.shadow.inherit = False
    solid(o, col, a)
    _noline(o)
# marca
logo = rect(s, 0.85, 0.75, 0.62, 0.62, B600, None, radius=0.22)
text_in(logo, [{"t": "P360", "size": 12, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}], margins=0.02)
tx(s, 1.6, 0.83, 4, 0.28, "PEDIDOS360 · LOGISTICS CLOUD", 10.5, True, ACC_SOFT, spacing=120)

tx(s, 0.85, 1.95, 11.4, 0.3, "EVALUACIÓN PARCIAL N° 6 · DSY1107 DESARROLLO CLOUD NATIVE I", 11.5, True, ACC, spacing=120)
tx(s, 0.85, 2.35, 11.6, 1.6, "Pedidos360", 66, True, WHITE)
tx(s, 0.85, 3.62, 10.6, 0.9, "Streaming y analítica en tiempo real\nsin romper la mensajería transaccional", 24, False, RGBColor(0xC7, 0xD7, 0xE8), line_spacing=1.1)

pills = [("Kafka 3 ZK + 3 brokers", B700, ACC_SOFT), ("RabbitMQ 2 nodos", B700, ACC_SOFT),
         ("OAuth2 / OIDC", B700, ACC_SOFT), ("100 % Docker local", B700, ACC_SOFT)]
x = 0.85
for text, fill, fg in pills:
    w = 0.16 + len(text) * 0.088
    pill(s, x, 4.85, w, text, fill, fg, size=10.5, h=0.34)
    x += w + 0.16

line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(5.55), Inches(4.2), Pt(1.2))
line.shadow.inherit = False
solid(line, B700)
_noline(line)
tx(s, 0.85, 5.75, 6.5, 0.3, "Presentación 100 % · 18 % de la asignatura · 5–10 minutos", 11, False, RGBColor(0x94, 0xA3, 0xB8))
tx(s, 0.85, 6.05, 6.5, 0.3, "Equipo Pedidos360 · Noviembre 2026", 11, False, RGBColor(0x94, 0xA3, 0xB8))

tx(s, 9.1, 5.55, 3.4, 0.3, "STACK EN VIVO", 9, True, ACC, spacing=140)
tx(s, 9.1, 5.85, 3.4, 1.0, "SPA :4200\nSwagger :8090\nKafka-ui :8087", 11.5, False, RGBColor(0xC7, 0xD7, 0xE8), font=MONO, line_spacing=1.25)
notes(s, "[~20 s] Saludo y contexto: Pedidos360 es una plataforma logística cloud-native. En EP6 mostramos "
         "streaming con Kafka integrado sobre lo ya construido (identidad, API y RabbitMQ), sin romper nada. "
         "Todo corre en Docker local; los elementos cloud se documentan porque AWS fue dado de baja.")

# ================================================================ SLIDE 2
s = new_slide()
header(s, "Hilo conductor", "Qué vamos a demostrar", "Cinco capas, un solo sistema: identidad → API → mensajería → streaming → operación.")

steps = [
    ("01", "Identidad y acceso", "Entra ID (IDaaS), OAuth2/OIDC con PKCE y JWT validado en 3 capas.", B600),
    ("02", "API y contrato", "API Manager documentado, BFF local y contrato OpenAPI 3 en Swagger.", INFO),
    ("03", "Mensajería transaccional", "RabbitMQ en clúster de 2 nodos: 3 colas + 3 DLQ, exchanges direct y topic.", OK),
    ("04", "Streaming con Kafka", "3 Zookeeper + 3 brokers, 2 tópicos 3/3, eventos y DLT.", ACC),
    ("05", "Operación y supervisión", "Kafka-ui, admin REST, offsets, lag y retención por caso de uso.", WARN),
]
y = 1.85
for num, title, desc, col in steps:
    c = rect(s, 0.7, y, 7.55, 0.86, WHITE, BORDER, radius=0.06)
    badge = rect(s, 0.86, y + 0.19, 0.48, 0.48, col, None, radius=0.24)
    text_in(badge, [{"t": num, "size": 11, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}], margins=0.02)
    tx(s, 1.5, y + 0.13, 2.5, 0.28, title, 12.5, True, TEXT_STRONG)
    tx(s, 1.5, y + 0.42, 6.55, 0.36, desc, 9.8, False, MUTED)
    y += 0.98

c = card(s, 8.55, 1.85, 4.1, 4.72, "Pauta EP6 · 9 indicadores", accent=ACC)
rows = [("Indicador", "Peso"),
        ("1 · Arquitectura Kafka 3+3", "10 %"),
        ("2 · 2 tópicos 3/3", "10 %"),
        ("3 · Kafka UI", "5 %"),
        ("4 · Producción y consumo", "12 %"),
        ("5 · Diseño de eventos", "6 %"),
        ("6 · Reacción en tiempo real", "12 %"),
        ("7 · Administración", "15 %"),
        ("8 · Offsets, lag y distribución", "15 %"),
        ("9 · Casos de uso y retención", "15 %")]
table(s, 8.75, 2.32, 3.7, rows, [2.9, 0.8], font_size=9.2, row_h=0.31, header_size=9,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT])
tx(s, 8.75, 5.72, 3.7, 0.5, "Cada indicador tiene su slide y su evidencia en el repositorio.", 9.5, False, MUTED, italic=True)
notes(s, "[~30 s] Mapa de la presentación: seguimos el recorrido real de una petición y luego el de un evento. "
         "A la derecha, los 9 indicadores de la pauta con su peso; todos se abordan, y los que dependen de la nube "
         "se presentan con su estado honesto (documentados).")

# ================================================================ SLIDE 3
s = new_slide()
header(s, "Arquitectura", "Un sistema, dos caminos para los eventos",
       "La misma petición alimenta la operación transaccional (RabbitMQ) y la analítica (Kafka).")

# fila superior
bw, bh = 2.15, 0.95
y1 = 1.78
boxes = [
    (0.7, "SPA Angular", "MSAL · PKCE\n:4200", B600),
    (3.05, "BFF :8085", "Valida JWT\ny RBAC", B600),
    (5.4, "API Manager", "AWS · documentado\nno activo", MUTED),
    (7.75, "Backend :8090", "Spring Boot\nREST + RBAC", B600),
    (10.1, "PostgreSQL", "Pedidos y estados", B700),
]
for (bx, t1, t2, col) in boxes:
    b = rect(s, bx, y1, bw, bh, WHITE, BORDER_STRONG, radius=0.07)
    tx(s, bx + 0.12, y1 + 0.12, bw - 0.24, 0.3, t1, 11.5, True, TEXT_STRONG)
    tx(s, bx + 0.12, y1 + 0.44, bw - 0.24, 0.42, t2, 8.6, False, MUTED, line_spacing=1.0)
    if col == MUTED:
        b.line.dash_style = 4  # dash
        b.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xFB)
for ax in (2.85, 5.2, 7.55, 9.9):
    arrow(s, ax, y1 + 0.36, 0.2, 0.24, B500)

# banda de eventos
band = rect(s, 0.7, 3.55, 11.55, 2.72, BG_ALT, BORDER, radius=0.04)
tx(s, 0.95, 3.68, 6.5, 0.25, "EVENTOS DE DOMINIO · DOBLE VÍA", 9.5, True, B700, spacing=120)
arrow(s, 8.55, 2.78, 0.28, 0.72, B500, MSO_SHAPE.DOWN_ARROW)

c1 = rect(s, 0.95, 4.02, 5.35, 2.05, WHITE, BORDER, radius=0.05)
tx(s, 1.15, 4.14, 3.4, 0.3, "RabbitMQ · transaccional", 13, True, OK)
tx(s, 1.15, 4.46, 4.95, 0.3, "Clúster 2 nodos · 3 colas + 3 DLQ", 9.6, False, MUTED)
bullets(s, 1.15, 4.78, 4.95, 1.15, [
    "notificaciones, documentos y tickets|, cada una con su DLQ.",
    "Exchanges direct y topic| con routing key por tipo.",
    "Entrega garantizada y reintentos|; no se modifica al sumar Kafka.",
], size=9.6, gap=3)

c2 = rect(s, 6.62, 4.02, 5.35, 2.05, WHITE, BORDER, radius=0.05)
tx(s, 6.82, 4.14, 3.6, 0.3, "Kafka · analítica y auditoría", 13, True, B600)
tx(s, 6.82, 4.46, 4.95, 0.3, "3 Zookeeper + 3 brokers · 2 tópicos 3/3", 9.6, False, MUTED)
bullets(s, 6.82, 4.78, 4.95, 1.15, [
    "pedidos360.pedido.eventos|: analítica en 7 días (delete).",
    "pedidos360.pedido.auditoria|: snapshot por pedido (compact).",
    "Consumer groups separados|: analítica y auditoría.",
], size=9.6, gap=3, bullet_color=B600)

tx(s, 0.7, 6.42, 11.55, 0.35,
   "Kafka complementa a RabbitMQ: agrega observabilidad y analítica sin reemplazar la mensajería de negocio.",
   10.5, True, B700)
notes(s, "[~60 s] Recorrido de una petición: SPA con token → BFF → API Manager (en AWS, hoy documentado) → backend → "
         "PostgreSQL. El backend emite por dos vías: RabbitMQ para lo transaccional y Kafka para analítica/auditoría. "
         "Insistir: Kafka no reemplaza RabbitMQ; conviven.")

# ================================================================ SLIDE 4
s = new_slide()
header(s, "Identidad · IDaaS", "Entra ID + OAuth2/OIDC con PKCE",
       "El mismo JWT se valida en BFF, API Manager y backend. Un token inválido no llega a la lógica de negocio.")

c = card(s, 0.7, 1.75, 6.05, 4.95, "Tenant y usuarios", accent=B600)
rows = [("Elemento", "Valor"),
        ("Proveedor", "Microsoft Entra ID"),
        ("Tenant", "0b4bca41-…-2dbcd055f91d"),
        ("Usuarios", "maria@ · jose@"),
        ("Roles", "PEDIDOS_ADMIN / PEDIDOS_VENDEDOR"),
        ("Audience", "api://6da3f8f4-…"),
        ("Emisor", "sts.windows.net/<tenant>/")]
table(s, 0.92, 2.22, 5.6, rows, [1.55, 4.05], font_size=9.5, row_h=0.36)
tx(s, 0.92, 5.05, 5.6, 0.3, "Flujo Authorization Code + PKCE (MSAL v5)", 10.5, True, B700)
bullets(s, 0.92, 5.38, 5.6, 1.1, [
    "SPA solicita token| con scope api://…/access_as_user.",
    "MSAL renueva sesión| y adjunta Bearer en cada llamada.",
], size=9.8, gap=3)

c = card(s, 7.0, 1.75, 5.63, 4.95, "Validación real (evidencia)", accent=OK)
rows = [("Caso", "Respuesta"),
        ("Sin token", "401 Unauthorized"),
        ("Token inválido / otro issuer", "401 Unauthorized"),
        ("Vendedor: PATCH / DELETE", "403 Forbidden"),
        ("Admin: PATCH estado", "200 OK"),
        ("Admin: DELETE (cancelar)", "204 No Content"),
        ("Preflight CORS", "204 OK")]
table(s, 7.22, 2.22, 5.2, rows, [3.45, 1.75], font_size=9.5, row_h=0.335,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT])
tx(s, 7.22, 4.82, 5.2, 0.9,
   "Validación: firma RS256 contra JWKS, issuer, audience, expiración y roles con @PreAuthorize.",
   9.8, False, TEXT, line_spacing=1.15)
pill(s, 7.22, 5.95, 1.55, "JWKS RS256", INFO_BG, INFO, size=9.5)
pill(s, 8.9, 5.95, 1.55, "iss + aud + exp", INFO_BG, INFO, size=9.5)
pill(s, 10.58, 5.95, 1.84, "RBAC por rol", INFO_BG, INFO, size=9.5)
notes(s, "[~60 s] IDaaS: tenant de Entra ID con usuarios y roles. El frontend usa MSAL con Authorization Code + PKCE. "
         "El token se valida tres veces: BFF, API Manager (cuando estaba en AWS) y backend. "
         "Evidencia: 401 sin token, 401 con token inválido, 403 si el rol no alcanza, 200/204 con admin.")

# ================================================================ SLIDE 5
s = new_slide()
header(s, "API Manager y contrato", "API Gateway documentado + OpenAPI 3 en vivo",
       "AWS fue dado de baja por decisión del proyecto: se documenta la configuración y se demuestra el contrato y la validación local.")

band = rect(s, 0.7, 1.72, 11.93, 0.5, WARN_BG, RGBColor(0xF5, 0xD9, 0x8B), radius=0.05)
text_in(band, [{"t": "Estado cloud: API Manager (API Gateway HTTP API) y despliegue en AWS están documentados, "
                     "no activos. La demo corre 100 % en Docker local.", "size": 10.2, "bold": True, "color": WARN}],
        margins=0.16)

bullets(s, 0.7, 2.45, 5.5, 2.5, [
    "API Gateway HTTP API| con JWT authorizer en todas las rutas.",
    "Criterios idénticos al backend|: issuer del tenant y audience api://….",
    "CORS restringido| a http://localhost:4200 y al dominio de la SPA.",
    "Rutas /api/pedidos/**| proxeadas a ALB → EC2 (documentado).",
    "Equivalente local|: BFF :8085 valida el mismo JWT antes del backend.",
], size=11.2, gap=8)

c = card(s, 0.7, 4.0, 5.5, 1.3, "Guion de demo cloud (documentado)", accent=B600, title_size=11.5)
bullets(s, 0.92, 4.38, 5.05, 0.85, [
    "1. Authorizer JWT| en API Gateway (issuer + audience).",
    "2. CORS| habilitado solo para la SPA.",
    "3. Ruta /api/pedidos| → ALB → EC2.",
], size=9.2, gap=2)

c = card(s, 0.7, 5.5, 5.5, 1.0, None, accent=ACC)
tx(s, 0.95, 5.65, 5.0, 0.8, "Contrato: 5 endpoints REST + health, documentados con springdoc y probados (6/6 tests).",
   10.2, False, TEXT, line_spacing=1.15)

pic_fit(s, EVID / "ppt" / "swagger.png", 6.55, 2.4, 6.08, 4.35)
tx(s, 6.55, 6.8, 6.08, 0.2, "Swagger UI · http://localhost:8090/swagger-ui.html", 8.8, False, MUTED)
notes(s, "[~50 s] Transparencia: la nube está documentada, no activa. Mostramos el API Manager en la documentación "
         "(JWT authorizer, CORS, rutas) y el contrato real en Swagger: /api/pedidos, /{id}, POST, PATCH estado, DELETE. "
         "Todos protegidos con Bearer; sin token devuelve 401.")

# ================================================================ SLIDE 6
s = new_slide()
header(s, "Mensajería transaccional", "RabbitMQ en clúster de 2 nodos",
       "3 colas de negocio, cada una con su DLQ, y exchanges direct + topic. Esta capa no se tocó al incorporar Kafka.")

terminal(s, 0.7, 1.78, 5.7, 2.55, [
    {"t": "PS> docker exec pedidos360-rabbitmq-node1-1 \\", "color": TERM_ACC},
    {"t": "      rabbitmqctl cluster_status", "color": TERM_ACC},
    {"t": "Cluster name: rabbit@rabbitmq-node1", "color": TERM_TXT},
    {"t": "Disk Nodes", "color": TERM_TXT, "bold": True},
    {"t": "rabbit@rabbitmq-node1", "color": TERM_OK},
    {"t": "rabbit@rabbitmq-node2", "color": TERM_OK},
    {"t": "Running Nodes", "color": TERM_TXT, "bold": True},
    {"t": "rabbit@rabbitmq-node1   RabbitMQ 3.13.7", "color": TERM_OK},
    {"t": "rabbit@rabbitmq-node2   RabbitMQ 3.13.7", "color": TERM_OK},
], size=9.0)

rows = [("Cola", "DLQ", "Consumidores"),
        ("notificaciones.pedidos", "notificaciones.pedidos.dlq", "1"),
        ("documentos.pedidos", "documentos.pedidos.dlq", "1"),
        ("tickets.pedidos", "tickets.pedidos.dlq", "1")]
table(s, 0.7, 4.55, 5.7, rows, [1.95, 2.6, 1.15], font_size=9.2, row_h=0.34,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER])

rows = [("Exchange", "Tipo", "Uso"),
        ("pedido.notificacion", "direct", "Routing key exacta"),
        ("pedido.documento", "topic", "Patrón por tipo"),
        ("ticket", "topic", "Patrón por tipo"),
        ("*.dlx", "direct", "Dead-letter")]
table(s, 6.65, 1.78, 5.98, rows, [2.35, 1.0, 2.63], font_size=9.2, row_h=0.34)
tx(s, 6.65, 3.62, 5.98, 0.3, "Colas y exchanges declarados en el broker", 8.8, False, MUTED, italic=True)

c = card(s, 6.65, 3.98, 5.98, 2.45, "Por qué importa", accent=OK)
bullets(s, 6.85, 4.35, 5.6, 2.2, [
    "Transaccional ≠ analítico|: RabbitMQ asegura entrega y reintento por mensaje.",
    "DLQ por cola|: un fallo no bloquea el flujo principal.",
    "Clúster de 2 nodos|: los mensajes se replican entre nodos.",
    "Aislamiento|: Kafka se suma como segunda vía, sin reescribir esta capa.",
], size=10, gap=5, bullet_color=OK)
notes(s, "[~60 s] RabbitMQ sigue igual que en EP3: dos nodos en clúster, tres colas con sus DLQ y exchanges direct/topic. "
         "Lo importante para EP6: Kafka se agregó como una vía paralela, sin modificar colas, exchanges ni consumidores.")

# ================================================================ SLIDE 7
s = new_slide()
header(s, "Arquitectura Kafka", "3 Zookeeper + 3 brokers: disponibilidad real",
       "Zookeeper administra el clúster; los brokers replican datos. Con RF=3 y min.insync=2 se tolera la caída de un broker.")

# kafka-ui
ui = rect(s, 5.05, 1.72, 3.2, 0.55, B900, None, radius=0.1)
text_in(ui, [{"t": "Kafka-ui  ·  :8087", "size": 10.5, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}], margins=0.04)
arrow(s, 6.5, 2.3, 0.26, 0.36, B500, MSO_SHAPE.DOWN_ARROW)

# brokers
bx = [0.75, 3.85, 6.95]
for i, x in enumerate(bx):
    b = rect(s, x, 2.72, 2.85, 1.12, WHITE, B500, radius=0.06)
    tx(s, x + 0.16, 2.84, 2.5, 0.3, f"kafka{i+1}  ·  id {i+1}", 12.5, True, TEXT_STRONG)
    tx(s, x + 0.16, 3.16, 2.5, 0.55, "broker 29092\nlíder de 1 partición · ISR 3/3", 8.6, False, MUTED, line_spacing=1.05)

# panel derecho
c = card(s, 10.1, 1.72, 2.53, 4.9, "Garantías", accent=ACC)
bullets(s, 10.26, 2.12, 2.25, 4.3, [
    "RF = 3| en tópicos y offsets.",
    "min.insync = 2|: escribe si 2 réplicas confirman.",
    "auto-create off|: tópicos explícitos.",
    "ISR 1,2,3| verificado en las 3 particiones.",
    "Réplicas de offsets| RF 3: el grupo se recupera.",
    "Kafka 3.13| · cp-kafka 7.6.1.",
    "KafkaTopics.java|: topología versionada.",
    "Kafka-ui :8087|: administración visual.",
], size=8.8, gap=5, bullet_color=ACC)

# zookeeper
for i, x in enumerate(bx):
    z = rect(s, x, 4.35, 2.85, 0.8, B800, None, radius=0.06)
    tx(s, x + 0.16, 4.5, 2.5, 0.3, f"zoo{i+1}", 11.5, True, WHITE)
    tx(s, x + 0.16, 4.78, 2.5, 0.25, "ensemble · quórum 2/3", 8.4, False, ACC_SOFT)
for x in (2.05, 5.15):
    arrow(s, x, 3.95, 0.24, 0.34, B500, MSO_SHAPE.DOWN_ARROW)

tx(s, 0.75, 5.35, 9.05, 0.3, "Tolerancia a fallos", 11.5, True, TEXT_STRONG)
bullets(s, 0.75, 5.68, 9.05, 1.0, [
    "Si cae 1 broker, el líder se reelige| y no se pierden datos: quedan 2 réplicas sincronizadas (ISR ≥ 2).",
    "Si cae 1 Zookeeper, el ensemble mantiene quórum| (2 de 3); el clúster sigue operando.",
], size=10.2, gap=5)
notes(s, "[~70 s] Arquitectura: tres Zookeeper en ensemble y tres brokers. Cada tópico tiene 3 réplicas y "
         "min.insync.replicas=2: se puede perder un broker sin perder datos ni disponibilidad de escritura. "
         "Los offsets también están replicados 3. Kafka-ui en :8087 administra el clúster.")

# ================================================================ SLIDE 8
s = new_slide()
header(s, "Tópicos", "Dos tópicos, 3 particiones y 3 réplicas",
       "Verificado en vivo: PartitionCount 3, ReplicationFactor 3 e ISR 1,2,3 en ambos tópicos.")

pic_fit(s, EVID / "ppt" / "kafka-ui-topics-crop.png", 6.45, 1.75, 6.18, 2.05)
kpi(s, 6.45, 3.8, 1.98, "3 / 3", "particiones por tópico", B600, h=0.85)
kpi(s, 8.55, 3.8, 1.98, "RF 3", "réplicas por tópico", B700, h=0.85)
kpi(s, 10.65, 3.8, 1.98, "0", "réplicas fuera de sincronía", OK, h=0.85)

terminal(s, 6.45, 4.85, 6.18, 1.75, [
    {"t": "Topic: pedidos360.pedido.eventos", "color": TERM_ACC},
    {"t": "  PartitionCount: 3  ReplicationFactor: 3", "color": TERM_TXT},
    {"t": "  P0 Leader 2 Replicas 2,1,3 Isr 2,1,3", "color": TERM_OK},
    {"t": "  P1 Leader 3 Replicas 3,2,1 Isr 3,2,1", "color": TERM_OK},
    {"t": "  P2 Leader 1 Replicas 1,3,2 Isr 1,3,2", "color": TERM_OK},
    {"t": "Topic: pedidos360.pedido.auditoria", "color": TERM_ACC},
    {"t": "  PartitionCount: 3  ReplicationFactor: 3  compact", "color": TERM_TXT},
    {"t": "  ISR 1,2,3 en las 3 particiones", "color": TERM_OK},
], title="topics-describe.txt · evidencia real", size=8.2)
tx(s, 6.45, 6.68, 6.18, 0.22, "Kafka-ui EP6 · :8087", 8.6, False, MUTED)

rows = [("Tópico", "Part.", "RF", "Limpieza", "Retención"),
        ("pedidos360.pedido.eventos", "3", "3", "delete", "7 días"),
        ("pedidos360.pedido.auditoria", "3", "3", "compact", "30 días"),
        ("*.DLT", "1", "3", "delete", "7 días")]
table(s, 0.7, 1.78, 5.5, rows, [2.3, 0.55, 0.45, 1.0, 1.2], font_size=9.0, row_h=0.38,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

bullets(s, 0.7, 3.55, 5.45, 3.1, [
    "3 particiones| = hasta 3 consumidores en paralelo por grupo.",
    "3 réplicas| = tolerancia a 1 broker caído sin pérdida.",
    "min.insync.replicas=2| evita escrituras sin respaldo.",
    "DLT con RF 3| para no perder mensajes fallidos.",
    "Partición por key|: mismo pedido → misma partición y orden.",
], size=10.6, gap=7)
notes(s, "[~50 s] Los dos tópicos que exige la pauta, ambos con 3 particiones y 3 réplicas. "
         "La captura de Kafka-ui muestra 0 réplicas fuera de sincronía. Retención distinta según el caso de uso: "
         "7 días para eventos, 30 días compactado para auditoría.")

# ================================================================ SLIDE 9
s = new_slide()
header(s, "Diseño de eventos", "Un contrato único, key por pedido",
       "El evento lleva todo lo necesario para analítica y auditoría sin consultar la base de datos.")

terminal(s, 0.7, 1.75, 7.35, 3.45, [
    {"t": "{", "color": TERM_TXT},
    {"t": '  "tipo": "pedido.creado",', "color": TERM_ACC},
    {"t": '  "pedidoId": 6600,', "color": TERM_TXT},
    {"t": '  "cliente": "EP6",', "color": TERM_TXT},
    {"t": '  "email": "ep6@acme.com",', "color": TERM_TXT},
    {"t": '  "estado": "RECIBIDO",', "color": TERM_TXT},
    {"t": '  "total": 123.45,', "color": TERM_TXT},
    {"t": '  "ocurridoEn": 1795730581,', "color": TERM_TXT},
    {"t": '  "detalle": "evidencia kafka 3+3"', "color": TERM_TXT},
    {"t": "}", "color": TERM_TXT},
], title="PedidoStreamEvento · JSON real", size=10.4)

c = card(s, 8.35, 1.75, 4.28, 1.55, "Tipos de evento", accent=B600)
tx(s, 8.55, 2.15, 3.9, 1.1, "pedido.creado\npedido.estado\npedido.cancelado", 11.5, False, TEXT, font=MONO, line_spacing=1.2)

c = card(s, 8.35, 3.5, 4.28, 3.15, "Decisiones de diseño", accent=ACC)
bullets(s, 8.55, 3.92, 3.9, 2.6, [
    "key = pedidoId|: orden garantizado por pedido.",
    "Campos suficientes|: cliente, estado y total para métricas.",
    "ocurridoEn|: permite detectar latencia y reprocesos.",
    "Versionable|: el tipo identifica el contrato.",
    "Reproceso acotado|: 7 días de eventos en el tópico.",
], size=9.8, gap=7, bullet_color=ACC)

tx(s, 0.7, 5.4, 7.3, 1.3,
   "El consumidor no necesita volver a PostgreSQL para calcular analítica: el evento es autocontenido. "
   "Eso reduce latencia y acoplamiento, y permite reprocesar desde el tópico.",
   10.8, False, TEXT, line_spacing=1.2)
notes(s, "[~45 s] Diseño del evento: tipo, pedidoId, cliente, email, estado, total y timestamp. "
         "La key es el pedidoId: garantiza orden por pedido. El evento es autocontenido, así que analítica y "
         "auditoría no dependen de consultar la base.")

# ================================================================ SLIDE 10
s = new_slide()
header(s, "Producción y consumo", "Del REST al evento, sin acoplar servicios",
       "El backend publica; dos consumer groups independientes procesan analítica y auditoría.")

# flujo
flow = [
    (0.7, "POST /api/pedidos", "REST + JWT", B600),
    (3.2, "PedidoService", "BD + outbox lógico", B700),
    (5.7, "KafkaPublisher", "key = pedidoId", ACC),
    (8.2, "Tópicos 3/3", "eventos · auditoría", B800),
    (10.7, "Listeners", "2 grupos", OK),
]
for x, t1, t2, col in flow:
    b = rect(s, x, 1.85, 2.15, 0.95, WHITE, BORDER_STRONG, radius=0.07)
    tx(s, x + 0.12, 1.97, 1.9, 0.3, t1, 10.5, True, TEXT_STRONG)
    tx(s, x + 0.12, 2.3, 1.9, 0.4, t2, 8.2, False, MUTED)
for x in (2.9, 5.4, 7.9, 10.4):
    arrow(s, x, 2.24, 0.22, 0.22, B500)

rows = [("Consumidor", "Group", "Responsabilidad"),
        ("PedidoStreamListener", "pedidos360-analitica", "Métricas y stream en tiempo real"),
        ("AuditoriaStreamService", "pedidos360-auditoria", "Último estado por pedido (compact)")]
table(s, 0.7, 3.15, 11.93, rows, [3.2, 2.85, 5.88], font_size=10, row_h=0.38)

c = card(s, 0.7, 4.45, 5.85, 1.8, "Justificación funcional", accent=OK)
bullets(s, 0.9, 4.85, 5.45, 1.3, [
    "RabbitMQ|: notificar, generar documento y abrir ticket.",
    "Kafka|: analítica histórica y auditoría del pedido.",
    "Cada grupo escala distinto| según su carga.",
], size=9.8, gap=4, bullet_color=OK)

c = card(s, 6.75, 4.45, 5.88, 1.8, "Justificación de performance", accent=B600)
bullets(s, 6.95, 4.85, 5.5, 1.3, [
    "3 particiones|: paralelismo real por grupo.",
    "Productor con batching| y compresión para volumen.",
    "Lectura secuencial por partición|: orden y bajo costo.",
], size=9.8, gap=4, bullet_color=B600)
notes(s, "[~60 s] Flujo completo: el POST pasa por el servicio, persiste y publica. El productor usa el pedidoId como key. "
         "Dos grupos independientes consumen: analítica y auditoría. Cada uno escala por separado y con 3 particiones "
         "puede haber hasta 3 consumidores en paralelo por grupo.")

# ================================================================ SLIDE 11
s = new_slide()
header(s, "Reacción y tolerancia", "Reacción cuasi real + DLT sin perder eventos",
       "El consumidor reacciona al evento; si falla, reintenta y luego deriva a la DLT para análisis.")

steps = [
    ("1", "Evento", "Llega a la partición por key.", B600),
    ("2", "Listener", "Procesa y actualiza la vista.", ACC),
    ("3", "Reintentos", "3 intentos con backoff de 1 s.", WARN),
    ("4", "DLT", "Mensaje fallido a tópico DLT.", DANGER),
]
x = 0.7
for num, t1, t2, col in steps:
    c = rect(s, x, 1.85, 2.75, 1.15, WHITE, BORDER, radius=0.06)
    b = rect(s, x + 0.14, 1.99, 0.36, 0.36, col, None, radius=0.18)
    text_in(b, [{"t": num, "size": 9, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}], margins=0.01)
    tx(s, x + 0.6, 1.98, 2.0, 0.3, t1, 11, True, TEXT_STRONG)
    tx(s, x + 0.14, 2.42, 2.45, 0.45, t2, 8.6, False, MUTED)
    if num != "4":
        arrow(s, x + 2.8, 2.3, 0.18, 0.2, B500)
    x += 2.98

terminal(s, 0.7, 3.3, 7.35, 2.75, [
    {"t": "PS> # 3 mensajes publicados, 1 consumido", "color": TERM_TXT},
    {"t": "GROUP             TOPIC        PART  LAG", "color": TERM_TXT, "bold": True},
    {"t": "ep6-verificacion  ...eventos   0     1", "color": TERM_OK},
    {"t": "ep6-verificacion  ...eventos   1     1", "color": TERM_OK},
    {"t": "ep6-verificacion  ...eventos   2     0", "color": TERM_OK},
    {"t": "", "color": TERM_TXT},
    {"t": "ISR 1,2,3 · min.insync.replicas=2", "color": TERM_TXT},
    {"t": "# FORZAR_KAFKA_DLT -> reintentos -> .DLT", "color": TERM_ACC},
    {"t": "# DLT: pedidos360.pedido.eventos.DLT", "color": TERM_ACC},
], title="Evidencia: consumo y lag", size=9.6)

c = card(s, 8.35, 3.3, 4.28, 2.75, "Qué dispara la reacción", accent=ACC)
bullets(s, 8.55, 3.72, 3.9, 2.4, [
    "Cambio de estado| visible en analítica sin polling.",
    "Auditoría| actualiza el último estado por pedido.",
    "Fallo aislado|: la DLT permite reprocesar sin bloquear.",
    "Trazabilidad|: tipo, pedido y timestamp en cada evento.",
    "DLT con RF 3|: el mensaje fallido tampoco se pierde.",
], size=9.4, gap=5, bullet_color=ACC)
notes(s, "[~50 s] Reacción: el listener procesa el evento apenas llega. Si falla, hay 3 reintentos con backoff y luego "
         "se publica en la DLT. La evidencia muestra lag real (1, 1, 0) con un grupo consumiendo 1 de 3 mensajes.")

# ================================================================ SLIDE 12
s = new_slide()
header(s, "Administración", "Parámetros ajustados con criterio",
       "Particiones, réplicas, retención y grupos se administran por API y por CLI, no a mano en producción.")

rows = [("Parámetro", "Valor", "Por qué"),
        ("Particiones", "3 por tópico", "Paralelismo y distribución de carga"),
        ("Replication factor", "3", "Tolerar 1 broker caído"),
        ("min.insync.replicas", "2", "Consistencia en escrituras"),
        ("Retención eventos", "7 días · delete", "Reproceso acotado de analítica"),
        ("Retención auditoría", "30 días · compact", "Último estado por pedido"),
        ("Consumer groups", "analitica / auditoria", "Escalado y responsabilidades separadas"),
        ("Auto-create topics", "false", "Topología explícita y versionada")]
table(s, 0.7, 1.78, 7.6, rows, [1.95, 2.1, 3.55], font_size=9.4, row_h=0.42)

c = card(s, 8.55, 1.78, 4.08, 1.65, "Admin REST", accent=B600)
tx(s, 8.75, 2.18, 3.7, 1.2, "GET  /admin/kafka/topics\nGET  /admin/kafka/groups\nPOST /admin/kafka/topics\nPOST /admin/kafka/publish",
   9.6, False, TEXT, font=MONO, line_spacing=1.35)

c = card(s, 8.55, 3.6, 4.08, 2.3, "CLI reproducible", accent=ACC)
tx(s, 8.75, 4.0, 3.7, 1.75, "kafka-topics --list\nkafka-topics --describe\nkafka-consumer-groups\n  --describe --all-groups\ndocker exec ep6-kafka1 …",
   8.8, False, TEXT, font=MONO, line_spacing=1.35)

tx(s, 0.7, 5.55, 7.6, 1.0,
   "La topología vive en KafkaTopics.java y en docker-compose.ep6.yml: los cambios se versionan, no se hacen a mano.",
   10.5, False, MUTED, italic=True, line_spacing=1.2)
notes(s, "[~50 s] Administración: 3 particiones por paralelismo, RF 3 y min.insync 2 por disponibilidad y consistencia. "
         "Retención distinta por caso de uso. Los grupos separan responsabilidades. Todo se crea explícitamente y "
         "se administra por el microservicio admin o por CLI.")

# ================================================================ SLIDE 13
s = new_slide()
header(s, "Supervisión", "Offsets, lag y distribución de consumo",
       "Kafka-ui para operación visual y CLI para métricas exactas. El lag se detecta antes de que afecte al negocio.")

rows = [("Group", "Part.", "Offset", "Log-end", "Lag"),
        ("ep6-verificacion", "0", "1", "2", "1"),
        ("ep6-verificacion", "1", "0", "1", "1"),
        ("ep6-verificacion", "2", "0", "0", "0")]
table(s, 0.7, 1.8, 5.6, rows, [2.2, 0.75, 0.85, 0.95, 0.85], font_size=10, row_h=0.4,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
tx(s, 0.7, 3.65, 5.6, 0.3, "Evidencia real · lag.txt / consumer-groups.txt", 8.8, False, MUTED, italic=True)

pill(s, 0.7, 4.05, 1.85, "LAG total = 2", WARN_BG, WARN, size=10)
pill(s, 2.7, 4.05, 2.05, "ISR = 3 / 3", OK_BG, OK, size=10)
pill(s, 4.9, 4.05, 1.4, "0 offline", OK_BG, OK, size=10)

c = card(s, 0.7, 4.55, 5.6, 1.75, "Cómo se resuelve", accent=WARN)
bullets(s, 0.9, 4.95, 5.2, 1.3, [
    "Lag creciente|: sumar consumidores (hasta nº de particiones).",
    "ISR < RF|: revisar broker lento o red antes de escalar.",
    "Reproceso|: resetear offset del grupo con criterio.",
], size=9.5, gap=4, bullet_color=WARN)

pic_fit(s, EVID / "ppt" / "kafka-ui-brokers-crop.png", 6.6, 1.8, 6.03, 1.95)
c = card(s, 6.6, 3.9, 6.03, 2.35, "Lectura operativa", accent=OK)
bullets(s, 6.8, 4.3, 5.65, 1.85, [
    "3 brokers activos| (ids 1, 2 y 3).",
    "Controller activo| y 58 particiones en línea.",
    "ISR 3/3| en ambos tópicos; 0 réplicas fuera de sincronía.",
    "Acción|: el lag se corrige escalando consumidores, no brokers.",
], size=9.4, gap=5, bullet_color=OK)
tx(s, 6.6, 6.38, 6.03, 0.25, "Kafka-ui EP6 · vista de brokers", 8.8, False, MUTED)
notes(s, "[~55 s] Supervisión: la tabla muestra offsets y lag reales del grupo de verificación. "
         "Kafka-ui permite ver brokers y réplicas en vivo. Si el lag crece, se agregan consumidores hasta el número de "
         "particiones; si el ISR baja, se revisa el broker antes de escalar.")

# ================================================================ SLIDE 14
s = new_slide()
header(s, "Casos de uso", "Dos necesidades, dos configuraciones",
       "La retención y la limpieza se eligen por función, no por defecto.")

c1 = card(s, 0.7, 1.8, 5.85, 3.45, "Analítica de pedidos", accent=B600)
tx(s, 0.95, 2.25, 5.3, 0.4, "pedidos360.pedido.eventos", 11.5, True, B600, font=MONO)
bullets(s, 0.95, 2.75, 5.35, 2.85, [
    "Volumen alto y lectura continua| de métricas.",
    "3 particiones| para repartir entre consumidores.",
    "7 días · delete|: ventana de reproceso acotada.",
    "Group pedidos360-analitica| dedicado.",
    "Uso|: tablero operativo, tiempos y conversión.",
    "Replay de 7 días|: reprocesar sin tocar la BD.",
], size=10.2, gap=6, bullet_color=B600)

c2 = card(s, 6.78, 1.8, 5.85, 3.45, "Auditoría y último estado", accent=OK)
tx(s, 7.03, 2.25, 5.3, 0.4, "pedidos360.pedido.auditoria", 11.5, True, OK, font=MONO)
bullets(s, 7.03, 2.75, 5.35, 2.85, [
    "Snapshot por pedido|, no historial infinito.",
    "3 particiones + compact|: conserva el último valor por key.",
    "30 días| para investigación y soporte.",
    "Group pedidos360-auditoria| dedicado.",
    "Uso|: trazabilidad, reclamos y reconstrucción.",
    "Compactación|: el tópico no crece sin límite.",
], size=10.2, gap=6, bullet_color=OK)

tx(s, 0.7, 5.65, 11.9, 0.3, "Ambos casos comparten el mismo contrato de evento: cambia la política de retención, no el productor.",
   10.3, True, B700)
notes(s, "[~45 s] Dos casos: analítica con volumen y ventana corta; auditoría con snapshot compacto y ventana larga. "
         "El mismo evento alimenta ambos; solo cambia la política de retención y limpieza.")

# ================================================================ SLIDE 15
s = new_slide()
header(s, "Evolución EP5 → EP6", "Mismo código, clúster real",
       "EP5 se mantiene intacto y EP6 agrega un compose separado con 3+3 para demostrar alta disponibilidad.")

rows = [("Aspecto", "EP5 · docker-compose.yml", "EP6 · docker-compose.ep6.yml"),
        ("Kafka", "1 broker + 1 Zookeeper", "3 brokers + 3 Zookeeper"),
        ("Réplicas", "1", "3 (min.insync 2)"),
        ("Particiones", "eventos 3 · auditoría 2", "eventos 3 · auditoría 3"),
        ("Kafka-ui", ":8086", ":8087"),
        ("Evidencia", "docs/evidencias/kafka/", "docs/evidencias/kafka-ep6/"),
        ("Uso", "desarrollo diario", "demostración de HA")]
table(s, 0.7, 1.8, 8.4, rows, [1.75, 3.25, 3.4], font_size=9.4, row_h=0.42)

c = card(s, 9.3, 1.8, 3.33, 1.6, "Sin romper EP5", accent=OK)
tx(s, 9.5, 2.22, 3.0, 1.1, "El compose EP5 no se modifica. EP6 corre como proyecto aparte y se detiene sin tocar datos.",
   9.6, False, TEXT, line_spacing=1.15)

c = card(s, 9.3, 3.6, 3.33, 1.85, "Límite del equipo", accent=WARN)
tx(s, 9.5, 4.02, 3.0, 1.3, "Docker con 3,5 GiB: EP5 y EP6 no caben a la vez. Se ejecuta uno por vez para la demo.",
   9.6, False, TEXT, line_spacing=1.15)

terminal(s, 0.7, 5.0, 8.4, 1.7, [
    {"t": "PS> docker compose -p pedidos360-ep6 \\", "color": TERM_ACC},
    {"t": "      -f docker-compose.ep6.yml up -d", "color": TERM_ACC},
    {"t": "PS> .\\infra\\scripts\\evidencias-kafka-ep6.ps1", "color": TERM_ACC},
], size=9.2)
notes(s, "[~45 s] EP5 sigue siendo el entorno de desarrollo: single-node, 3/2 particiones, réplica 1. "
         "EP6 agrega un compose separado con 3+3 y tópicos 3/3. No se tocó el compose de EP5. "
         "Limitación honesta: por RAM se ejecutan uno a la vez.")

# ================================================================ SLIDE 16 (demo)
s = new_slide()
header(s, "Demo en vivo", "El sistema funcionando",
       "Una sola SPA, un contrato OpenAPI y las consolas de mensajería y streaming.")

pic_fit(s, EVID / "ppt" / "spa-home.png", 0.7, 1.75, 7.1, 4.5)
tx(s, 0.7, 6.3, 7.1, 0.25, "SPA Angular · http://localhost:4200", 8.8, False, MUTED)

c = card(s, 8.1, 1.75, 4.53, 4.5, "Qué se muestra", accent=B600)
bullets(s, 8.3, 2.18, 4.15, 3.9, [
    "Landing y dashboard| con datos reales de pedidos.",
    "Swagger| con 5 endpoints protegidos por JWT.",
    "Kafka-ui EP6| con 2 tópicos 3/3 y 3 brokers.",
    "RabbitMQ UI| con 2 nodos y 3 colas + DLQ.",
    "Admin REST| para tópicos, grupos y publicación.",
], size=9.8, gap=8)

pills = [("SPA :4200", 0.7), ("BFF :8085", 2.25), ("Swagger :8090", 3.85), ("Kafka-ui :8087", 5.7), ("RabbitMQ :15672", 7.65)]
for text, px in pills:
    w = 0.18 + len(text) * 0.082
    pill(s, px, 6.6, w, text, BG_ALT, B700, size=9)

tx(s, 8.1, 6.38, 4.53, 0.6, "Si AWS estuviera activo, esta misma SPA apuntaría al API Manager.",
   9.2, False, MUTED, italic=True, line_spacing=1.1)
notes(s, "[~40 s] Demo: la SPA en :4200 con la landing y el dashboard, el contrato en Swagger, Kafka-ui con los "
         "tópicos 3/3 y RabbitMQ con el clúster. Si la nube estuviera activa, la SPA apuntaría al API Manager; "
         "hoy consume el BFF local con la misma validación de JWT.")

# ================================================================ SLIDE 17
s = new_slide()
header(s, "Checklist de la pauta", "Los 12 elementos, con su estado",
       "Lo demostrable en local está en vivo; lo que depende de AWS queda documentado y señalado.")

rows = [("Elemento de la pauta", "Estado", "Dónde se ve"),
        ("Instancia de API Manager en cloud", "Documentado", "docs/api-manager-aws-consola.md"),
        ("API Manager → endpoints del backend", "Documentado", "Guía + Swagger"),
        ("Frontend consume vía API Manager", "Local vía BFF", "Arquitectura · S3/S16"),
        ("API Manager valida JWT (401/403)", "Local equivalente", "S4 · evidencia 401/403"),
        ("Tenant IDaaS + usuarios", "Demostrado", "Entra ID · S4"),
        ("OAuth2/OIDC → JWT", "Demostrado", "MSAL PKCE · S4"),
        ("Backend y frontend en cloud", "Local Docker", "SPA :4200 · S16"),
        ("2 nodos RabbitMQ en clúster", "Demostrado", "rabbitmqctl · S6"),
        ("3 colas + 3 DLQ", "Demostrado", "S6"),
        ("Exchanges direct y topic", "Demostrado", "S6"),
        ("docker-compose con RabbitMQ/Kafka", "Demostrado", "Compose · S15"),
        ("Kafka-ui: 2 tópicos 3/3", "Demostrado", "S8 · captura")]
table(s, 0.7, 1.75, 11.93, rows, [5.2, 2.1, 4.63], font_size=9.3, row_h=0.355, header_size=9.5,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
notes(s, "[~40 s] Checklist explícito de los 12 elementos de la pauta. Siete están demostrados en vivo; "
         "los de nube quedan documentados porque AWS fue dado de baja. No se declara como activo algo que no lo está.")

# ================================================================ SLIDE 17
s = new_slide(B900, footer=False)
for (cx, cy, d, col, a) in [(10.6, -1.4, 5.0, B700, 45), (-1.2, 4.9, 3.0, B600, 25)]:
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(d), Inches(d))
    o.shadow.inherit = False
    solid(o, col, a)
    _noline(o)

tx(s, 0.85, 1.15, 11.5, 0.3, "CONCLUSIONES", 11, True, ACC, spacing=140)
tx(s, 0.85, 1.55, 10.5, 0.7, "Kafka suma analítica sin poner en riesgo la operación", 28, True, WHITE)

cards = [
    ("Disponibilidad", "3 Zookeeper + 3 brokers con RF 3 y min.insync 2: se tolera la caída de un broker sin perder datos.", ACC),
    ("Convivencia", "RabbitMQ sigue siendo la vía transaccional; Kafka agrega analítica y auditoría sin reescribirla.", OK),
    ("Operación", "Kafka-ui, admin REST y CLI permiten ver ISR, offsets y lag, y actuar antes de que afecte al negocio.", B500),
]
x = 0.85
for t, d, col in cards:
    c = rect(s, x, 2.5, 3.75, 1.7, B800, B700, radius=0.06)
    tx(s, x + 0.22, 2.66, 3.3, 0.3, t, 13, True, col)
    tx(s, x + 0.22, 3.0, 3.3, 1.1, d, 9.8, False, RGBColor(0xC7, 0xD7, 0xE8), line_spacing=1.18)
    x += 3.93

line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(5.0), Inches(4.0), Pt(1.2))
line.shadow.inherit = False
solid(line, B700)
_noline(line)
tx(s, 0.85, 5.2, 7.5, 0.5, "Gracias. ¿Preguntas?", 26, True, WHITE)
tx(s, 0.85, 5.85, 7.5, 0.7, "Repositorio y evidencia: github.com/mvtnight/tienda-360", 10.5, False, RGBColor(0x94, 0xA3, 0xB8))

tx(s, 8.7, 5.15, 3.8, 0.3, "DEMO EN VIVO", 9, True, ACC, spacing=140)
tx(s, 8.7, 5.45, 3.8, 1.3, "SPA  :4200\nSwagger  :8090\nKafka-ui  :8087", 11, False, RGBColor(0xC7, 0xD7, 0xE8), font=MONO, line_spacing=1.3)
notes(s, "[~30 s] Cierre: Kafka agrega analítica y auditoría con disponibilidad real, sin romper RabbitMQ ni la identidad. "
         "Quedan preguntas. Si piden la nube, mostrar la documentación y explicar que AWS se dio de baja por decisión del proyecto.")

prs.save(str(OUT))
print(f"OK -> {OUT}  ({len(prs.slides)} slides)")
