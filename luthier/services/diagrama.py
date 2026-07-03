_PLAN_W        = 760
_PLAN_LEFT     = 16
_PLAN_USABLE   = _PLAN_W - _PLAN_LEFT - 18   # 726
_MARKER_FRETS  = [3, 5, 7, 9, 12, 15, 17, 19]


def build_plan_data(tabla: list[dict], tiro: float) -> dict:
    """Posiciones SVG horizontales para el panel del diapasón."""
    if not tabla:
        return {}

    frets = []
    for row in tabla:
        n = row["traste"]
        d = row["distancia_cejuela"]
        x = _PLAN_LEFT + (d / tiro) * _PLAN_USABLE
        frets.append({"n": n, "x": f"{x:.2f}", "is_12": n == 12})

    distances = [row["distancia_cejuela"] for row in tabla]
    markers = []
    for m in _MARKER_FRETS:
        if m > len(tabla):
            continue
        prev_d = distances[m - 2] if m > 1 else 0
        cur_d = distances[m - 1]
        mid_x = _PLAN_LEFT + ((prev_d + cur_d) / 2 / tiro) * _PLAN_USABLE
        markers.append({"n": m, "x": f"{mid_x:.2f}", "is_double": m == 12})

    return {"frets": frets, "markers": markers}


_Y_TOP      = 10
_Y_BOTTOM   = 490
_X_LEFT     = 22
_X_RIGHT    = 72
_X_MID      = (_X_LEFT + _X_RIGHT) / 2   # 47.0
_TEXT_X     = 76
_VIEW_WIDTH = 100
_N_STRINGS  = 6

_FRET_IMG_H    = 3.0   # height of traste.png overlay (SVG user units)
_FRET_IMG_HALF = _FRET_IMG_H / 2


def _fmt(v: float) -> str:
    """Format float as dot-decimal string — never locale-formatted."""
    return f"{v:.1f}"


def build_svg_data(tabla: list[dict]) -> dict:
    if not tabla:
        return {}

    alto_util = _Y_BOTTOM - _Y_TOP
    last_dist = tabla[-1]["distancia_cejuela"]
    board_w   = _X_RIGHT - _X_LEFT

    def fret_y(dist: float) -> float:
        return round(_Y_TOP + (dist / last_dist) * alto_util, 1)

    frets       = []
    fret_images = []

    for row in tabla:
        y     = fret_y(row["distancia_cejuela"])
        n     = row["traste"]
        img_y = round(y - _FRET_IMG_HALF, 1)

        frets.append({
            "n":    n,
            "y":    _fmt(y),
            "is_12": n == 12,
        })
        fret_images.append({
            "x":  str(_X_LEFT),
            "y":  _fmt(img_y),
            "w":  str(board_w),
            "h":  _fmt(_FRET_IMG_H),
        })

    # 6 string positions evenly spaced inside the board
    string_xs = [
        _fmt(round(_X_LEFT + board_w * i / (_N_STRINGS + 1), 1))
        for i in range(1, _N_STRINGS + 1)
    ]

    return {
        "frets":        frets,
        "fret_images":  fret_images,
        "string_xs":    string_xs,
        "x_left":       str(_X_LEFT),
        "x_right":      str(_X_RIGHT),
        "x_mid":        _fmt(round(_X_MID, 1)),
        "text_x":       str(_TEXT_X),
        "y_top":        str(_Y_TOP),
        "y_bottom":     str(_Y_BOTTOM),
        "board_width":  str(board_w),
        "board_height": str(_Y_BOTTOM - _Y_TOP),
        "view_width":   str(_VIEW_WIDTH),
        "view_height":  str(_Y_BOTTOM + 20),
    }
