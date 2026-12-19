"""Pruebas de la API sin la interfaz (RNF-07) y de rendimiento (RNF-05)."""
import time
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from tests.conftest import ESFUERZO_EJEMPLO

cliente = TestClient(app)


def test_salud_y_huella():
    r = cliente.get("/api/salud").json()
    assert r["estado"] == "ok" and r["version_matriz"] == "0.4" and len(r["huella_matriz"]) == 16


def test_matriz_publica_55_criterios():
    m = cliente.get("/api/matriz").json()
    assert sum(len(d["criterios"]) for d in m["dimensiones"]) == 55


def test_evaluacion_del_ejemplo(ejemplo):
    r = cliente.post("/api/evaluaciones", json={"perfil_legal": "ninguno", "nivel_objetivo": 3,
                                                 "respuestas": ejemplo, "esfuerzo": ESFUERZO_EJEMPLO})
    assert r.status_code == 200
    d = r.json()
    assert d["perfil"]["madurez_global"] == 1 and d["evaluacion"]["version_matriz"] == "0.4"
    assert d["roadmap"][0]["acciones"][0]["criterio"] == "D4-N2-b"
    assert r.headers["cache-control"] == "no-store" and r.headers["x-content-type-options"] == "nosniff"


def test_entradas_invalidas_422():
    base = {"perfil_legal": "ninguno", "respuestas": {}}
    assert cliente.post("/api/evaluaciones", json={**base, "respuestas": {"D1-N2-a": "Tal vez"}}).status_code == 422
    assert cliente.post("/api/evaluaciones", json={**base, "respuestas": {"X-1": "Sí"}}).status_code == 422
    assert cliente.post("/api/evaluaciones", json={**base, "perfil_legal": "otro"}).status_code == 422
    assert cliente.post("/api/evaluaciones", json={**base, "rol": "admin"}).status_code == 422


def test_importar_por_api():
    ruta = Path(__file__).resolve().parents[1] / "ejemplos" / "evidencia_ejemplo.yaml"
    ok = cliente.post("/api/importar", files={"archivo": ("evidencia_ejemplo.yaml", ruta.read_bytes(), "application/x-yaml")})
    assert ok.status_code == 200 and len(ok.json()["respuestas"]) == 55
    malo = cliente.post("/api/importar", files={"archivo": ("x.yaml", b"a: [", "application/x-yaml")})
    assert malo.status_code == 422 and "mal formado" in malo.json()["detail"]


def test_rendimiento_menor_a_2_segundos(ejemplo):
    t = time.perf_counter()
    cliente.post("/api/evaluaciones", json={"perfil_legal": "OIV", "nivel_objetivo": 5, "respuestas": ejemplo})
    assert time.perf_counter() - t < 2
