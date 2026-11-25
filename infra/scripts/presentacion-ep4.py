#!/usr/bin/env python3
"""Genera la presentacion completa EP3 + EP4 de Pedidos360 (100% rubrica).

Cubre, indicador por indicador, la rubrica interna de EP3 (8 indicadores) y
los requisitos de la presentacion EP4, con notas del orador en cada slide.

Uso:
    python infra/scripts/presentacion-ep4.py
    python infra/scripts/presentacion-ep4.py --out docs/presentacion/Pedidos360-EP3-EP4.pptx
"""
import argparse
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# --------------------------------------------------------------------------
# Paleta y constantes
# --------------------------------------------------------------------------
NAVY = RGBColor(0x0F, 0x1B, 0x33)
NAVY2 = RGBColor(0x16, 0x2B, 0x4C)
BLUE = RGBColor(0x1E, 0x5A, 0xA8)
BLUE2 = RGBColor(0x2D, 0x6F, 0xC0)
CYAN = RGBColor(0x0E, 0x74, 0x90)
GREEN = RGBColor(0x15, 0x80, 0x3D)
AMBER = RGBColor(0xB4, 0x53, 0x09)
RED = RGBColor(0xB9, 0x1C, 0x1C)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xD7, 0xDE, 0xE8)
CODE_BG = RGBColor(0x11, 0x18, 0x27)
CODE_FG = RGBColor(0xE5, 0xE7, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xC7, 0xD3, 0xE6)
PURPLE = RGBColor(0x6D, 0x28, 0xD9)

SW, SH = 13.333, 7.5
prs = None


def I(v):
    return Inches(v)


# --------------------------------------------------------------------------
# Primitivas
# --------------------------------------------------------------------------
def new_slide():
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE,
         line_w=1.0, radius=None):
    sh = s.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    return sh


def textbox(s, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = I(0.02)
    tf.margin_right = I(0.02)
    tf.margin_top = I(0.01)
    tf.margin_bottom = I(0.01)
    return tf


def para(tf, txt, size=14, bold=False, color=INK, font="Calibri",
         align=None, space_before=0, space_after=2, level=0, first=False,
         line_spacing=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.level = level
    if align is not None:
        p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if line_spacing is not None:
        p.line_spacing = line_spacing
    r = p.add_run()
    r.text = txt
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    return p


def lines(s, x, y, w, h, items, size=14, color=INK, gap=3, font="Calibri",
          align=None, anchor=MSO_ANCHOR.TOP):
    """items: lista de str o (str, size|None, bold|None, color|None)."""
    tf = textbox(s, x, y, w, h, anchor=anchor)
    for i, it in enumerate(items):
        if isinstance(it, str):
            t, sz, b, c = it, size, False, color
        else:
            t = it[0]
            sz = it[1] if len(it) > 1 and it[1] else size
            b = it[2] if len(it) > 2 and it[2] is not None else False
            c = it[3] if len(it) > 3 and it[3] is not None else color
        para(tf, t, size=sz, bold=b, color=c, font=font, align=align,
             space_after=gap, first=(i == 0))
    return tf


def bullets(s, x, y, w, h, items, size=14, gap=5, color=INK, bullet_color=CYAN,
            font="Calibri"):
    """items: (texto, nivel[, color[, bold]])."""
    tf = textbox(s, x, y, w, h)
    glyphs = {0: "\u2022  ", 1: "\u2013  ", 2: "\u00b7  "}
    for i, it in enumerate(items):
        t = it[0]
        lvl = it[1] if len(it) > 1 else 0
        c = it[2] if len(it) > 2 and it[2] is not None else color
        b = it[3] if len(it) > 3 and it[3] is not None else False
        g = glyphs.get(lvl, "\u00b7  ")
        sz = size - (1 if lvl else 0)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = lvl
        p.space_after = Pt(gap)
        r1 = p.add_run()
        r1.text = g
        r1.font.size = Pt(sz)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        r1.font.name = font
        r2 = p.add_run()
        r2.text = t
        r2.font.size = Pt(sz)
        r2.font.bold = b
        r2.font.color.rgb = c
        r2.font.name = font
    return tf


def header(s, title, sub=None, chip=None, chip_color=GREEN, chip_w=2.5):
    rect(s, 0, 0, SW, 0.98, fill=NAVY)
    rect(s, 0, 0.98, SW, 0.05, fill=CYAN)
    lines(s, 0.5, 0.10, 10.0 if chip else 12.2, 0.55,
          [(title, 22, True, WHITE)], gap=0)
    if sub:
        lines(s, 0.5, 0.60, 10.0 if chip else 12.2, 0.30,
              [(sub, 11.5, False, PALE)], gap=0)
    if chip:
        x = SW - 0.45 - chip_w
        rect(s, x, 0.26, chip_w, 0.46, fill=chip_color,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        lines(s, x, 0.29, chip_w, 0.40, [(chip, 11.5, True, WHITE)],
              align=PP_ALIGN.CENTER, gap=0, anchor=MSO_ANCHOR.MIDDLE)
    footer(s)


def footer(s):
    idx = len(prs.slides)
    rect(s, 0.5, 7.12, SW - 1.0, 0.012, fill=BORDER)
    lines(s, 0.5, 7.16, 8.0, 0.26,
          [("Pedidos360  \u00b7  DSY1107  \u00b7  EP3 + EP4", 9, False, MUTED)],
          gap=0)
    lines(s, 11.8, 7.16, 1.03, 0.26, [(f"{idx:02d}", 9, True, MUTED)],
          align=PP_ALIGN.RIGHT, gap=0)


def section(kicker, title, subtitle, accent=CYAN):
    s = new_slide()
    rect(s, 0, 0, SW, SH, fill=NAVY)
    rect(s, 0, 0, 0.32, SH, fill=accent)
    rect(s, 1.0, 1.72, 2.4, 0.05, fill=accent)
    lines(s, 1.0, 1.35, 10.5, 0.4, [(kicker, 14, True, accent)], gap=0)
    lines(s, 0.96, 1.95, 11.4, 1.6, [(title, 40, True, WHITE)], gap=0)
    lines(s, 1.0, 3.75, 10.8, 1.4, [(subtitle, 15, False, PALE)], gap=4)
    idx = len(prs.slides)
    lines(s, 1.0, 6.9, 10.5, 0.3,
          [("Pedidos360  \u00b7  DSY1107  \u00b7  EP3 + EP4", 9, False,
            RGBColor(0x6B, 0x7C, 0x99))], gap=0)
    lines(s, 11.8, 6.9, 1.0, 0.3, [(f"{idx:02d}", 9, True, PALE)],
          align=PP_ALIGN.RIGHT, gap=0)
    return s


def card(s, x, y, w, h, title, body, accent=BLUE, title_size=14,
         body_size=11.5, fill=LIGHT):
    rect(s, x, y, w, h, fill=fill, line=BORDER, line_w=0.75,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(s, x, y, 0.09, h, fill=accent,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.35)
    lines(s, x + 0.22, y + 0.10, w - 0.34, 0.32,
          [(title, title_size, True, accent)], gap=0)
    if body:
        items = body if isinstance(body, list) else [body]
        lines(s, x + 0.22, y + 0.44, w - 0.34, h - 0.52, items,
              size=body_size, gap=3)


def code(s, x, y, w, h, snippet, size=9.0, title=None):
    rect(s, x, y, w, h, fill=CODE_BG, line=RGBColor(0x2A, 0x35, 0x49),
         line_w=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.03)
    top = y
    if title:
        rect(s, x, y, w, 0.28, fill=RGBColor(0x1B, 0x24, 0x38),
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.20)
        lines(s, x + 0.14, y + 0.03, w - 0.25, 0.24,
              [(title, 8.5, True, RGBColor(0x7D, 0xD3, 0xFC))], gap=0)
        top = y + 0.30
    tf = textbox(s, x + 0.14, top + 0.05, w - 0.26, h - (top - y) - 0.08)
    for i, ln in enumerate(snippet.split("\n")):
        para(tf, ln, size=size, color=CODE_FG, font="Consolas",
             space_after=0, line_spacing=0.98, first=(i == 0))


def kpi(s, x, y, w, h, value, label, color=BLUE):
    rect(s, x, y, w, h, fill=CARD, line=BORDER, line_w=0.75,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    rect(s, x, y, w, 0.07, fill=color,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
    lines(s, x, y + 0.16, w, 0.5, [(value, 25, True, color)],
          align=PP_ALIGN.CENTER, gap=0)
    lines(s, x, y + 0.66, w, 0.4, [(label, 9.5, False, MUTED)],
          align=PP_ALIGN.CENTER, gap=0)


def table(s, x, y, w, h, data, col_w=None, header_fill=NAVY, size=10,
          header_size=9.5, zebra=True, row_h=None):
    rows, cols = len(data), len(data[0])
    shp = s.shapes.add_table(rows, cols, I(x), I(y), I(w), I(h))
    tbl = shp.table
    if col_w:
        total = sum(col_w)
        for c, cw in enumerate(col_w):
            tbl.columns[c].width = I(w * cw / total)
    if row_h:
        for r in range(rows):
            tbl.rows[r].height = I(row_h if r else row_h * 0.95)
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = ""
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = str(val)
            run.font.size = Pt(header_size if r == 0 else size)
            run.font.bold = (r == 0)
            run.font.color.rgb = WHITE if r == 0 else INK
            run.font.name = "Calibri"
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = (
                    LIGHT if (zebra and r % 2 == 0) else CARD)
            cell.margin_left = I(0.06)
            cell.margin_right = I(0.06)
            cell.margin_top = I(0.015)
            cell.margin_bottom = I(0.015)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return tbl


def chip(s, x, y, w, h, txt, fill, size=9.5, color=WHITE):
    rect(s, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.30)
    lines(s, x, y + 0.01, w, h - 0.02, [(txt, size, True, color)],
          align=PP_ALIGN.CENTER, gap=0, anchor=MSO_ANCHOR.MIDDLE)


def arrow(s, x, y, w, h, color=CYAN, down=False):
    shape = MSO_SHAPE.DOWN_ARROW if down else MSO_SHAPE.RIGHT_ARROW
    rect(s, x, y, w, h, fill=color, shape=shape)


def node(s, x, y, w, h, title, sub=None, fill=BLUE, tsize=11, ssize=8.5):
    rect(s, x, y, w, h, fill=fill, line=None,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
    if sub:
        lines(s, x + 0.05, y + 0.10, w - 0.10, h * 0.5,
              [(title, tsize, True, WHITE)], align=PP_ALIGN.CENTER, gap=0,
              anchor=MSO_ANCHOR.MIDDLE)
        lines(s, x + 0.05, y + h * 0.52, w - 0.10, h * 0.40,
              [(sub, ssize, False, RGBColor(0xDD, 0xE6, 0xF5))],
              align=PP_ALIGN.CENTER, gap=0)
    else:
        lines(s, x + 0.05, y, w - 0.10, h,
              [(title, tsize, True, WHITE)], align=PP_ALIGN.CENTER, gap=0,
              anchor=MSO_ANCHOR.MIDDLE)


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# --------------------------------------------------------------------------
# Slides
# --------------------------------------------------------------------------
def s01_portada():
    s = new_slide()
    rect(s, 0, 0, SW, SH, fill=NAVY)
    rect(s, 0, 0, 0.34, SH, fill=CYAN)
    rect(s, 9.4, 0, 3.93, SH, fill=NAVY2)
    rect(s, 9.4, 0, 0.06, SH, fill=BLUE2)

    chip(s, 1.0, 1.05, 2.9, 0.44, "DSY1107  \u00b7  DUOC UC", BLUE)
    lines(s, 0.96, 1.75, 8.4, 1.3, [("Pedidos360", 54, True, WHITE)], gap=0)
    lines(s, 1.0, 2.95, 8.2, 0.9,
          [("Plataforma Cloud Native de Pedidos", 22, True, PALE)], gap=0)
    lines(s, 1.0, 3.55, 8.2, 0.5,
          [("Evaluaci\u00f3n Parcial 3 + Evaluaci\u00f3n Parcial 4",
            15, False, RGBColor(0x9F, 0xB3, 0xD1))], gap=0)
    rect(s, 1.0, 4.35, 2.2, 0.04, fill=CYAN)
    lines(s, 1.0, 4.55, 8.0, 1.1,
          [("Integrante: Mat\u00edas Pulgar", 13, True, WHITE),
           ("Backend Spring Boot  \u00b7  RabbitMQ  \u00b7  Angular + OIDC  \u00b7  Docker",
            11, False, RGBColor(0x9F, 0xB3, 0xD1)),
           ("2026", 11, False, RGBColor(0x9F, 0xB3, 0xD1))],
          gap=3)

    rx = 9.85
    lines(s, rx, 1.35, 3.0, 0.35, [("STACK EN VIVO", 10, True, CYAN)], gap=0)
    stack = [
        ("Spring Boot 3.5", "Java 21 \u00b7 2 servicios"),
        ("RabbitMQ 3.13", "Cl\u00faster 2 nodos"),
        ("Angular + MSAL", "OAuth 2.0 / OIDC"),
        ("Docker Compose", "6 contenedores"),
        ("Azure AD (Entra)", "JWT + roles"),
    ]
    y = 1.80
    for t, d in stack:
        rect(s, rx, y, 3.0, 0.72, fill=NAVY, line=RGBColor(0x2A, 0x3C, 0x5C),
             line_w=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
        lines(s, rx + 0.15, y + 0.08, 2.75, 0.3, [(t, 11, True, WHITE)], gap=0)
        lines(s, rx + 0.15, y + 0.36, 2.75, 0.3, [(d, 9, False, PALE)], gap=0)
        y += 0.82

    lines(s, 9.85, 6.55, 3.0, 0.4,
          [("R\u00fabrica: 100% EP3 + EP4", 10, True, GREEN)], gap=0)
    notes(s, "Min 0:00-0:40. Saludo y contexto: 'Buenas tardes. Presento "
             "Pedidos360, una plataforma cloud native de pedidos que cubre el "
             "100% de la rubrica de EP3 y EP4. El sistema esta desplegado y "
             "corriendo en Docker: SPA, BFF, backend, admin y un cluster de "
             "RabbitMQ de dos nodos.' Editar el nombre del integrante si "
             "corresponde.")


def s02_agenda():
    s = new_slide()
    header(s, "C\u00f3mo cubrimos la pauta", "Agenda t\u00e9cnica alineada a la r\u00fabrica",
           chip="8 a 10 min", chip_color=BLUE, chip_w=1.8)
    card(s, 0.5, 1.35, 6.0, 5.4, "EP3 \u00b7 Backend & mensajer\u00eda (8 indicadores)",
         ["1. Configuraci\u00f3n centralizada \u2014 12%",
          "2. Beans Queue / Exchange / Binding / DLQ \u2014 13%",
          "3. Aislamiento de capas \u2014 10%",
          "4. Consumidores @RabbitListener por dominio \u2014 15%",
          "5. ACK manual + reintentos + DLQ \u2014 20%",
          "6. API REST administradora \u2014 13%",
          "7. Encapsulaci\u00f3n en RabbitAdminService \u2014 10%",
          "8. Validaci\u00f3n de DTOs \u2014 7%"],
         accent=BLUE, body_size=12.5)
    card(s, 6.8, 1.35, 6.0, 5.4, "EP4 \u00b7 Infraestructura y demo en vivo",
         ["\u2022 API Manager + validaci\u00f3n JWT (evidencia EP2)",
          "\u2022 Tenant IDaaS, usuarios y roles",
          "\u2022 Login OIDC y JWT en el frontend",
          "\u2022 Cl\u00faster RabbitMQ de 2 nodos (Docker)",
          "\u2022 3 colas + 3 DLQ y exchanges Direct/Topic",
          "\u2022 Despliegue Docker en vivo (6 servicios)",
          "\u2022 Demo: pedido \u2192 cadena de eventos \u2192 DLQ",
          "\u2022 Checklist final 100%"],
         accent=GREEN, body_size=12.5)
    notes(s, "Min 0:40-1:10. Mostrar el mapa: 'La presentacion sigue el orden "
             "de la rubrica. Primero los 8 indicadores de EP3, con su peso "
             "exacto; luego la infraestructura y la demo de EP4.' No leer "
             "todas las lineas: senalar los pesos y avanzar.")


def s03_resumen():
    s = new_slide()
    header(s, "Pedidos360 en una mirada", "Problema, soluci\u00f3n y stack",
           chip="Resumen", chip_color=BLUE, chip_w=1.6)
    lines(s, 0.55, 1.30, 6.4, 2.9,
          [("El problema", 15, True, BLUE),
           ("Una tienda necesita registrar pedidos, notificar al cliente, "
            "generar comprobantes y abrir tickets de revisi\u00f3n sin acoplar "
            "todos esos procesos en una sola llamada HTTP.", 11.5, False, INK),
           ("La soluci\u00f3n", 15, True, BLUE),
           ("Arquitectura por eventos: el backend publica eventos de dominio "
            "en RabbitMQ y consumidores independientes los procesan en cadena. "
            "La SPA se autentica con Azure AD y consume el BFF con JWT.", 11.5,
            False, INK)],
          gap=4)
    kpis = [
        ("3 + 3", "colas principales + DLQ", BLUE),
        ("2 + 3", "exchanges main + DLX", CYAN),
        ("2", "nodos RabbitMQ en cl\u00faster", AMBER),
        ("6", "servicios en Docker Compose", GREEN),
    ]
    x = 0.55
    for v, l, c in kpis:
        kpi(s, x, 4.30, 3.0, 1.15, v, l, c)
        x += 3.1
    rect(s, 0.55, 5.75, 12.25, 1.05, fill=LIGHT, line=BORDER, line_w=0.75,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    lines(s, 0.75, 5.85, 11.9, 0.85,
          [("Flujo s\u00edncrono:  SPA (MSAL) \u2192 BFF (:8085) \u2192 Backend (:8090) \u2192 H2",
            11.5, True, INK),
           ("Flujo as\u00edncrono:  Backend \u2192 RabbitMQ \u2192 Notificaci\u00f3n \u2192 Documento \u2192 Ticket",
            11.5, True, INK)], gap=3)
    notes(s, "Min 1:10-1:50. Explicar el valor: 'Separamos el camino HTTP del "
             "camino asincrono. El HTTP responde rapido; la mensajeria procesa "
             "notificacion, documento y ticket de forma desacoplada y "
             "tolerante a fallos.' Los KPI resumen la topologia de un vistazo.")


def s04_arquitectura():
    s = new_slide()
    header(s, "Arquitectura general", "Servicios, identidad y mensajer\u00eda",
           chip="Vista 360", chip_color=CYAN, chip_w=1.7)
    # IDaaS
    rect(s, 4.55, 1.28, 4.25, 0.62, fill=PURPLE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
    lines(s, 4.55, 1.30, 4.25, 0.58,
          [("Azure AD / Entra ID  \u00b7  OIDC + JWT", 11.5, True, WHITE)],
          align=PP_ALIGN.CENTER, gap=0, anchor=MSO_ANCHOR.MIDDLE)
    # Compose boundary
    rect(s, 0.5, 2.12, 12.33, 4.55, fill=None, line=RGBColor(0x94, 0xA3, 0xB8),
         line_w=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.02)
    lines(s, 0.68, 2.18, 6.0, 0.28,
          [("Docker Compose  \u00b7  red pedidos360-net", 9, True, MUTED)], gap=0)

    node(s, 0.80, 2.62, 2.15, 1.02, "Angular SPA", ":4200 \u00b7 nginx", BLUE)
    arrow(s, 3.02, 2.99, 0.34, 0.28)
    node(s, 3.43, 2.62, 2.15, 1.02, "BFF", ":8085 \u00b7 JWT", BLUE)
    arrow(s, 5.65, 2.99, 0.34, 0.28)
    node(s, 6.06, 2.62, 2.15, 1.02, "Backend", ":8090 \u00b7 API + listeners", BLUE)
    arrow(s, 8.28, 2.99, 0.34, 0.28)

    # Cluster RabbitMQ
    rect(s, 8.68, 2.45, 3.95, 1.40, fill=RGBColor(0xEC, 0xF6, 0xF1),
         line=GREEN, line_w=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    lines(s, 8.72, 2.49, 3.86, 0.28,
          [("RabbitMQ  \u00b7  cl\u00faster 2 nodos", 9.5, True, GREEN)],
          align=PP_ALIGN.CENTER, gap=0)
    node(s, 8.84, 2.82, 1.78, 0.86, "node1", ":5672 / :15672", GREEN, 10, 8)
    node(s, 10.70, 2.82, 1.78, 0.86, "node2", ":5673 / :15673", GREEN, 10, 8)

    node(s, 8.84, 4.12, 1.78, 0.86, "Admin", ":8091", CYAN)
    rect(s, 9.60, 3.86, 0.26, 0.24, fill=PURPLE, shape=MSO_SHAPE.UP_ARROW)
    lines(s, 10.72, 4.16, 2.0, 0.75,
          [("Management API", 8, True, PURPLE), (":15672", 8, False, MUTED)],
          gap=0)
    lines(s, 6.06, 4.20, 2.55, 0.8,
          [("Admin usa AMQP para la topolog\u00eda y la Management API para "
            "consultar.", 9, False, MUTED)], gap=0)

    # identidad
    arrow(s, 2.55, 1.92, 0.24, 0.62, color=PURPLE, down=True)
    lines(s, 2.05, 1.92, 1.55, 0.3, [("login", 7.5, False, PURPLE)], gap=0)
    arrow(s, 7.10, 1.92, 0.24, 0.62, color=PURPLE, down=True)
    lines(s, 6.55, 1.92, 1.75, 0.3, [("valida JWT", 7.5, False, PURPLE)], gap=0)

    # leyenda
    y = 5.55
    chip(s, 0.80, y, 2.5, 0.36, "HTTP / JSON", BLUE, 9)
    chip(s, 3.45, y, 2.5, 0.36, "AMQP / eventos", GREEN, 9)
    chip(s, 6.10, y, 2.5, 0.36, "JWT / OIDC", PURPLE, 9)
    chip(s, 8.75, y, 3.6, 0.36, "DLQ por cada cola", AMBER, 9)
    lines(s, 0.80, 6.02, 11.7, 0.6,
          [("Cada servicio corre en su contenedor; el navegador solo habla con "
            "la SPA (:4200) y \u00e9sta con el BFF (:8085). El backend y el "
            "admin validan el mismo JWT de Azure AD.", 10, False, MUTED)],
          gap=0)
    notes(s, "Min 1:50-2:30. Recorrer el diagrama de izquierda a derecha: "
             "SPA, BFF, backend, cluster. Aclarar que la SPA nunca habla "
             "directo con el broker: el backend es el productor/consumidor. El "
             "admin usa AMQP para la topologia y la Management API para "
             "consultar. Azure AD emite el JWT que validan BFF, backend y admin.")


def s05_div_ep3():
    section("PARTE 1  \u00b7  EP3", "Backend y mensajer\u00eda",
            "Ocho indicadores de la r\u00fabrica, del 12% al 7%: configuraci\u00f3n, "
            "beans, capas, listeners, ACK/DLQ, API REST, encapsulaci\u00f3n y "
            "validaci\u00f3n.", accent=CYAN)
    notes(prs.slides[-1], "Min 2:30. Transicion: 'Pasamos a EP3. Voy a "
          "mostrar cada indicador con su peso y el archivo exacto donde vive.'")


def s06_ind1():
    s = new_slide()
    header(s, "1 \u00b7 Configuraci\u00f3n centralizada",
           "Cero strings de mensajer\u00eda en servicios y controladores",
           chip="R\u00fabrica 12%", chip_color=BLUE, chip_w=2.0)
    bullets(s, 0.55, 1.30, 6.1, 2.6, [
        ("Conexi\u00f3n, ACK manual y reintentos viven en application.properties.",
         0, INK),
        ("Nombres de exchanges, colas, DLQ y routing keys viven como "
         "constantes en RabbitConfig (clase de constantes).", 0, INK),
        ("Los servicios y listeners referencian constantes; no hay nombres "
         "duplicados ni hardcodeados.", 0, INK),
        ("Regla de la r\u00fabrica: application.yml o clase de constantes. "
         "Aqu\u00ed usamos ambas.", 0, GREEN, True),
    ], size=12.5, gap=5)
    code(s, 0.55, 4.10, 6.1, 2.55,
         "// RabbitConfig.java (constantes de topologia)\n"
         "public static final String EX_NOTIFICACION = \"pedido.notificacion\";\n"
         "public static final String Q_NOTIFICACION  = \"notificaciones.pedidos\";\n"
         "public static final String Q_NOTIFICACION_DLQ =\n"
         "        Q_NOTIFICACION + \".dlq\";\n\n"
         "// application.properties (comportamiento)\n"
         "spring.rabbitmq.listener.simple.acknowledge-mode=manual\n"
         "spring.rabbitmq.listener.simple.prefetch=1\n"
         "spring.rabbitmq.listener.simple.default-requeue-rejected=false",
         size=8.5, title="pedidos360-backend  \u00b7  config/RabbitConfig.java + application.properties")
    card(s, 6.95, 1.30, 5.85, 2.6, "\u00bfD\u00f3nde vive cada cosa?",
         ["\u2022 Conexi\u00f3n y credenciales: spring.rabbitmq.* (env vars)",
          "\u2022 ACK manual, prefetch y requeue: listener.simple.*",
          "\u2022 Topolog\u00eda: constantes EX_*, Q_*, RK_* de RabbitConfig",
          "\u2022 Los @RabbitListener usan RabbitConfig.Q_* (no literales)"],
         accent=CYAN, body_size=11.5)
    card(s, 6.95, 4.10, 5.85, 2.55, "Por qu\u00e9 importa",
         ["Un solo punto de cambio: si renombramos una cola, se actualiza en "
          "un lugar y compila en todos lados.",
          "Elimina el riesgo de typos entre productor y consumidor.",
          "Facilita ambientes: mismas claves, distintos valores por env var."],
         accent=GREEN, body_size=11.5)
    notes(s, "Min 2:40-3:10. Indicador 1 (12%). Decir: 'No hay nombres de "
             "colas hardcodeados en servicios ni controladores. La conexion y "
             "el ACK estan en application.properties; la topologia, en "
             "constantes de RabbitConfig. Cambiar un nombre es un solo cambio.' "
             "Mostrar el archivo si el profesor lo pide.")


def s07_ind2():
    s = new_slide()
    header(s, "2 \u00b7 Beans de Queue, Exchange, Binding y DLQ",
           "3 colas + 3 DLQ + 3 exchanges main + 3 DLX + 6 bindings",
           chip="R\u00fabrica 13%", chip_color=BLUE, chip_w=2.0)
    data = [
        ["Dominio", "Exchange (tipo)", "Cola", "Routing key", "DLX \u2192 DLQ"],
        ["Notificaciones", "pedido.notificacion (Direct)",
         "notificaciones.pedidos", "pedido.notificacion",
         "pedido.notificacion.dlx \u2192 notificaciones.pedidos.dlq"],
        ["Documentos", "pedido.documento (Topic)",
         "documentos.pedidos", "pedido.documento.*",
         "pedido.documento.dlx \u2192 documentos.pedidos.dlq"],
        ["Tickets", "ticket (Topic)", "tickets.pedidos", "ticket.*",
         "ticket.dlx \u2192 tickets.pedidos.dlq"],
    ]
    table(s, 0.5, 1.28, 12.35, 2.05, data, col_w=[1.5, 2.6, 2.1, 1.7, 4.2],
          size=9.5, header_size=9.5, row_h=0.5)
    code(s, 0.5, 3.60, 6.15, 2.95,
         "// Cola principal con dead-letter hacia su DLX\n"
         "@Bean\n"
         "Queue colaNotificaciones() {\n"
         "    return QueueBuilder.durable(Q_NOTIFICACION)\n"
         "        .deadLetterExchange(EX_NOTIFICACION_DLX)\n"
         "        .deadLetterRoutingKey(Q_NOTIFICACION_DLQ)\n"
         "        .build();\n"
         "}\n\n"
         "// Exchange principal (Direct) y DLX\n"
         "@Bean DirectExchange exchangeNotificacion() {\n"
         "    return new DirectExchange(EX_NOTIFICACION, true, false);\n"
         "}\n"
         "@Bean DirectExchange dlxNotificacion() {\n"
         "    return new DirectExchange(EX_NOTIFICACION_DLX, true, false);\n"
         "}",
         size=8.2, title="config/RabbitConfig.java \u2014 declaraci\u00f3n declarativa")
    card(s, 6.95, 3.60, 5.9, 1.38, "Bindings (6 en total)",
         ["\u2022 Cola principal \u2192 exchange main con su routing key.",
          "\u2022 DLQ \u2192 DLX con el nombre de la DLQ como routing key."],
         accent=BLUE, body_size=10.5)
    card(s, 6.95, 5.15, 5.9, 1.40, "Por qu\u00e9 cumple la r\u00fabrica",
         ["Beans expl\u00edcitos de Queue, DirectExchange, TopicExchange, "
          "Binding y DLQ, uno por caso de uso.",
          "El broker queda declarado por c\u00f3digo, no a mano en la UI."],
         accent=GREEN, body_size=10.5)
    notes(s, "Min 3:10-3:45. Indicador 2 (13%). Recorrer la tabla: tres "
             "dominios, cada uno con exchange, cola, routing key y su DLQ. "
             "Destacar Direct para notificaciones y Topic para documentos y "
             "tickets. Mostrar el bean con deadLetterExchange y los bindings.")


def s08_ind3():
    s = new_slide()
    header(s, "3 \u00b7 Aislamiento de capas",
           "La mensajer\u00eda vive en config; el negocio solo publica eventos",
           chip="R\u00fabrica 10%", chip_color=BLUE, chip_w=2.0)
    rect(s, 0.55, 1.30, 5.6, 5.3, fill=LIGHT, line=BORDER, line_w=0.75,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.03)
    lines(s, 0.75, 1.42, 5.2, 0.3,
          [("com.pedidos360.backend", 11, True, BLUE)], gap=0)
    tree = [
        "config/",
        "  RabbitConfig.java        \u2190 topolog\u00eda (Beans)",
        "  SecurityConfig.java",
        "  JwtDecoderConfig.java",
        "messaging/",
        "  EventoPublisher.java     \u2190 \u00fanica puerta de salida",
        "  AbstractEventoListener.java",
        "  notificacion/  documento/  ticket/",
        "service/",
        "  PedidoService.java       \u2190 negocio, sin AmqpAdmin",
        "web/",
        "  PedidoController.java",
    ]
    lines(s, 0.78, 1.78, 5.2, 4.6, tree, size=10.5, color=INK, gap=1.5,
          font="Consolas")
    card(s, 6.45, 1.30, 6.4, 1.75, "Qu\u00e9 NO hace el negocio",
         ["\u2022 No declara colas ni exchanges.",
          "\u2022 No inyecta AmqpAdmin ni conoce DLX/DLQ.",
          "\u2022 No arma routing keys: pide notificar()/documento()/ticket()."],
         accent=RED, body_size=11)
    code(s, 6.45, 3.20, 6.4, 1.75,
         "@Component\n"
         "public class EventoPublisher {\n"
         "    private final RabbitTemplate rabbitTemplate;\n"
         "    public void notificar(PedidoEvento e) {\n"
         "        publicar(RabbitConfig.EX_NOTIFICACION,\n"
         "                 RabbitConfig.RK_NOTIFICACION, e);\n"
         "    }\n"
         "}",
         size=8.6, title="messaging/EventoPublisher.java \u2014 abstracci\u00f3n de salida")
    card(s, 6.45, 5.10, 6.4, 1.5, "Beneficio",
         ["El servicio de pedidos solo llama publisher.notificar(...). "
          "Si ma\u00f1ana cambia el broker, se cambia el publisher, no el negocio.",
          "El publisher es fail-safe: si el broker cae, registra un warning y "
          "la API HTTP sigue respondiendo."],
         accent=GREEN, body_size=10.5)
    notes(s, "Min 3:45-4:10. Indicador 3 (10%). Mostrar el arbol de paquetes: "
             "config solo configuracion, messaging solo eventos, service solo "
             "negocio. Enfatizar que PedidoService nunca toca AmqpAdmin.")


def s09_ind4():
    s = new_slide()
    header(s, "4 \u00b7 Consumidores @RabbitListener por dominio",
           "Un paquete y un listener por contexto delimitado",
           chip="R\u00fabrica 15%", chip_color=BLUE, chip_w=2.0)
    cards = [
        ("Notificaciones", "messaging/notificacion/\nNotificacionListener\n"
         "cola: notificaciones.pedidos\nexchange: Direct", BLUE),
        ("Documentos", "messaging/documento/\nDocumentoListener\n"
         "cola: documentos.pedidos\nexchange: Topic", CYAN),
        ("Tickets", "messaging/ticket/\nTicketListener\n"
         "cola: tickets.pedidos\nexchange: Topic", GREEN),
    ]
    x = 0.5
    for t, b, c in cards:
        card(s, x, 1.28, 3.95, 1.55, t, b.split("\n"), accent=c,
             title_size=13, body_size=10)
        x += 4.15
    # cadena
    lines(s, 0.55, 3.02, 6.0, 0.3, [("Cadena de eventos end-to-end", 12, True, INK)],
          gap=0)
    chain = [
        ("1. POST /api/pedidos", "publica pedido.creado\n(Direct)", BLUE),
        ("2. Notificaci\u00f3n", "email + publica\ndocumento.generado", BLUE2),
        ("3. Documento", "PDF; si total \u2265 1000\npublica ticket.abierto", CYAN),
        ("4. Ticket", "registra el ticket\nde soporte", GREEN),
    ]
    x = 0.5
    for i, (t, b, c) in enumerate(chain):
        node(s, x, 3.40, 2.78, 1.05, t, b, c, 10.5, 8)
        if i < 3:
            arrow(s, x + 2.83, 3.78, 0.28, 0.26)
        x += 3.12
    code(s, 0.5, 4.70, 6.3, 1.95,
         "@Component\n"
         "public class NotificacionListener\n"
         "        extends AbstractEventoListener {\n"
         "  @RabbitListener(queues = RabbitConfig.Q_NOTIFICACION,\n"
         "      containerFactory = \"manualAckFactory\")\n"
         "  public void onMessage(PedidoEvento e, Channel ch,\n"
         "      @Header(AmqpHeaders.DELIVERY_TAG) long tag)\n"
         "      throws IOException { recibir(e, ch, tag); }\n"
         "}",
         size=8.4, title="messaging/notificacion/NotificacionListener.java")
    card(s, 7.05, 4.70, 5.8, 1.95, "Dise\u00f1o por dominio",
         ["Cada listener conoce solo su cola y su l\u00f3gica de negocio.",
          "La cadena se arma publicando el siguiente evento; no hay llamadas "
          "directas entre dominios.",
          "El listener de tickets es el \u00faltimo eslab\u00f3n."],
         accent=GREEN, body_size=10.5)
    notes(s, "Min 4:10-4:40. Indicador 4 (15%). Explicar los tres paquetes y "
             "la cadena: al crear un pedido se publica pedido.creado; "
             "notificacion manda el email y publica documento.generado; "
             "documentos genera el PDF y, si el total es 1000 o mas, publica "
             "ticket.abierto; tickets registra el ticket.")


def s10_ind5():
    s = new_slide()
    header(s, "5 \u00b7 ACK manual, reintentos y DLQ",
           "El indicador de mayor peso: control expl\u00edcito de errores",
           chip="R\u00fabrica 20%", chip_color=AMBER, chip_w=2.0)
    steps = [
        ("1", "Entrega", "prefetch=1: el broker entrega un mensaje por vez.", BLUE),
        ("2", "\u00c9xito", "procesar(evento) \u2192 basicAck(tag, false).", GREEN),
        ("3", "Fallo", "Reintenta 3 veces con backoff 400/800/1200 ms.", AMBER),
        ("4", "DLQ", "3er fallo \u2192 basicNack(tag, false, false) \u2192 DLX \u2192 DLQ.", RED),
    ]
    y = 1.30
    for n, t, d, c in steps:
        rect(s, 0.55, y, 5.9, 0.82, fill=LIGHT, line=BORDER, line_w=0.75,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, 0.55, y, 0.08, 0.82, fill=c,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        lines(s, 0.72, y + 0.06, 0.4, 0.6, [(n, 20, True, c)], gap=0,
              anchor=MSO_ANCHOR.MIDDLE)
        lines(s, 1.20, y + 0.07, 5.1, 0.3, [(t, 12, True, c)], gap=0)
        lines(s, 1.20, y + 0.36, 5.1, 0.4, [(d, 9.5, False, INK)], gap=0)
        y += 0.92
    code(s, 6.85, 1.28, 6.0, 3.55,
         "// AbstractEventoListener.java\n"
         "protected void recibir(PedidoEvento e, Channel ch, long tag)\n"
         "        throws IOException {\n"
         "  for (int i = 1; i <= 3; i++) {\n"
         "    try {\n"
         "      procesar(e);\n"
         "      ch.basicAck(tag, false);   // \u00e9xito\n"
         "      return;\n"
         "    } catch (Exception ex) {\n"
         "      log.warn(\"intento {}/3 fallo: {}\", i, ex.getMessage());\n"
         "      if (i == 3) {\n"
         "        ch.basicNack(tag, false, false); // -> DLQ\n"
         "        return;\n"
         "      }\n"
         "      dormir(400L * i);          // backoff\n"
         "    }\n"
         "  }\n"
         "}",
         size=8.0, title="messaging/AbstractEventoListener.java")
    chips = [
        ("acknowledge-mode=manual", BLUE),
        ("default-requeue-rejected=false", CYAN),
        ("FORZAR_DLQ \u2192 3 WARN + 1 ERROR", RED),
    ]
    x = 0.55
    for t, c in chips:
        chip(s, x, 5.02, 3.95, 0.38, t, c, 9)
        x += 4.15
    card(s, 0.55, 5.55, 12.3, 1.35, "Demostraci\u00f3n reproducible",
         ["Publicamos un evento cuyo detalle contiene la marca FORZAR_DLQ. "
          "El listener lanza excepci\u00f3n, se ve el reintento en los logs y, "
          "tras el tercer fallo, el mensaje aparece en la DLQ correspondiente "
          "sin perderse. Luego se purga desde el admin."],
         accent=GREEN, body_size=11)
    notes(s, "Min 4:40-5:20. Indicador 5 (20%, el mas importante). Recorrer "
             "los cuatro pasos: entrega con prefetch 1, ACK explicito en exito, "
             "tres reintentos con backoff y, al tercer fallo, NACK sin requeue "
             "que enruta a la DLQ. Mostrar el codigo y luego la demo real.")


def s11_ind6():
    s = new_slide()
    header(s, "6 \u00b7 API REST administradora",
           "Microservicio dedicado con verbos REST claros",
           chip="R\u00fabrica 13%", chip_color=BLUE, chip_w=2.0)
    left = [
        ["M\u00e9todo", "Ruta", "Prop\u00f3sito"],
        ["GET", "/admin/queues", "listar colas"],
        ["GET", "/admin/dlq", "listar DLQ"],
        ["GET", "/admin/queues/{n}", "detalle de cola"],
        ["GET", "/admin/queues/{n}/messages", "ver mensajes"],
        ["DELETE", "/admin/queues/{n}/messages", "purgar cola"],
        ["POST", "/admin/eventos", "publicar evento"],
    ]
    table(s, 0.5, 1.30, 6.0, 2.65, left, col_w=[1.0, 3.0, 2.0],
          size=9.5, header_size=9.5)
    right = [
        ["M\u00e9todo", "Ruta", "Prop\u00f3sito"],
        ["POST", "/admin/queues", "crear cola"],
        ["DELETE", "/admin/queues/{n}", "eliminar cola"],
        ["POST", "/admin/exchanges", "crear exchange"],
        ["DELETE", "/admin/exchanges/{n}", "eliminar exchange"],
        ["POST", "/admin/bindings", "crear binding"],
        ["DELETE", "/admin/bindings", "eliminar binding"],
    ]
    table(s, 6.85, 1.30, 6.0, 2.65, right, col_w=[1.0, 3.0, 2.0],
          size=9.5, header_size=9.5, header_fill=CYAN)
    card(s, 0.5, 4.15, 6.0, 1.35, "Seguridad",
         ["@PreAuthorize(\"hasRole('PEDIDOS_ADMIN')\") en todo /admin/**.",
          "JWT de Azure AD validado por Spring Security (JWKS, iss, aud).",
          "Vendedor recibe 403; admin opera la topolog\u00eda."],
         accent=PURPLE, body_size=10.5)
    card(s, 6.85, 4.15, 6.0, 1.35, "Contrato consistente",
         ["POST responde 201; GET 200; DELETE 200/204.",
          "Errores de dominio \u2192 404 controlado (RecursoNoEncontrado).",
          "Health p\u00fablico en /health para monitoreo."],
         accent=GREEN, body_size=10.5)
    code(s, 0.5, 5.55, 12.35, 1.35,
         "@RestController\n"
         "@RequestMapping(\"/admin\")\n"
         "@PreAuthorize(\"hasRole('PEDIDOS_ADMIN')\")\n"
         "public class AdminController {\n"
         "  @PostMapping(\"/queues\") @ResponseStatus(HttpStatus.CREATED)\n"
         "  public Map<String,String> crearCola(@Valid @RequestBody ColaRequest r) { ... }\n"
         "}",
         size=8.0, title="web/AdminController.java")
    notes(s, "Min 5:20-5:50. Indicador 6 (13%). Mostrar el catalogo de "
             "endpoints: consultas, purga, publicacion de eventos y CRUD de "
             "topologia. Destacar que todo /admin exige rol PEDIDOS_ADMIN y "
             "que hay un health publico.")


def s12_ind7():
    s = new_slide()
    header(s, "7 \u00b7 Encapsulaci\u00f3n en RabbitAdminService",
           "El controlador no conoce RabbitMQ: solo llama al servicio",
           chip="R\u00fabrica 10%", chip_color=BLUE, chip_w=2.0)
    node(s, 0.6, 1.45, 3.4, 1.05, "AdminController", "valida y delega", BLUE, 11, 8.5)
    arrow(s, 4.10, 1.83, 0.45, 0.28)
    node(s, 4.65, 1.45, 3.6, 1.05, "RabbitAdminService", "reglas de negocio MQ", CYAN, 11, 8.5)
    arrow(s, 8.35, 1.83, 0.45, 0.28)
    node(s, 8.90, 1.45, 3.85, 1.05, "AmqpAdmin (RabbitAdmin)", "declara/elimina en el broker", GREEN, 11, 8.5)
    node(s, 4.65, 2.75, 3.6, 0.95, "MensajeriaQueryService", "consultas y purga", PURPLE, 11, 8.5)
    arrow(s, 6.45, 2.46, 0.3, 0.28, color=PURPLE, down=True)
    arrow(s, 8.35, 3.10, 0.45, 0.28, color=PURPLE)
    lines(s, 8.90, 2.80, 3.85, 0.55,
          [("Management HTTP API :15672", 9, True, PURPLE),
           ("(rabbitmq_management)", 8, False, MUTED)], gap=0)
    code(s, 0.5, 3.95, 6.15, 2.95,
         "// Controlador: una linea de delegacion\n"
         "@PostMapping(\"/queues\")\n"
         "@ResponseStatus(HttpStatus.CREATED)\n"
         "public Map<String,String> crearCola(\n"
         "        @Valid @RequestBody ColaRequest r) {\n"
         "  rabbitAdmin.crearCola(r);\n"
         "  return Map.of(\"resultado\", \"Cola '\" + r.queueName()\n"
         "          + \"' creada exitosamente\");\n"
         "}\n\n"
         "// Servicio: encapsula AmqpAdmin\n"
         "public void crearCola(ColaRequest r) {\n"
         "  boolean d = r.durable() == null || r.durable();\n"
         "  amqpAdmin.declareQueue(new Queue(r.queueName(), d,\n"
         "          false, r.autoDelete() != null && r.autoDelete()));\n"
         "}",
         size=8.2, title="web/AdminController.java  +  service/RabbitAdminService.java")
    card(s, 6.85, 3.95, 6.0, 1.35, "Separaci\u00f3n de responsabilidades",
         ["El controlador solo traduce HTTP \u2194 DTO.",
          "El servicio decide durable/autoDelete y qu\u00e9 API de RabbitMQ usar.",
          "Cambiar a otra implementaci\u00f3n no toca el controlador."],
         accent=GREEN, body_size=10.5)
    card(s, 6.85, 5.50, 6.0, 1.40, "Dos caminos bien separados",
         ["Topolog\u00eda (crear/eliminar): AmqpAdmin v\u00eda AMQP.",
          "Observabilidad (listar, ver, purgar): Management HTTP API.",
          "Root cause resuelto: vhost / codificado como %2F con URI.create."],
         accent=CYAN, body_size=10.5)
    notes(s, "Min 5:50-6:15. Indicador 7 (10%). Explicar las dos capas: el "
             "controlador delega en RabbitAdminService, que encapsula AmqpAdmin; "
             "las consultas van por MensajeriaQueryService a la Management API. "
             "Mencionar el detalle del vhost %2F si preguntan.")


def s13_ind8():
    s = new_slide()
    header(s, "8 \u00b7 Validaci\u00f3n de entradas con DTOs",
           "Bean Validation antes de tocar el broker",
           chip="R\u00fabrica 7%", chip_color=BLUE, chip_w=2.0)
    code(s, 0.5, 1.30, 6.15, 2.55,
         "public record ColaRequest(\n"
         "  @NotBlank(message = \"El nombre es obligatorio.\")\n"
         "  @Size(min = 3, max = 50,\n"
         "        message = \"Entre 3 y 50 caracteres.\")\n"
         "  @Pattern(regexp = \"^[a-zA-Z0-9._-]+$\",\n"
         "           message = \"Caracteres no permitidos.\")\n"
         "  String queueName,\n"
         "  Boolean durable,\n"
         "  Boolean autoDelete) {}",
         size=8.4, title="dto/ColaRequest.java")
    code(s, 6.85, 1.30, 6.0, 2.55,
         "public record ExchangeRequest(\n"
         "  @NotBlank @Size(min = 3, max = 50)\n"
         "  @Pattern(regexp = \"^[a-zA-Z0-9._-]+$\")\n"
         "  String exchangeName,\n\n"
         "  @NotBlank\n"
         "  @Pattern(regexp = \"(?i)direct|topic|fanout|headers\",\n"
         "      message = \"Tipo invalido...\")\n"
         "  String type, ...) {}",
         size=8.4, title="dto/ExchangeRequest.java")
    code(s, 0.5, 4.00, 6.15, 1.55,
         "@NotBlank\n"
         "@Pattern(regexp = \"^[a-zA-Z0-9._*#-]+$\",\n"
         "    message = \"Routing key invalida.\")\n"
         "String routingKey",
         size=8.6, title="dto/BindingRequest.java \u2014 routing key")
    code(s, 6.85, 4.00, 6.0, 1.55,
         "HTTP 400 Bad Request\n"
         "{\n"
         "  \"queueName\": \"Entre 3 y 50 caracteres.\",\n"
         "  \"type\": \"Use direct, topic, fanout o headers.\"\n"
         "}",
         size=8.6, title="Respuesta de error por campo (GlobalExceptionHandler)")
    card(s, 0.5, 5.70, 12.35, 1.2, "Por qu\u00e9 cumple y c\u00f3mo se verific\u00f3",
         ["@Valid en cada @RequestBody + @Validated en el controlador. "
          "Nombres con longitud y car\u00e1cter permitido; tipo de exchange "
          "restringido; routing key con comodines permitidos. "
          "AdminControllerIT: 12/12 pruebas contra RabbitMQ real, incluidos "
          "los casos 400."],
         accent=GREEN, body_size=10.5)
    notes(s, "Min 6:15-6:35. Indicador 8 (7%). Mostrar los tres DTOs y el "
             "ejemplo de 400 con detalle por campo. Cerrar EP3: 'con esto "
             "quedan cubiertos los ocho indicadores, 100% de la rubrica "
             "interna de EP3.'")


def s14_div_ep4():
    section("PARTE 2  \u00b7  EP4", "Infraestructura, identidad y demo",
            "Cl\u00faster RabbitMQ, IDaaS, OIDC/JWT, API Manager, despliegue "
            "Docker y demostraci\u00f3n en vivo.", accent=GREEN)
    notes(prs.slides[-1], "Min 6:35. Transicion: 'Ahora EP4: la "
          "infraestructura que sostiene lo anterior y la demo en vivo.'")


def s15_cluster():
    s = new_slide()
    header(s, "EP4 \u00b7 Cl\u00faster RabbitMQ de 2 nodos",
           "Alta disponibilidad con Docker Compose",
           chip="Docker", chip_color=GREEN, chip_w=1.6)
    code(s, 0.5, 1.30, 6.15, 3.05,
         "services:\n"
         "  rabbitmq-node1:\n"
         "    image: rabbitmq:3.13-management\n"
         "    hostname: rabbitmq-node1\n"
         "    ports: [\"5672:5672\", \"15672:15672\"]\n"
         "    environment:\n"
         "      RABBITMQ_ERLANG_COOKIE: rabbitmq-erlang-cookie-pedidos360\n\n"
         "  rabbitmq-node2:\n"
         "    image: rabbitmq:3.13-management\n"
         "    hostname: rabbitmq-node2\n"
         "    environment:\n"
         "      RABBITMQ_ERLANG_COOKIE: rabbitmq-erlang-cookie-pedidos360\n"
         "    command: |\n"
         "      rabbitmq-server &\n"
         "      rabbitmqctl stop_app\n"
         "      rabbitmqctl join_cluster rabbit@rabbitmq-node1\n"
         "      rabbitmqctl start_app",
         size=7.6, title="docker-compose.yml \u2014 cl\u00faster")
    card(s, 6.85, 1.30, 6.0, 1.5, "Nodos y puertos",
         ["node1: AMQP 5672 \u00b7 UI 15672",
          "node2: AMQP 5673 \u00b7 UI 15673",
          "Mismo erlang cookie \u2192 join_cluster exitoso."],
         accent=GREEN, body_size=10.5)
    card(s, 6.85, 2.95, 6.0, 1.4, "Evidencia en vivo",
         ["UI muestra 2 nodos en el cl\u00faster.",
          "3 colas principales + 3 DLQ.",
          "Exchanges Direct y Topic con sus bindings."],
         accent=BLUE, body_size=10.5)
    code(s, 6.85, 4.50, 6.0, 1.35,
         "docker compose up -d\n"
         "docker exec pedidos360-rabbitmq-node1-1 \\\n"
         "  rabbitmqctl cluster_status\n"
         "# UI: http://localhost:15672  (admin/admin)\n"
         "#     http://localhost:15673  (admin/admin)",
         size=8.4, title="Comandos de demo")
    card(s, 0.5, 4.55, 6.15, 1.3, "Por qu\u00e9 2 nodos",
         ["Si un nodo cae, el cl\u00faster conserva la topolog\u00eda y las "
          "colas. Es el requisito expl\u00edcito de EP4 y la base de la "
          "tolerancia a fallos."],
         accent=AMBER, body_size=10.5)
    lines(s, 0.5, 6.05, 12.3, 0.8,
          [("Demostraci\u00f3n: abrir la UI, pesta\u00f1a Overview/Nodes (2 nodos "
            "verdes), Queues (6) y Exchanges (Direct + Topic + DLX).", 10.5,
            False, MUTED)], gap=0)
    notes(s, "Min 6:45-7:15. Mostrar el compose y la UI. Senalar los dos "
             "nodos verdes, las 6 colas (3 + 3 DLQ) y los exchanges Direct y "
             "Topic. Si hay tiempo, ejecutar cluster_status en vivo.")


def s16_idaas():
    s = new_slide()
    header(s, "EP4 \u00b7 IDaaS: tenant, usuarios y roles",
           "Azure AD / Entra ID con OAuth 2.0 y OpenID Connect",
           chip="IDaaS", chip_color=PURPLE, chip_w=1.5)
    data = [
        ["Elemento", "Valor"],
        ["Tenant", "0b4bca41-b3f5-427c-aeac-2dbcd055f91d"],
        ["Dominio", "matiaspulgar.onmicrosoft.com"],
        ["SPA clientId", "54b906c8-47fb-4066-a49a-b3aa7f05427e"],
        ["API clientId", "6da3f8f4-905c-4c76-abf0-c711d0dd3926"],
        ["Scope", "api://6da3f8f4-.../access_as_user"],
    ]
    table(s, 0.5, 1.30, 7.2, 2.75, data, col_w=[1.6, 5.6], size=9,
          header_size=9.5, header_fill=PURPLE)
    card(s, 7.95, 1.30, 4.9, 2.75, "Usuarios de prueba y roles",
         ["\u2022 maria \u2014 rol vendedor",
          "   GET 200 \u00b7 POST 201",
          "   PATCH / DELETE \u2192 403",
          "\u2022 jose \u2014 rol administrador",
          "   PATCH 200 \u00b7 DELETE 204",
          "   acceso total a /admin/**"],
         accent=PURPLE, body_size=10.5)
    card(s, 0.5, 4.25, 6.0, 1.55, "Configuraci\u00f3n del tenant",
         ["App registration SPA (cliente p\u00fablico, PKCE).",
          "App registration API que expone el scope access_as_user.",
          "App roles PEDIDOS_ADMIN y PEDIDOS_VENDEDOR asignados a usuarios."],
         accent=BLUE, body_size=10.5)
    card(s, 6.85, 4.25, 6.0, 1.55, "Por qu\u00e9 cumple",
         ["Tenant real con usuarios y roles.",
          "El mismo token se valida en BFF, backend y admin.",
          "Los roles viajan en el claim roles del access_token."],
         accent=GREEN, body_size=10.5)
    code(s, 0.5, 5.95, 12.35, 0.95,
         "// environment.ts\n"
         "azure: { tenantId: '0b4bca41-...', spaClientId: '54b906c8-...',\n"
         "         apiClientId: '6da3f8f4-...' }",
         size=8.2)
    notes(s, "Min 7:15-7:40. Mostrar el tenant y los dos usuarios. Enfatizar "
             "la diferencia de roles: maria (vendedor) puede listar y crear "
             "pero recibe 403 al cambiar estado o eliminar; jose (admin) puede "
             "todo. Eso demuestra autorizacion por rol, no solo autenticacion.")


def s17_oidc():
    s = new_slide()
    header(s, "EP4 \u00b7 Login OIDC y JWT en el frontend",
           "MSAL + PKCE: el token viaja autom\u00e1ticamente en cada llamada",
           chip="OIDC", chip_color=PURPLE, chip_w=1.5)
    # flujo
    node(s, 0.5, 1.35, 3.0, 0.95, "SPA Angular", "MSAL \u00b7 PKCE", BLUE)
    arrow(s, 3.60, 1.68, 0.4, 0.28, color=PURPLE)
    node(s, 4.10, 1.35, 3.2, 0.95, "Azure AD", "login + consentimiento", PURPLE)
    arrow(s, 7.40, 1.68, 0.4, 0.28, color=PURPLE)
    node(s, 7.90, 1.35, 4.9, 0.95, "access_token (JWT)", "openid \u00b7 profile \u00b7 access_as_user", GREEN)
    arrow(s, 2.0, 2.40, 0.28, 0.55, color=PURPLE, down=True)
    node(s, 0.5, 3.05, 3.0, 0.95, "BFF :8085", "valida JWKS/iss/aud", BLUE)
    lines(s, 0.5, 4.15, 8.0, 0.6,
          [("El interceptor de MSAL agrega Authorization: Bearer <JWT> a toda "
            "llamada al BFF (strictMatching:false).", 10.5, False, INK)], gap=0)
    card(s, 0.5, 4.85, 6.0, 1.15, "Validaci\u00f3n del token",
         ["Firma contra JWKS, issuer (v1 y v2), audience y expiraci\u00f3n.",
          "Sin token \u2192 401; token v\u00e1lido sin rol \u2192 403."],
         accent=RED, body_size=10.5)
    card(s, 6.85, 4.85, 6.0, 1.15, "Roles en el frontend",
         ["AuthStateService decodifica el claim roles.",
          "La UI muestra acciones de admin solo a jose."],
         accent=GREEN, body_size=10.5)
    code(s, 0.5, 6.10, 12.35, 0.8,
         "protectedResourceMap = new Map([[apiBase, [environment.apiScope]]]);\n"
         "// apiScope = api://6da3f8f4-.../access_as_user",
         size=8.2)
    notes(s, "Min 7:40-8:05. Explicar el flujo OIDC: la SPA redirige a Azure "
             "AD con PKCE, recibe el access_token y MSAL lo adjunta como Bearer. "
             "El BFF valida firma, issuer y audience; backend y admin hacen lo "
             "mismo. Mostrar en Network el header Authorization si se pide.")


def s18_apim():
    s = new_slide()
    header(s, "EP4 \u00b7 API Manager y validaci\u00f3n JWT",
           "Implementado y probado en EP2; evidencia archivada",
           chip="Evidencia EP2", chip_color=AMBER, chip_w=2.1)
    card(s, 0.5, 1.30, 5.2, 3.05, "Qu\u00e9 se implement\u00f3",
         ["API Gateway HTTP API con authorizer JWT.",
          "Rutas /api/pedidos y /api/pedidos/{id} hacia el backend.",
          "Validaci\u00f3n de firma contra JWKS del IDaaS.",
          "CORS respondido en el gateway (preflight 204).",
          "Sin token, token inv\u00e1lido o issuer falso \u2192 401."],
         accent=AMBER, body_size=10.5)
    data = [
        ["Prueba", "Resultado"],
        ["Sin token", "401"],
        ["Token inv\u00e1lido / firma / issuer", "401"],
        ["GET /api/pedidos", "200"],
        ["POST /api/pedidos", "201"],
        ["PATCH estado (vendedor)", "403"],
        ["PATCH estado (admin)", "200"],
        ["DELETE (vendedor)", "403"],
        ["DELETE (admin)", "204"],
        ["Preflight CORS", "204"],
    ]
    table(s, 5.95, 1.30, 3.35, 3.05, data, col_w=[2.2, 1.0], size=8.5,
          header_size=8.5, header_fill=AMBER)
    card(s, 9.55, 1.30, 3.3, 3.05, "Estado actual",
         ["Los recursos AWS se dieron de baja al cerrar EP2.",
          "La evidencia queda en docs/evidencias/run-final/.",
          "La demo viva corre en Docker con el BFF validando el mismo JWT."],
         accent=RED, body_size=10)
    rect(s, 0.5, 4.60, 12.35, 1.05, fill=LIGHT, line=BORDER, line_w=0.75,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    lines(s, 0.7, 4.70, 11.95, 0.9,
          [("Equivalencia funcional en vivo:  SPA \u2192 BFF (:8085) \u2192 Backend (:8090)",
            11.5, True, INK),
           ("El BFF exige el mismo JWT y reenv\u00eda el Bearer al backend; sin "
            "token responde 401, con rol insuficiente 403.", 10.5, False, MUTED)],
          gap=3)
    code(s, 0.5, 5.85, 12.35, 1.05,
         "# Evidencia EP2 (extracto)\n"
         "01-sin-token-401.txt          02-token-invalido-401.txt\n"
         "03-get-pedidos-200.txt        05-post-pedidos-201.txt\n"
         "08-patch-estado-admin-200.txt 09-delete-pedido-admin-204.txt",
         size=8.6)
    notes(s, "Min 8:05-8:35. Ser transparente: 'El API Manager se implemento y "
             "se probo en EP2; los recursos AWS se dieron de baja y la evidencia "
             "esta archivada en docs/evidencias/run-final. Para la demo viva, el "
             "BFF cumple el mismo rol: valida el JWT y solo entonces reenvia al "
             "backend.' Mostrar la tabla de resultados.")


def s19_docker():
    s = new_slide()
    header(s, "EP4 \u00b7 Despliegue Docker en vivo",
           "Un solo comando levanta los 6 servicios",
           chip="docker compose", chip_color=GREEN, chip_w=2.2)
    data = [
        ["Servicio", "Host \u2192 contenedor", "Rol"],
        ["front", "4200 \u2192 80", "SPA Angular + nginx"],
        ["bff", "8085 \u2192 8085", "BFF con validaci\u00f3n JWT"],
        ["backend", "8090 \u2192 8090", "API REST + listeners"],
        ["admin", "8091 \u2192 8091", "API de administraci\u00f3n MQ"],
        ["rabbitmq-node1", "5672 / 15672", "Broker + Management UI"],
        ["rabbitmq-node2", "5673 / 15673", "Nodo del cl\u00faster"],
    ]
    table(s, 0.5, 1.30, 7.6, 3.0, data, col_w=[2.0, 2.2, 3.2], size=9.5,
          header_size=9.5)
    code(s, 8.35, 1.30, 4.5, 3.0,
         "docker compose up -d --build\n\n"
         "docker compose ps\n\n"
         "# health\n"
         "curl localhost:8090/health   # 200\n"
         "curl localhost:8091/health   # 200\n"
         "curl localhost:8085/bff/pedidos\n"
         "# 401 sin token (correcto)\n"
         "curl localhost:4200          # 200",
         size=8.2, title="Comandos")
    kpis = [
        ("200", "backend /health", GREEN),
        ("200", "admin /health", GREEN),
        ("401", "BFF sin token", AMBER),
        ("200", "SPA :4200", GREEN),
    ]
    x = 0.5
    for v, l, c in kpis:
        kpi(s, x, 4.55, 2.95, 1.1, v, l, c)
        x += 3.08
    card(s, 0.5, 5.85, 12.35, 1.05, "Reproducibilidad",
         ["Dockerfiles multi-stage (Maven \u2192 JRE) para backend, BFF y admin; "
          "Node \u2192 nginx para la SPA. Un solo docker compose up --build -d "
          "levant\u00f3 el stack completo y la cadena de eventos funcion\u00f3 "
          "end-to-end."],
         accent=GREEN, body_size=10.5)
    notes(s, "Min 8:35-9:00. Mostrar docker compose ps con los 6 contenedores "
             "Up y los health checks. Aclarar los 401 del BFF sin token como "
             "comportamiento correcto. Este es el despliegue en vivo de EP4.")


def s20_demo():
    s = new_slide()
    header(s, "Demo en vivo \u00b7 guion de 4 pasos",
           "Qu\u00e9 mostrar, en qu\u00e9 orden y qu\u00e9 resultado esperar",
           chip="En vivo", chip_color=AMBER, chip_w=1.5)
    steps = [
        ("1", "Login con maria", "Abrir http://localhost:4200, iniciar sesi\u00f3n "
         "OIDC y volver a la SPA. En Network se ve el Bearer.", PURPLE),
        ("2", "Crear pedido > 1000", "POST desde la SPA. Respuesta 201. En logs: "
         "notificacion \u2192 documento \u2192 ticket.abierto.", BLUE),
        ("3", "Ver la cadena", "RabbitMQ UI: 3 colas consumidas y exchange "
         "Topic con eventos. Logs del backend con ACK.", GREEN),
        ("4", "Forzar DLQ y admin", "Pedido con detalle FORZAR_DLQ \u2192 3 "
         "reintentos \u2192 DLQ. Luego crear/eliminar una cola en /admin.", RED),
    ]
    pos = [(0.5, 1.30), (6.85, 1.30), (0.5, 3.30), (6.85, 3.30)]
    for (n, t, d, c), (x, y) in zip(steps, pos):
        rect(s, x, y, 6.0, 1.75, fill=LIGHT, line=BORDER, line_w=0.75,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
        rect(s, x, y, 0.09, 1.75, fill=c,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        rect(s, x + 0.22, y + 0.18, 0.55, 0.55, fill=c,
             shape=MSO_SHAPE.OVAL)
        lines(s, x + 0.22, y + 0.18, 0.55, 0.55,
              [(n, 18, True, WHITE)], align=PP_ALIGN.CENTER, gap=0,
              anchor=MSO_ANCHOR.MIDDLE)
        lines(s, x + 0.92, y + 0.16, 4.9, 0.35, [(t, 13, True, c)], gap=0)
        lines(s, x + 0.92, y + 0.55, 4.9, 1.05, [(d, 10.5, False, INK)], gap=0)
    rect(s, 0.5, 5.35, 12.35, 1.5, fill=NAVY, line=None,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    lines(s, 0.75, 5.45, 11.9, 1.3,
          [("Resultado esperado", 11, True, CYAN),
           ("201 al crear \u00b7 3 eventos publicados y consumidos \u00b7 1 "
            "mensaje en DLQ tras 3 reintentos \u00b7 201/200 en el admin y "
            "403 con maria en endpoints de administraci\u00f3n.", 11, False,
            WHITE),
           ("Si algo no responde tras reiniciar Docker: docker compose up -d "
            "--force-recreate backend bff admin", 9.5, False, PALE)],
          gap=3)
    notes(s, "Min 9:00-9:40. Este es el corazon de EP4. Seguir los cuatro "
             "pasos en orden. Si el tiempo aprieta, hacer 1, 2 y 4. Tener a mano "
             "el comando de force-recreate por si los puertos Java no responden "
             "tras un reinicio de Docker Desktop.")


def s21_checklist():
    s = new_slide()
    header(s, "Mapeo r\u00fabrica \u2192 evidencia", "Checklist 100% EP3 + EP4",
           chip="100%", chip_color=GREEN, chip_w=1.3)
    ep3 = [
        ["Indicador EP3", "%", "\u2713"],
        ["Configuraci\u00f3n centralizada", "12%", "\u2713"],
        ["Beans Queue/Exchange/Binding/DLQ", "13%", "\u2713"],
        ["Aislamiento de capas", "10%", "\u2713"],
        ["@RabbitListener por dominio", "15%", "\u2713"],
        ["ACK manual + reintentos + DLQ", "20%", "\u2713"],
        ["API REST administradora", "13%", "\u2713"],
        ["Encapsulaci\u00f3n RabbitAdminService", "10%", "\u2713"],
        ["Validaci\u00f3n de DTOs", "7%", "\u2713"],
    ]
    table(s, 0.5, 1.30, 6.0, 4.15, ep3, col_w=[4.2, 0.9, 0.7], size=9.5,
          header_size=9.5, header_fill=BLUE)
    ep4 = [
        ["Requisito EP4", "\u2713"],
        ["API Manager + validaci\u00f3n JWT (evidencia)", "\u2713"],
        ["Rechazo sin JWT (401) y aceptaci\u00f3n con JWT (200)", "\u2713"],
        ["Tenant IDaaS con usuarios de prueba", "\u2713"],
        ["Frontend OIDC enviando JWT", "\u2713"],
        ["Despliegue en vivo de front y backend", "\u2713"],
        ["Cl\u00faster de 2 nodos con docker-compose", "\u2713"],
        ["3 colas + 3 DLQ y exchanges Direct/Topic", "\u2713"],
        ["Presentaci\u00f3n de 5 a 10 min, lenguaje t\u00e9cnico", "\u2713"],
    ]
    table(s, 6.85, 1.30, 6.0, 4.15, ep4, col_w=[5.3, 0.7], size=9.5,
          header_size=9.5, header_fill=GREEN)
    rect(s, 0.5, 5.70, 12.35, 1.15, fill=RGBColor(0xEC, 0xF6, 0xF1),
         line=GREEN, line_w=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    lines(s, 0.75, 5.80, 11.9, 0.95,
          [("Cierre de la r\u00fabrica", 11, True, GREEN),
           ("Los 8 indicadores de EP3 suman 100% interno; los 8 requisitos de "
            "EP4 quedan demostrados en vivo sobre Docker, con la evidencia del "
            "API Manager archivada.", 10.5, False, INK)], gap=3)
    notes(s, "Min 9:40-10:00. Recorrer el checklist como cierre: cada "
             "indicador tiene su slide y su archivo; cada requisito EP4 tiene su "
             "demo. 'Con esto consideramos cubierta la pauta completa.'")


def s22_cierre():
    s = new_slide()
    rect(s, 0, 0, SW, SH, fill=NAVY)
    rect(s, 0, 0, 0.32, SH, fill=GREEN)
    lines(s, 1.0, 1.15, 11.0, 0.4, [("CIERRE", 14, True, CYAN)], gap=0)
    lines(s, 0.96, 1.60, 11.5, 1.0, [("Tres ideas para llevar", 34, True, WHITE)],
          gap=0)
    ideas = [
        ("Mensajer\u00eda desacoplada", "3 dominios con 3 colas y 3 DLQ; "
         "cadena de eventos tolerante a fallos.", GREEN),
        ("Errores bajo control", "ACK manual, 3 reintentos y DLQ; nada se "
         "pierde en silencio.", AMBER),
        ("Identidad y despliegue", "OIDC/JWT con roles y stack completo en "
         "Docker con un comando.", BLUE),
    ]
    x = 1.0
    for t, d, c in ideas:
        rect(s, x, 3.05, 3.55, 1.75, fill=NAVY2, line=RGBColor(0x2A, 0x3C, 0x5C),
             line_w=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, x, 3.05, 3.55, 0.08, fill=c,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        lines(s, x + 0.2, 3.22, 3.15, 0.35, [(t, 13, True, WHITE)], gap=0)
        lines(s, x + 0.2, 3.62, 3.15, 1.05, [(d, 10.5, False, PALE)], gap=0)
        x += 3.75
    lines(s, 1.0, 5.25, 11.0, 0.5,
          [("\u00bfPreguntas?  \u00b7  Gracias.", 24, True, WHITE)], gap=0)
    lines(s, 1.0, 5.95, 11.0, 0.7,
          [("Riesgos y mitigaci\u00f3n: broker ca\u00eddo \u2192 publisher fail-safe; "
            "fallo de negocio \u2192 DLQ; token expirado \u2192 refresh silencioso; "
            "puertos tras reinicio \u2192 force-recreate.", 10.5, False, PALE)],
          gap=0)
    notes(s, "Min 10:00. Cerrar con las tres ideas y abrir preguntas. Si "
             "preguntan por la nube: explicar que AWS se dio de baja y que la "
             "demo equivalente corre en Docker; el API Manager quedo como "
             "evidencia de EP2. Tener listos los archivos y la UI de RabbitMQ.")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    global prs
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/presentacion/Pedidos360-EP3-EP4.pptx")
    args = ap.parse_args()

    prs = Presentation()
    prs.slide_width = I(SW)
    prs.slide_height = I(SH)

    builders = [
        s01_portada, s02_agenda, s03_resumen, s04_arquitectura,
        s05_div_ep3, s06_ind1, s07_ind2, s08_ind3, s09_ind4, s10_ind5,
        s11_ind6, s12_ind7, s13_ind8,
        s14_div_ep4, s15_cluster, s16_idaas, s17_oidc, s18_apim,
        s19_docker, s20_demo, s21_checklist, s22_cierre,
    ]
    for b in builders:
        b()

    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prs.save(out)
    print(f"OK  {out}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
