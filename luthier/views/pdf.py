from django.http import HttpResponse
from django.shortcuts import redirect

from luthier.services import calcular_trastes
from luthier.services.pdf import (
    generar_plano_una_hoja_pdf,
    generar_plano_varias_hojas_pdf,
    generar_tabla_pdf,
)


def luthier_pdf_view(request):
    try:
        tiro    = float(request.GET.get("tiro", 0))
        trastes = int(request.GET.get("trastes", 0))
        unidad  = request.GET.get("unidad", "mm")
        tipo    = request.GET.get("tipo", "tabla")
    except (ValueError, TypeError):
        return redirect("luthier:index")

    if tiro <= 0 or trastes <= 0:
        return redirect("luthier:index")

    tabla = calcular_trastes(tiro, trastes)

    tiro_slug  = f"{tiro:.2f}".rstrip("0").rstrip(".")
    unidad_slug = "pulg" if "pulg" in unidad.lower() else unidad.lower()

    if tipo == "tabla":
        pdf = generar_tabla_pdf(tabla, tiro, trastes, unidad)
        name = f"Tabla_{tiro_slug}{unidad_slug}_x{trastes}.pdf"
    elif tipo == "plano-hoja":
        pdf = generar_plano_una_hoja_pdf(tabla, tiro, trastes, unidad)
        name = f"Plano_{tiro_slug}{unidad_slug}_x{trastes}.pdf"
    elif tipo == "plano-paginas":
        pdf = generar_plano_varias_hojas_pdf(tabla, tiro, trastes, unidad)
        name = f"Plano_{tiro_slug}{unidad_slug}_x{trastes}_paginas.pdf"
    else:
        return redirect("luthier:index")

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response
