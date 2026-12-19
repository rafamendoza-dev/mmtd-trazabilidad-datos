"""Casos de prueba de la lógica de evaluación (Tabla 8.2)."""
import pytest

from app.motor import evaluar

DIMS = ["D1", "D2", "D3", "D4", "D5", "D6"]


def todo(matriz, valor):
    return {cid: valor for cid in matriz.ids()}


def con_niveles(matriz, niveles):
    return {c.id: ("Sí" if c.nivel <= niveles.get(d.id, 5) else "No") for d in matriz.dimensiones for c in d.criterios}


def test_cp01_cumplimiento_total(matriz):
    r = evaluar(matriz, todo(matriz, "Sí"))
    assert set(r["niveles"].values()) == {5} and r["madurez_global"] == 5 and not any(r["brechas"].values())


def test_cp02_incumplimiento_total(matriz):
    r = evaluar(matriz, todo(matriz, "No"))
    assert set(r["niveles"].values()) == {1} and r["madurez_global"] == 1
    assert all(len(b) == len(matriz.criterios(d, 2)) and all("-N2-" in c for c in b) for d, b in r["brechas"].items())


def test_cp03_parcial_no_cuenta(matriz):
    resp = todo(matriz, "Sí"); resp["D2-N2-a"] = "Parcial"
    r = evaluar(matriz, resp)
    assert r["niveles"]["D2"] == 1 and r["madurez_global"] == 1


def test_cp04_cumplimiento_adelantado(matriz):
    resp = todo(matriz, "Sí"); resp["D3-N2-a"] = resp["D3-N2-b"] = "No"
    r = evaluar(matriz, resp)
    assert r["niveles"]["D3"] == 1 and r["brechas"]["D3"] == ["D3-N2-a", "D3-N2-b"]


def test_cp05_no_compensacion(matriz):
    r = evaluar(matriz, con_niveles(matriz, {"D4": 1}))
    assert r["madurez_global"] == 1 and r["promedio"] == 4.33


def test_cp06_empate_en_el_minimo(matriz):
    r = evaluar(matriz, con_niveles(matriz, {"D1": 2, "D5": 2, "D2": 4, "D3": 4, "D4": 4, "D6": 4}))
    assert r["madurez_global"] == 2 and r["eslabones"] == ["D1", "D5"]


def test_cp07_nivel_maximo(matriz):
    r = evaluar(matriz, con_niveles(matriz, {"D1": 3}))
    assert r["niveles"]["D2"] == 5 and r["brechas"]["D2"] == []


def test_cp09_valor_invalido(matriz):
    with pytest.raises(ValueError):
        evaluar(matriz, {"D1-N2-a": "Tal vez"})


def test_cp10_sin_respuesta_provisional(matriz):
    resp = todo(matriz, "Sí"); del resp["D1-N2-a"]
    r = evaluar(matriz, resp)
    assert r["niveles"]["D1"] == 1 and r["provisional"] is True


def test_cp11_determinismo(matriz, ejemplo):
    assert evaluar(matriz, ejemplo) == evaluar(matriz, ejemplo)


def test_ejemplo_seccion_8_6(matriz, ejemplo):
    r = evaluar(matriz, ejemplo)
    assert r["niveles"] == {"D1": 3, "D2": 4, "D3": 2, "D4": 1, "D5": 2, "D6": 3}
    assert r["madurez_global"] == 1 and r["promedio"] == 2.5 and r["eslabones"] == ["D4"]
