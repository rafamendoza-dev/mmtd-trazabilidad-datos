"""Casos de prueba del mecanismo de diagnóstico (Tabla 9.10)."""
import pytest

from app.diagnostico import diagnosticar, exigencia
from tests.conftest import ESFUERZO_EJEMPLO
from tests.test_motor import con_niveles, todo


def ids(ola):
    return [a["criterio"] for a in ola["acciones"]]


def test_cd01_primera_ola_es_el_eslabon(matriz, ejemplo):
    out = diagnosticar(matriz, ejemplo, "ninguno", 3, ESFUERZO_EJEMPLO)
    assert out["roadmap"][0]["prioridad"] == "Crítica" and ids(out["roadmap"][0]) == ["D4-N2-b"]


def test_cd02_adelantado(matriz, ejemplo):
    out = diagnosticar(matriz, ejemplo, "ninguno", 3, ESFUERZO_EJEMPLO)
    assert out["perfil"]["adelantados"] == ["D4-N3-a", "D4-N3-b", "D4-N3-c"]
    assert out["roadmap"][0]["acciones"][0]["nivel_dimension_al_cerrar"] == 3


def test_cd03_exigencia_segun_perfil(matriz):
    assert [exigencia(matriz, "D6-N2-a", p) for p in ("ninguno", "PSE", "OIV")] == ["Buena práctica", "Buena práctica", "Legal directa"]
    assert exigencia(matriz, "D5-N3-b", "ninguno") == "Legal directa"
    conteo = [sum(exigencia(matriz, c, p) == "Legal directa" for c in matriz.ids()) for p in ("ninguno", "PSE", "OIV")]
    assert conteo == [17, 21, 24]


def test_cd04_legal_antes_que_buena_practica(matriz):
    orden = ids(diagnosticar(matriz, con_niveles(matriz, {"D3": 2, "D5": 2}), "ninguno", 3,
                             {"D3-N3-b": "Bajo", "D5-N3-a": "Alto"})["roadmap"][0])
    assert orden.index("D5-N3-a") < orden.index("D3-N3-b")


def test_cd05_orden_por_esfuerzo(matriz):
    r = con_niveles(matriz, {"D5": 2})
    assert ids(diagnosticar(matriz, r, "ninguno", 3, {"D5-N3-a": "Alto", "D5-N3-b": "Bajo"})["roadmap"][0]) == ["D5-N3-b", "D5-N3-a", "D5-N3-c"]
    assert ids(diagnosticar(matriz, r, "ninguno", 3, {"D5-N3-b": "Alto"})["roadmap"][0]) == ["D5-N3-b", "D5-N3-a", "D5-N3-c"]


def test_cd06_parcial_antes_que_no(matriz):
    r = con_niveles(matriz, {"D5": 2}); r["D5-N3-b"] = "Parcial"
    assert ids(diagnosticar(matriz, r, "ninguno", 3, {"D5-N3-a": "Medio", "D5-N3-b": "Medio", "D5-N3-c": "Medio"})["roadmap"][0]) == ["D5-N3-b", "D5-N3-a", "D5-N3-c"]


def test_cd07_desempate_y_determinismo(matriz):
    r = con_niveles(matriz, {"D2": 2, "D4": 2})
    a, b = diagnosticar(matriz, r), diagnosticar(matriz, r)
    assert a == b
    legales = [c for c in ids(a["roadmap"][0]) if exigencia(matriz, c, "ninguno") == "Legal directa"]
    assert legales == sorted(legales)


def test_cd08_olas_vacias(matriz):
    r = todo(matriz, "Sí"); r["D4-N2-a"] = "No"
    out = diagnosticar(matriz, r)
    assert len(out["roadmap"]) == 1 and out["roadmap"][0]["proyeccion"]["madurez_global"] == 5


def test_cd09_objetivo_alcanzado(matriz):
    out = diagnosticar(matriz, con_niveles(matriz, {d: 3 for d in ("D1", "D2", "D3", "D4", "D5", "D6")}))
    assert [o["prioridad"] for o in out["roadmap"]] == ["Mejora continua"]


def test_cd10_madurez_maxima(matriz):
    assert diagnosticar(matriz, todo(matriz, "Sí"), "OIV")["roadmap"] == []


def test_cd11_sin_respuesta(matriz):
    r = con_niveles(matriz, {"D5": 2}); del r["D5-N3-a"]; r["D5-N3-b"] = "Parcial"; r["D5-N3-c"] = "Sí"
    out = diagnosticar(matriz, r)
    assert out["perfil"]["provisional"] and [a["estado"] for a in out["roadmap"][0]["acciones"]] == ["Parcial", "Sin respuesta"]
    assert out["roadmap"][0]["acciones"][1]["confirmar_respuesta"] is True


@pytest.mark.parametrize("objetivo", [2, 3, 4, 5])
def test_cd12_cierre_de_olas(matriz, objetivo):
    out = diagnosticar(matriz, todo(matriz, "No"), "PSE", objetivo)
    assert [o["nivel_global_que_desbloquea"] for o in out["roadmap"]] == list(range(2, objetivo + 1))


def test_cd13_ejemplo_completo(matriz, ejemplo):
    out = diagnosticar(matriz, ejemplo, "ninguno", 3, ESFUERZO_EJEMPLO)
    assert [ids(o) for o in out["roadmap"]] == [["D4-N2-b"], ["D5-N3-b", "D5-N3-a", "D3-N3-b"]]
    assert [o["proyeccion"]["promedio"] for o in out["roadmap"]] == [2.83, 3.17]
    assert sum(len(v) for v in out["posteriores_al_objetivo"].values()) == 11


@pytest.mark.parametrize("perfil,obj,esf", [("otro", 3, {}), ("ninguno", 1, {}), ("ninguno", 3, {"D1-N2-a": "Enorme"})])
def test_cd14_entradas_invalidas(matriz, perfil, obj, esf):
    with pytest.raises(ValueError):
        diagnosticar(matriz, todo(matriz, "No"), perfil, obj, esf)
