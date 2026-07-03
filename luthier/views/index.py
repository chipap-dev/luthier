from django.shortcuts import render

from luthier.forms import LuthierForm
from luthier.services import build_plan_data, build_svg_data, calcular_trastes, get_luthier_context

_PRESETS = {
    (650.0, 19): "Guitarra",
    (648.0, 22): "Eléctrica",
    (864.0, 20): "Bajo",
    (430.0, 18): "Ukulele",
}


def _fmt(value: float, decimals: int = 3) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def luthier_view(request):
    form = LuthierForm(request.POST or None)
    tabla = None
    params = None
    svg_data = None
    plan_data = None
    tabla_display = None

    if request.method == "POST" and form.is_valid():
        tiro = form.cleaned_data["tiro"]
        trastes = form.cleaned_data["trastes"]
        unidad = form.cleaned_data["unidad"]
        tabla = calcular_trastes(tiro, trastes)
        traste_12 = tabla[11] if len(tabla) >= 12 else None
        params = {
            "tiro": tiro,
            "trastes": trastes,
            "unidad": unidad,
            "tiro_url": f"{tiro:g}",
            "tiro_fmt": _fmt(tiro, 1),
            "traste_12_dist": _fmt(traste_12["distancia_cejuela"], 2) if traste_12 else None,
            "instrumento": _PRESETS.get((float(tiro), int(trastes)), "Personalizado"),
        }
        svg_data = build_svg_data(tabla)
        plan_data = build_plan_data(tabla, tiro)
        tabla_display = [
            {
                "traste": row["traste"],
                "dist_cejuela": _fmt(row["distancia_cejuela"]),
                "tamano": _fmt(row["tamano"]),
                "dist_puente": _fmt(row["distancia_puente"]),
            }
            for row in tabla
        ]

    ctx = get_luthier_context()
    ctx.update({
        "form": form,
        "tabla": tabla,
        "tabla_display": tabla_display,
        "params": params,
        "svg_data": svg_data,
        "plan_data": plan_data,
    })
    return render(request, "luthier/index.html", ctx)
