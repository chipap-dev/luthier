_CONSTANTE = 17.817


def calcular_trastes(tiro: float, trastes: int) -> list[dict]:
    filas = []
    restante = tiro
    acumulado = 0.0
    for n in range(1, trastes + 1):
        tam = restante / _CONSTANTE
        acumulado += tam
        restante -= tam
        filas.append(
            {
                "traste": n,
                "distancia_cejuela": round(acumulado, 3),
                "tamano": round(tam, 3),
                "distancia_puente": round(restante, 3),
            }
        )
    return filas
