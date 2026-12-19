"""Mecanismo de diagnóstico (OE3, Capítulo 9): perfil y roadmap de brechas por olas."""
from __future__ import annotations

from .matriz import Matriz, dimension_de
from .motor import evaluar

PERFILES = ("ninguno", "PSE", "OIV")
ESFUERZOS = ("Bajo", "Medio", "Alto", "Sin estimar")
NOMBRE_NIVEL = {1: "Inicial", 2: "Gestionado", 3: "Definido", 4: "Medido", 5: "Optimizado"}


def exigencia(matriz: Matriz, cid: str, perfil: str) -> str:
    for ref in matriz.criterio(cid).mapeo_normativo:
        if "todos" in ref.obligados or perfil in ref.obligados:
            return "Legal directa"
    return "Buena práctica"


def _clave_orden(matriz, cid, respuestas, perfil, esfuerzo):
    return (
        0 if exigencia(matriz, cid, perfil) == "Legal directa" else 1,   # regla 1
        ESFUERZOS.index(esfuerzo.get(cid, "Sin estimar")),               # regla 2
        0 if respuestas.get(cid) == "Parcial" else 1,                    # regla 3
        cid,                                                             # regla 4
    )


def diagnosticar(matriz: Matriz, respuestas: dict[str, str], perfil: str = "ninguno",
                 objetivo: int = 3, esfuerzo: dict[str, str] | None = None) -> dict:
    if perfil not in PERFILES:
        raise ValueError(f"Perfil legal inválido: '{perfil}'")
    if not 2 <= objetivo <= 5:
        raise ValueError("El nivel objetivo debe estar entre 2 y 5")
    esfuerzo = esfuerzo or {}
    for cid, v in esfuerzo.items():
        if v not in ESFUERZOS:
            raise ValueError(f"Esfuerzo inválido en {cid}: '{v}'")

    res = evaluar(matriz, respuestas)
    g = res["madurez_global"]
    adelantados = sorted(
        c.id for d in matriz.dimensiones for c in d.criterios
        if c.nivel > res["niveles"][d.id] + 1 and respuestas.get(c.id) == "Sí"
    )

    roadmap, posteriores = [], {}
    if g < 5:
        simuladas, n = dict(respuestas), 0
        for k in range(g + 1, max(objetivo, g + 1) + 1):
            ola = [c.id for d in matriz.dimensiones for c in matriz.criterios(d.id, k) if respuestas.get(c.id) != "Sí"]
            if not ola:
                continue
            n += 1
            ola.sort(key=lambda cid: _clave_orden(matriz, cid, respuestas, perfil, esfuerzo))
            for cid in ola:
                simuladas[cid] = "Sí"
            proy = evaluar(matriz, simuladas)
            prioridad = "Mejora continua" if k > objetivo else {1: "Crítica", 2: "Alta"}.get(n, "Media")
            roadmap.append({
                "ola": n,
                "prioridad": prioridad,
                "nivel_global_que_desbloquea": proy["madurez_global"],
                "acciones": [_accion(matriz, i + 1, cid, respuestas, perfil, esfuerzo, proy) for i, cid in enumerate(ola)],
                "proyeccion": {"madurez_global": proy["madurez_global"], "promedio": proy["promedio"],
                               "niveles": proy["niveles"]},
            })
        posteriores = {d: b for d, b in evaluar(matriz, simuladas)["brechas"].items() if b}

    return {
        "perfil": {**res, "nombre_nivel_global": NOMBRE_NIVEL[g], "adelantados": adelantados,
                   "respuestas": {cid: respuestas.get(cid, "Sin respuesta") for cid in matriz.ids()}},
        "roadmap": roadmap,
        "posteriores_al_objetivo": posteriores,
    }


def _accion(matriz, orden, cid, respuestas, perfil, esfuerzo, proy):
    c = matriz.criterio(cid)
    estado = respuestas.get(cid, "Sin respuesta")
    return {
        "orden": orden,
        "criterio": cid,
        "dimension": dimension_de(cid),
        "texto": c.texto,
        "estado": estado,
        "confirmar_respuesta": estado == "Sin respuesta",
        "exigencia": exigencia(matriz, cid, perfil),
        "respaldo": [f"{r.marco}, {r.referencia}" for r in c.mapeo_normativo],
        "esfuerzo": esfuerzo.get(cid, "Sin estimar"),
        "esfuerzo_sugerido": "Bajo" if estado == "Parcial" else None,
        "nivel_dimension_al_cerrar": proy["niveles"][dimension_de(cid)],
    }
