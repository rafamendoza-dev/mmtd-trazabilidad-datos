"""Carga y validación de la matriz de criterios (archivo JSON externalizado)."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MARCOS_LEGALES = {"LPDP", "Ley N° 21.663"}
NIVELES_CON_CRITERIOS = (2, 3, 4, 5)


class Referencia(BaseModel):
    model_config = ConfigDict(extra="forbid")
    marco: str = Field(min_length=2)
    referencia: str = Field(min_length=1)
    # Regla 5: toda referencia declara a quién obliga (lista vacía = referencia técnica o voluntaria)
    obligados: list[Literal["PSE", "OIV", "todos"]]

    @model_validator(mode="after")
    def _solo_leyes_obligan(self):
        if self.marco not in MARCOS_LEGALES and self.obligados:
            raise ValueError(f"{self.marco} no es una norma legal: 'obligados' debe ser una lista vacía")
        return self


class Criterio(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^D\d+-N[2-5]-[a-z]$")
    nivel: int = Field(ge=2, le=5)                          # Regla 3: ningún criterio en el nivel 1
    texto: str = Field(min_length=10)
    mapeo_normativo: list[Referencia] = Field(min_length=1)  # Regla 4: al menos una referencia


class Dimension(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^D\d+$")
    nombre: str
    proposito: str = ""
    pregunta: str = ""
    criterios: list[Criterio]


class Nivel(BaseModel):
    numero: int = Field(ge=1, le=5)
    nombre: str


class Matriz(BaseModel):
    model_config = ConfigDict(extra="forbid")
    modelo: str
    version: str
    niveles: list[Nivel]
    dimensiones: list[Dimension] = Field(min_length=1)

    @model_validator(mode="after")
    def _reglas_de_consistencia(self):
        ids = [c.id for d in self.dimensiones for c in d.criterios]
        repetidos = sorted({i for i in ids if ids.count(i) > 1})
        if repetidos:                                         # Regla 1: identificadores únicos
            raise ValueError(f"Identificadores repetidos: {', '.join(repetidos)}")
        for d in self.dimensiones:
            for c in d.criterios:
                if not c.id.startswith(d.id + "-") or int(c.id.split("-N")[1][0]) != c.nivel:
                    raise ValueError(f"El identificador {c.id} no coincide con su dimensión o nivel")
            faltan = [k for k in NIVELES_CON_CRITERIOS if not any(c.nivel == k for c in d.criterios)]
            if faltan:                                        # Regla 2: criterios en los niveles 2 a 5
                raise ValueError(f"{d.id} no tiene criterios en los niveles {faltan}")
        return self

    # --- accesos de conveniencia para el motor ---
    def criterios(self, dimension: str, nivel: int) -> list[Criterio]:
        return [c for d in self.dimensiones if d.id == dimension for c in d.criterios if c.nivel == nivel]

    def ids(self) -> list[str]:
        return [c.id for d in self.dimensiones for c in d.criterios]

    def criterio(self, cid: str) -> Criterio:
        for d in self.dimensiones:
            for c in d.criterios:
                if c.id == cid:
                    return c
        raise KeyError(cid)


class MatrizCargada(BaseModel):
    matriz: Matriz
    huella: str  # SHA-256 del archivo: permite saber con qué matriz exacta se obtuvo un resultado


def cargar_matriz(ruta: str | Path) -> MatrizCargada:
    datos = Path(ruta).read_bytes()
    matriz = Matriz.model_validate(json.loads(datos))
    return MatrizCargada(matriz=matriz, huella=hashlib.sha256(datos).hexdigest()[:16])


def dimension_de(cid: str) -> str:
    return re.match(r"^(D\d+)-", cid).group(1)
