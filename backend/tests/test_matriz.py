"""Validación de la matriz al cargarla (sección 7.8): las cinco reglas."""
import copy
import json

import pytest
from pydantic import ValidationError

from app.matriz import Matriz
from tests.conftest import RUTA

BASE = json.loads(RUTA.read_text(encoding="utf-8"))


def alterar(fn):
    m = copy.deepcopy(BASE)
    fn(m)
    return m


def test_matriz_oficial_valida(matriz):
    assert matriz.version == "0.4"
    assert len(matriz.ids()) == 55
    assert all(2 <= len(matriz.criterios(d.id, k)) <= 4 for d in matriz.dimensiones for k in (2, 3, 4, 5))


@pytest.mark.parametrize("descripcion,cambio", [
    ("regla 1: identificador repetido", lambda m: m["dimensiones"][0]["criterios"][1].update(id="D1-N2-a")),
    ("regla 2: nivel sin criterios (CP-08)", lambda m: m["dimensiones"][0].update(
        criterios=[c for c in m["dimensiones"][0]["criterios"] if c["nivel"] != 4])),
    ("regla 3: criterio en el nivel 1", lambda m: m["dimensiones"][0]["criterios"][0].update(nivel=1)),
    ("regla 4: criterio sin mapeo", lambda m: m["dimensiones"][0]["criterios"][0].update(mapeo_normativo=[])),
    ("regla 5: referencia sin 'obligados'", lambda m: m["dimensiones"][0]["criterios"][0]["mapeo_normativo"][0].pop("obligados")),
    ("regla 5: estándar marcado como obligatorio", lambda m: m["dimensiones"][0]["criterios"][0]["mapeo_normativo"][0].update(obligados=["todos"])),
    ("campo desconocido", lambda m: m.update(extra=True)),
])
def test_matriz_invalida_se_rechaza(descripcion, cambio):
    with pytest.raises(ValidationError):
        Matriz.model_validate(alterar(cambio))
