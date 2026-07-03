import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

MM = 72.0 / 25.4  # points per mm

# Margins / layout constants (mirror pdf_service.dart)
_M_TABLA = 15.0   # tabla pdf margin
_M_UNA   = 10.0   # single-sheet plano margin
_H_UNA   = 40.0   # header height, single-sheet
_PRE_ESC = 5.0    # space above nut
_M_LAT   = 12.0   # multi-page lateral margin
_M_SUP   = 12.0   # multi-page top margin
_M_INF   = 12.0   # multi-page bottom margin
_H_VAR   = 55.0   # header height, first page of multi-page
_PES     = 15.0   # CORTAR/PEGAR tab height
_BANDA   = 12.0   # lateral band width


# ─── Utilities ─────────────────────────────────────────────────────────────

def _fmt2(v):
    return f"{v:.2f}"


def _factor(unidad):
    s = unidad.lower()
    if "pulg" in s or "inch" in s:
        return 25.4
    if "cm" in s:
        return 10.0
    return 1.0


def _iso_fit(min_h_mm):
    """Smallest ISO portrait page (w_mm, h_mm, label) fitting min_h_mm."""
    for name, w, h in [
        ("A4", 210, 297), ("Oficio", 216, 356), ("A3", 297, 420),
        ("A2", 420, 594), ("A1", 594, 841), ("A0", 841, 1189),
    ]:
        if h >= min_h_mm:
            return w, h, f"{name} ({w}x{h}mm)"
    return 841, max(1189, int(min_h_mm) + 1), "Personalizado"


# ─── Tabla PDF ─────────────────────────────────────────────────────────────

def generar_tabla_pdf(tabla, tiro, trastes, unidad):
    buf = io.BytesIO()
    m = _M_TABLA * MM
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=m, rightMargin=m, topMargin=m, bottomMargin=m,
    )
    s = getSampleStyleSheet()

    data = [["Traste", "Dist. a cejuela", "Tamaño entre trastes", "Dist. al puente"]]
    for r in tabla:
        data.append([
            str(r["traste"]),
            _fmt2(r["distancia_cejuela"]),
            _fmt2(r["tamano"]),
            _fmt2(r["distancia_puente"]),
        ])

    t = Table(data, colWidths=[55, 130, 135, 130])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1,  0), colors.Color(.94, .94, .94)),
        ("FONTNAME",      (0, 0), (-1,  0), "Helvetica-Bold"),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("GRID",          (0, 0), (-1, -1), .3, colors.Color(.44, .44, .44)),
        ("FONTSIZE",      (0, 0), (-1, -1), 11),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.Color(.97, .97, .97)]),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    doc.build([
        Paragraph("Tabla de trastes",
                  ParagraphStyle("H", parent=s["Heading1"], fontSize=20, spaceAfter=4)),
        Paragraph(f"Tiro: {_fmt2(tiro)} | Unidad: {unidad} | Trastes: {trastes}",
                  s["Normal"]),
        Spacer(1, 12),
        t,
        Spacer(1, 16),
        Paragraph("Luthier - Calculadora de trastes - Chipap",
                  ParagraphStyle("F", fontSize=10, textColor=colors.Color(.4, .4, .4))),
    ])
    buf.seek(0)
    return buf.getvalue()


# ─── Plano helpers ─────────────────────────────────────────────────────────

def _draw_header_una(c, lx, top_rl, tiro, unidad, trastes, pw_mm, ph_mm, rec):
    y, lh = top_rl, 13
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(lx, y, "Plano 1:1")
    y -= lh
    c.setFont("Helvetica", 10)
    c.drawString(lx, y, f"Tiro: {_fmt2(tiro)} | Unidad: {unidad} | Trastes: {trastes}")
    y -= lh
    c.drawString(lx, y, f"Hoja: {round(pw_mm)}x{round(ph_mm)}mm | Recomendado: {rec}")
    y -= lh
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.Color(.4, .4, .4))
    c.drawString(lx, y, "Imprimir al 100% (tamaño real). Desactivar la opción de ajustar a página.")
    y -= 11
    c.drawString(lx, y,
        "Control 1:1: medir la regla de 100 mm (banda lateral derecha). Tiene que dar EXACTO 100 mm.")
    y -= 13
    c.setFont("Helvetica", 10)
    c.drawString(lx, y, "Luthier - Calculadora de trastes - Chipap")


def _draw_header_varias(c, lx, top_rl, tiro, unidad, trastes,
                         page_i, page_n, bw_mm, bh_mm):
    y, lh = top_rl, 13
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(lx, y, f"Plano 1:1 — Página {page_i}/{page_n}")
    y -= lh
    c.setFont("Helvetica", 10)
    c.drawString(lx, y, f"Tiro: {_fmt2(tiro)} | Unidad: {unidad} | Trastes: {trastes}")
    y -= lh
    c.drawString(lx, y, f"Hoja: {round(bw_mm)}x{round(bh_mm)}mm  (A4 apaisado/portrait)")
    y -= lh
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.Color(.4, .4, .4))
    c.drawString(lx, y, 'Imprimir al 100%. Desactivar "ajustar a página".')
    y -= 11
    c.drawString(lx, y,
        "Control 1:1: medir la regla de 100 mm (banda lateral derecha). Tiene que dar EXACTO 100 mm.")
    y -= 11
    if page_n > 1:
        c.drawString(lx, y,
            'Armado: recortar la franja "CORTAR" de páginas 2+. Apoyar ese borde')
        y -= 11
        c.drawString(lx, y,
            'sobre la línea "PEGAR HASTA AQUÍ" de la hoja anterior y pegar por detrás.')


def _draw_segment(c, lx, canvas_top, canvas_w_mm,
                   top_trim_mm, pre_scale_mm, content_mm, bottom_glue_mm,
                   base_mm, frets_mm, tiro_mm, d12_mm,
                   include_nut, include_ruler, show_cut, show_glue):
    """
    Draw one fingerboard segment.
      lx           — left edge of the canvas on the page (RL units)
      canvas_top   — RL y of the canvas top
    All y values inside the canvas are computed as:
      rl_y = canvas_top - mm_from_top * MM
    """

    def cy(y_from_top_mm):
        return canvas_top - y_from_top_mm * MM

    def fy(d_abs_mm):
        return cy(top_trim_mm + pre_scale_mm + (d_abs_mm - base_mm))

    band    = _BANDA * MM
    bx      = lx + band
    bw      = max(canvas_w_mm * MM - 2 * band, 40.0)
    cw      = canvas_w_mm * MM

    board_top = cy(top_trim_mm)
    board_h   = (pre_scale_mm + content_mm) * MM
    board_bot = board_top - board_h

    glue_h    = bottom_glue_mm * MM
    glue_top  = board_bot
    glue_bot  = glue_top - glue_h

    # ── CORTAR zone (pages 2+) ──────────────────────────────────────
    if show_cut and top_trim_mm > 0:
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.Color(.4, .4, .4))
        c.drawString(lx + 2, canvas_top - 11, "CORTAR")
        t = max(0.9 * MM, 0.8)
        c.setStrokeColor(colors.black)
        c.setLineWidth(t)
        c.line(lx,              board_top, lx + band - 2,  board_top)   # left band
        c.line(bx + bw + 2,    board_top, lx + cw,         board_top)   # right band

    # ── PEGAR zone (pages 1..n-1) ───────────────────────────────────
    if show_glue and bottom_glue_mm > 0:
        c.setFillColor(colors.Color(.88, .88, .88))
        c.rect(lx, glue_bot, cw, glue_h, fill=1, stroke=0)
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.Color(.4, .4, .4))
        c.drawString(lx + 2, glue_bot + 3, "PEGAR (por detrás)")
        c.drawString(bx + 2, glue_top + 3, "PEGAR HASTA AQUÍ")
        t = max(0.9 * MM, 0.8)
        c.setStrokeColor(colors.black)
        c.setLineWidth(t)
        c.line(lx,           glue_top, lx + band - 2, glue_top)  # left band
        c.line(bx + bw + 2, glue_top, lx + cw,        glue_top)  # right band

    # ── Board border ────────────────────────────────────────────────
    c.setStrokeColor(colors.black)
    c.setLineWidth(max(0.5 * MM, 0.6))
    c.rect(bx, board_bot, bw, board_h, fill=0, stroke=1)

    # ── Vertical grid every 5 mm ────────────────────────────────────
    step = 5.0 * MM
    c.setStrokeColor(colors.Color(.7, .7, .7))
    c.setLineWidth(max(0.3 * MM, 0.5))
    x = bx + step
    while x < bx + bw - 0.1:
        c.line(x, board_top, x, board_bot)
        x += step

    # ── Nut (first page only, base_mm == 0) ─────────────────────────
    if include_nut and base_mm == 0:
        y_nut = cy(top_trim_mm + pre_scale_mm)
        c.setStrokeColor(colors.black)
        c.setLineWidth(max(0.55 * MM, 0.8))
        c.line(bx, y_nut, bx + bw, y_nut)

    # ── 100 mm calibration ruler (right lateral band) ───────────────
    if include_ruler and content_mm >= 140:
        rx     = lx + cw - band / 2
        r_top  = cy(top_trim_mm + 20)
        r_h    = 100.0 * MM
        r_bot  = r_top - r_h
        c.setStrokeColor(colors.Color(.35, .35, .35))
        c.setLineWidth(max(0.9 * MM, 1.0))
        c.line(rx, r_top, rx, r_bot)
        # short horizontal caps
        cap = 3.0 * MM
        c.line(rx - cap / 2, r_top, rx + cap / 2, r_top)
        c.line(rx - cap / 2, r_bot, rx + cap / 2, r_bot)
        # rotated label
        c.saveState()
        c.translate(rx - 7, (r_top + r_bot) / 2)
        c.rotate(90)
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.Color(.35, .35, .35))
        c.drawCentredString(0, 0, "100 mm")
        c.restoreState()

    # ── Fret lines ──────────────────────────────────────────────────
    seg_end = base_mm + content_mm
    c.setStrokeColor(colors.black)
    c.setLineWidth(max(0.55 * MM, 0.8))
    for d in frets_mm:
        if base_mm <= d <= seg_end:
            c.line(bx, fy(d), bx + bw, fy(d))

    # ── Bridge line ─────────────────────────────────────────────────
    if base_mm <= tiro_mm <= seg_end:
        c.setLineWidth(max(0.9 * MM, 1.2))
        c.line(bx, fy(tiro_mm), bx + bw, fy(tiro_mm))

    # ── 12th fret dot ───────────────────────────────────────────────
    if d12_mm is not None and base_mm <= d12_mm <= seg_end:
        r = max(2.2 * MM, 5.0)
        c.setFillColor(colors.black)
        c.circle(bx + bw / 2, fy(d12_mm), r, fill=1, stroke=0)


# ─── Plano una hoja ────────────────────────────────────────────────────────

def generar_plano_una_hoja_pdf(tabla, tiro, trastes, unidad):
    buf      = io.BytesIO()
    f        = _factor(unidad)
    frets_mm = sorted(r["distancia_cejuela"] * f for r in tabla)
    tiro_mm  = tiro * f
    d12_mm   = frets_mm[11] if len(frets_mm) >= 12 else None

    req_h              = tiro_mm + _PRE_ESC + 2 * _M_UNA + _H_UNA
    pw_mm, ph_mm, rec  = _iso_fit(req_h)
    pw_pt, ph_pt       = pw_mm * MM, ph_mm * MM
    m                  = _M_UNA * MM
    canvas_w_mm        = pw_mm - 2 * _M_UNA

    c          = rl_canvas.Canvas(buf, pagesize=(pw_pt, ph_pt))
    header_top = ph_pt - m
    canvas_top = header_top - _H_UNA * MM

    _draw_header_una(c, m, header_top, tiro, unidad, trastes, pw_mm, ph_mm, rec)
    _draw_segment(
        c, m, canvas_top, canvas_w_mm,
        top_trim_mm=0, pre_scale_mm=_PRE_ESC,
        content_mm=tiro_mm, bottom_glue_mm=0,
        base_mm=0, frets_mm=frets_mm, tiro_mm=tiro_mm, d12_mm=d12_mm,
        include_nut=True, include_ruler=True,
        show_cut=False, show_glue=False,
    )
    c.save()
    buf.seek(0)
    return buf.getvalue()


# ─── Plano varias hojas (A4) ───────────────────────────────────────────────

def generar_plano_varias_hojas_pdf(tabla, tiro, trastes, unidad):
    buf      = io.BytesIO()
    f        = _factor(unidad)
    frets_mm = sorted(r["distancia_cejuela"] * f for r in tabla)
    tiro_mm  = tiro * f
    d12_mm   = frets_mm[11] if len(frets_mm) >= 12 else None

    bw_mm, bh_mm = 210.0, 297.0   # A4 portrait
    pw_pt, ph_pt = bw_mm * MM, bh_mm * MM
    canvas_w_mm  = bw_mm - 2 * _M_LAT

    # Available content height per page type
    avail_first = max(bh_mm - _M_SUP - _M_INF - _H_VAR - _PRE_ESC, 80.0)
    avail_other = max(bh_mm - _M_SUP - _M_INF, 80.0)

    # Build page plan
    pages = []
    base  = 0.0
    while base < tiro_mm:
        is_first = not pages
        avail    = avail_first if is_first else avail_other
        top_trim = 0.0 if is_first else _PES
        bot_glue = _PES
        content  = max(avail - top_trim - bot_glue, 30.0)
        if base + content >= tiro_mm:
            bot_glue = 0.0
            content  = max(tiro_mm - base, 10.0)
        pages.append({
            "base": base,
            "top":  top_trim,
            "cont": content,
            "glue": bot_glue,
        })
        base += content
        if len(pages) > 600:   # safety cap
            break

    n = len(pages)
    c = rl_canvas.Canvas(buf, pagesize=(pw_pt, ph_pt))

    for i, p in enumerate(pages):
        is_first = i == 0
        is_last  = i == n - 1
        lx       = _M_LAT * MM
        h_hdr    = _H_VAR if is_first else 0.0
        hdr_top  = ph_pt - _M_SUP * MM
        canvas_t = hdr_top - h_hdr * MM
        pre_sc   = _PRE_ESC if is_first else 0.0

        if is_first:
            _draw_header_varias(c, lx, hdr_top,
                                tiro, unidad, trastes, i + 1, n, bw_mm, bh_mm)

        _draw_segment(
            c, lx, canvas_t, canvas_w_mm,
            top_trim_mm=p["top"], pre_scale_mm=pre_sc,
            content_mm=p["cont"], bottom_glue_mm=p["glue"],
            base_mm=p["base"], frets_mm=frets_mm,
            tiro_mm=tiro_mm, d12_mm=d12_mm,
            include_nut=is_first, include_ruler=is_first,
            show_cut=not is_first, show_glue=not is_last,
        )

        if not is_last:
            c.showPage()

    c.save()
    buf.seek(0)
    return buf.getvalue()
