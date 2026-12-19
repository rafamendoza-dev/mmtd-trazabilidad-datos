"""API REST del instrumento MMTD (FastAPI)."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .diagnostico import ESFUERZOS, PERFILES, diagnosticar
from .importador import TAMANO_MAXIMO, ErrorImportacion, importar
from .matriz import cargar_matriz

RUTA_MATRIZ = os.getenv("MMTD_MATRIZ", str(Path(__file__).resolve().parent.parent / "data" / "matriz_mmtd.json"))
ORIGENES = os.getenv("MMTD_ORIGENES", "http://localhost:3000,http://127.0.0.1:3000").split(",")

# La matriz se valida al iniciar: si no cumple las cinco reglas, la API no arranca.
CARGA = cargar_matriz(RUTA_MATRIZ)
MATRIZ = CARGA.matriz

app = FastAPI(title="MMTD – Instrumento de autoevaluación", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=ORIGENES, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.middleware("http")
async def cabeceras_seguridad(request: Request, call_next):
    respuesta = await call_next(request)
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Cache-Control"] = "no-store"  # los resultados revelan brechas: no se guardan en caché
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    return respuesta


class SolicitudEvaluacion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    perfil_legal: Literal[PERFILES]  # type: ignore[valid-type]
    nivel_objetivo: int = Field(default=3, ge=2, le=5)
    respuestas: dict[str, Literal["Sí", "Parcial", "No"]]
    esfuerzo: dict[str, Literal[ESFUERZOS]] = Field(default_factory=dict)  # type: ignore[valid-type]

    @field_validator("respuestas", "esfuerzo")
    @classmethod
    def _criterios_existentes(cls, v: dict):
        desconocidos = sorted(set(v) - set(MATRIZ.ids()))
        if desconocidos:
            raise ValueError(f"Criterios inexistentes en la matriz: {', '.join(desconocidos[:5])}")
        return v


@app.get("/api/salud")
def salud():
    return {"estado": "ok", "version_matriz": MATRIZ.version, "huella_matriz": CARGA.huella}


@app.get("/api/matriz")
def obtener_matriz():
    return MATRIZ.model_dump()


@app.post("/api/evaluaciones")
def evaluar_organizacion(s: SolicitudEvaluacion):
    diag = diagnosticar(MATRIZ, s.respuestas, s.perfil_legal, s.nivel_objetivo, s.esfuerzo)
    return {
        "evaluacion": {
            "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "version_matriz": MATRIZ.version,
            "huella_matriz": CARGA.huella,
            "perfil_legal": s.perfil_legal,
            "nivel_objetivo": s.nivel_objetivo,
            "provisional": diag["perfil"]["provisional"],
        },
        **diag,
    }


@app.post("/api/importar")
async def importar_evidencia(archivo: UploadFile = File(...)):
    contenido = await archivo.read(TAMANO_MAXIMO + 1)
    try:
        return importar(contenido, archivo.filename or "", MATRIZ)
    except ErrorImportacion as e:
        raise HTTPException(status_code=422, detail=str(e))
