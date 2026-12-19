"""Importador de evidencia estructurada (Nivel B): archivos JSON o YAML que prellenan la evaluación.

Mitigaciones del modelo de amenazas (Tabla 5.4):
- Elevación de privilegios: YAML solo con un cargador derivado de SafeLoader (sin etiquetas que ejecuten código).
- Denegación de servicio: límite de tamaño, rechazo de alias YAML (bomba de expansión), límite de entradas y
  rechazo de estructuras con anidamiento excesivo (que agotarían la pila del intérprete o la CPU).
- Manipulación: validación estricta del esquema y de los criterios contra la matriz cargada, y rechazo de claves
  duplicadas (una segunda clave 'respuestas' reemplazaría en silencio a la primera).
"""
from __future__ import annotations

import json
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .diagnostico import ESFUERZOS, PERFILES
from .matriz import Matriz

TAMANO_MAXIMO = 100 * 1024  # 100 KB: una evaluación completa ocupa unos pocos KB
PROFUNDIDAD_MAXIMA = 10      # el esquema usa 3 niveles; más que esto solo sirve para un ataque
# Versiones del esquema del archivo de evidencia:
# 1.0: matriz de 48 criterios (versiones 1.0 y 1.1 del instrumento). Se sigue aceptando, para reproducir el caso piloto.
# 1.1: matriz 0.4, de 55 criterios (versión 1.2 del instrumento). Es la vigente.
ESQUEMA_VIGENTE = "1.1"


class CargadorSeguro(yaml.SafeLoader):
    """SafeLoader sin conversión implícita a booleanos: en YAML 1.1, 'No' se leería como False."""


CargadorSeguro.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:bool"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


class ErrorImportacion(ValueError):
    """Archivo rechazado; el mensaje se muestra al usuario."""


def _sin_duplicados_json(pares):
    claves = [k for k, _ in pares]
    repetidas = sorted({k for k in claves if claves.count(k) > 1})
    if repetidas:
        raise ErrorImportacion(f"El archivo repite la clave '{repetidas[0]}'.")
    return dict(pares)


def _mapeo_sin_duplicados(cargador, nodo, deep=False):
    vistas = set()
    for nodo_clave, _ in nodo.value:
        clave = cargador.construct_object(nodo_clave, deep=deep)
        if clave in vistas:
            raise ErrorImportacion(f"El archivo repite la clave '{clave}'.")
        vistas.add(clave)
    return yaml.SafeLoader.construct_mapping(cargador, nodo, deep=deep)


CargadorSeguro.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
                               lambda c, n: _mapeo_sin_duplicados(c, n, deep=True))


class RespuestaImportada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    criterio: str = Field(max_length=20)
    valor: Literal["Sí", "Parcial", "No"]
    evidencia: str = Field(default="", max_length=500)


class ArchivoEvidencia(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version_esquema: Literal["1.0", "1.1"]
    organizacion: str = Field(default="", max_length=100)
    perfil_legal: Literal[PERFILES] | None = None  # type: ignore[valid-type]
    respuestas: list[RespuestaImportada] = Field(max_length=500)
    esfuerzo: dict[str, Literal[ESFUERZOS]] = Field(default_factory=dict)  # type: ignore[valid-type]


def _revisar_eventos_yaml(texto: str) -> None:
    """Recorre el YAML antes de construirlo: rechaza alias y corta apenas el anidamiento supera el máximo.

    Cortar temprano importa: el análisis de colecciones muy anidadas crece de forma cuadrática, y un archivo de
    60 KB con 30.000 niveles tomaría minutos de CPU.
    """
    profundidad = 0
    for ev in yaml.parse(texto, Loader=CargadorSeguro):
        if isinstance(ev, yaml.AliasEvent):
            raise ErrorImportacion("El archivo YAML no puede usar alias (&/*).")
        if isinstance(ev, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
            profundidad += 1
            if profundidad > PROFUNDIDAD_MAXIMA:
                raise ErrorImportacion("El archivo tiene demasiados niveles de anidamiento.")
        elif isinstance(ev, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
            profundidad -= 1


def _leer(contenido: bytes, nombre: str) -> object:
    if len(contenido) > TAMANO_MAXIMO:
        raise ErrorImportacion(f"El archivo supera el tamaño máximo de {TAMANO_MAXIMO // 1024} KB.")
    try:
        texto = contenido.decode("utf-8")
    except UnicodeDecodeError:
        raise ErrorImportacion("El archivo debe estar codificado en UTF-8.")
    try:
        if nombre.lower().endswith(".json"):
            try:
                return json.loads(texto, object_pairs_hook=_sin_duplicados_json)
            except json.JSONDecodeError as e:
                raise ErrorImportacion(f"JSON mal formado (línea {e.lineno}).")
        if nombre.lower().endswith((".yaml", ".yml")):
            try:
                _revisar_eventos_yaml(texto)
                return yaml.load(texto, Loader=CargadorSeguro)  # noqa: S506 (deriva de SafeLoader)
            except yaml.YAMLError:
                raise ErrorImportacion("YAML mal formado o con etiquetas no permitidas.")
    except RecursionError:
        raise ErrorImportacion("El archivo tiene demasiados niveles de anidamiento.")
    raise ErrorImportacion("Formato no admitido: use un archivo .json, .yaml o .yml.")

def importar(contenido: bytes, nombre: str, matriz: Matriz) -> dict:
    datos = _leer(contenido, nombre)
    try:
        archivo = ArchivoEvidencia.model_validate(datos)
    except ValidationError as e:
        primero = e.errors()[0]
        ubicacion = ".".join(str(x) for x in primero["loc"])
        raise ErrorImportacion(f"El archivo no cumple el esquema ({ubicacion}): {primero['msg']}.")

    validos = set(matriz.ids())
    vistos: set[str] = set()
    for r in archivo.respuestas:
        if r.criterio not in validos:
            raise ErrorImportacion(f"El criterio {r.criterio} no existe en la matriz {matriz.version}.")
        if r.criterio in vistos:
            raise ErrorImportacion(f"El criterio {r.criterio} está repetido.")
        vistos.add(r.criterio)
    for cid in archivo.esfuerzo:
        if cid not in validos:
            raise ErrorImportacion(f"El esfuerzo declarado para {cid} no corresponde a un criterio de la matriz.")

    faltantes = len(validos) - len(vistos)
    advertencias = [f"{faltantes} criterios quedan sin respuesta y deben completarse en el cuestionario."] if faltantes else []
    if archivo.version_esquema != ESQUEMA_VIGENTE:
        advertencias.append(f"El archivo usa el esquema {archivo.version_esquema}, de la matriz de 48 criterios; "
                            f"el esquema vigente es el {ESQUEMA_VIGENTE}, de la matriz {matriz.version}.")
    return {
        "perfil_legal": archivo.perfil_legal,
        "respuestas": {r.criterio: r.valor for r in archivo.respuestas},
        "evidencias": {r.criterio: r.evidencia for r in archivo.respuestas if r.evidencia},
        "esfuerzo": dict(archivo.esfuerzo),
        "advertencias": advertencias,
    }
