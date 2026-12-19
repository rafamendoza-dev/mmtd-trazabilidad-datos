"""Lógica de evaluación (OE2, Capítulo 8): nivel por dimensión, madurez global y brechas."""
from __future__ import annotations

from .matriz import NIVELES_CON_CRITERIOS, Matriz

VALORES = ("Sí", "Parcial", "No")


def nivel_dimension(matriz: Matriz, dimension: str, respuestas: dict[str, str]) -> int:
    nivel = 1
    for k in NIVELES_CON_CRITERIOS:
        if all(respuestas.get(c.id) == "Sí" for c in matriz.criterios(dimension, k)):
            nivel = k
        else:
            break
    return nivel


def evaluar(matriz: Matriz, respuestas: dict[str, str]) -> dict:
    for cid, valor in respuestas.items():
        if valor not in VALORES:
            raise ValueError(f"Valor inválido en {cid}: '{valor}'. Use Sí, Parcial o No.")
    dims = [d.id for d in matriz.dimensiones]
    niveles = {d: nivel_dimension(matriz, d, respuestas) for d in dims}
    brechas = {
        d: [c.id for c in matriz.criterios(d, niveles[d] + 1) if respuestas.get(c.id) != "Sí"] if niveles[d] < 5 else []
        for d in dims
    }
    g = min(niveles.values())
    return {
        "niveles": niveles,
        "madurez_global": g,
        "promedio": round(sum(niveles.values()) / len(niveles), 2),
        "brechas": brechas,
        "eslabones": [d for d in dims if niveles[d] == g],
        "provisional": any(cid not in respuestas for cid in matriz.ids()),
    }
