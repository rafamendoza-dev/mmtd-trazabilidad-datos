import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.matriz import cargar_matriz  # noqa: E402

RUTA = Path(__file__).resolve().parents[1] / "data" / "matriz_mmtd.json"


@pytest.fixture(scope="session")
def matriz():
    return cargar_matriz(RUTA).matriz


@pytest.fixture
def ejemplo():
    """Respuestas de la organización ficticia de las secciones 8.6 y 9.8."""
    S, P, N = "Sí", "Parcial", "No"
    filas = {"D1": [S, S, S, S, S, P, N, N], "D2": [S, S, S, S, S, S, N, N], "D3": [S, S, S, P, N, N, N, N],
             "D4": [S, N, S, S, N, N, N, N], "D5": [S, S, N, P, N, N, N, N], "D6": [S, S, S, S, N, N, N, N]}
    r = {}
    for d, vals in filas.items():
        r.update(dict(zip([f"{d}-N{k}-{x}" for k in (2, 3, 4, 5) for x in "ab"], vals)))
    # Matriz 0.4: criterios que resultan de dividir un criterio en dos (sección 7.5 del informe).
    # En el ejemplo ficticio se cumplen, para que el resultado sea el de las secciones 8.6 y 9.8.
    r.update({c: S for c in ("D1-N2-c", "D1-N3-c", "D1-N3-d", "D2-N3-c", "D3-N3-c", "D4-N3-c", "D5-N3-c")})
    return r


ESFUERZO_EJEMPLO = {"D4-N2-b": "Medio", "D5-N3-a": "Medio", "D5-N3-b": "Bajo", "D3-N3-b": "Alto"}
