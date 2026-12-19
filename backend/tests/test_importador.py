"""Importador de evidencia (RF-10) y su seguridad (Tabla 5.1, 'Seguridad del importador'; Tabla 5.4)."""
import json
from pathlib import Path

import pytest

from app.importador import TAMANO_MAXIMO, ErrorImportacion, importar

EJEMPLO = (Path(__file__).resolve().parents[1] / "ejemplos" / "evidencia_ejemplo.yaml").read_bytes()


def test_yaml_valido_prellena(matriz, ejemplo):
    out = importar(EJEMPLO, "evidencia.yaml", matriz)
    assert out["respuestas"] == ejemplo            # "No" se lee como texto, no como booleano
    assert out["perfil_legal"] == "ninguno" and out["esfuerzo"]["D3-N3-b"] == "Alto"
    assert out["advertencias"] == [] and "D4-N2-b" in out["evidencias"]


def test_json_valido_parcial_advierte(matriz):
    doc = {"version_esquema": "1.0", "respuestas": [{"criterio": "D1-N2-a", "valor": "Sí"}]}
    out = importar(json.dumps(doc).encode(), "e.json", matriz)
    assert out["respuestas"] == {"D1-N2-a": "Sí"} and "54 criterios" in out["advertencias"][0]


@pytest.mark.parametrize("nombre,contenido,mensaje", [
    ("x.yaml", b"respuestas: [\n  - criterio: D1-N2-a\n", "mal formado"),
    ("x.json", b'{"version_esquema": "1.0", "respuestas": [', "mal formado"),
    ("x.yaml", b'version_esquema: "1.0"\nrespuestas:\n  - criterio: D9-N2-a\n    valor: S\xc3\xad\n', "no existe"),
    ("x.yaml", b'version_esquema: "1.0"\nrespuestas:\n  - criterio: D1-N2-a\n    valor: Tal vez\n', "esquema"),
    ("x.yaml", b'version_esquema: "1.0"\nrespuestas:\n  - {criterio: D1-N2-a, valor: No}\n  - {criterio: D1-N2-a, valor: No}\n', "repetido"),
    ("x.yaml", b'version_esquema: "1.0"\nrespuestas: []\nadmin: true\n', "esquema"),
    ("x.txt", b"cualquier cosa", "Formato no admitido"),
])
def test_archivos_invalidos_se_rechazan(matriz, nombre, contenido, mensaje):
    with pytest.raises(ErrorImportacion, match=mensaje):
        importar(contenido, nombre, matriz)


def test_seguridad_yaml_con_ejecucion_de_codigo(matriz, tmp_path):
    marca = tmp_path / "pwned"
    carga = f'version_esquema: "1.0"\nrespuestas: !!python/object/apply:os.system ["touch {marca}"]\n'.encode()
    with pytest.raises(ErrorImportacion):
        importar(carga, "ataque.yaml", matriz)
    assert not marca.exists()                      # el código no se ejecutó


def test_seguridad_archivo_sobredimensionado(matriz):
    with pytest.raises(ErrorImportacion, match="tamaño máximo"):
        importar(b"#" * (TAMANO_MAXIMO + 1), "grande.yaml", matriz)


def test_seguridad_bomba_de_alias(matriz):
    bomba = b'a: &a ["x","x","x","x","x","x","x","x","x"]\nb: &b [*a,*a,*a,*a,*a,*a,*a,*a,*a]\nc: &c [*b,*b,*b,*b,*b,*b,*b,*b,*b]\n'
    with pytest.raises(ErrorImportacion, match="alias"):
        importar(bomba, "bomba.yaml", matriz)


def test_esquema_vigente_y_compatibilidad(matriz):
    vigente = importar(EJEMPLO, "ejemplo.yaml", matriz)
    assert len(vigente["respuestas"]) == 55 and vigente["advertencias"] == []
    antiguo = json.dumps({"version_esquema": "1.0", "respuestas": [{"criterio": "D1-N2-a", "valor": "Sí"}]}).encode()
    out = importar(antiguo, "antiguo.json", matriz)
    assert "esquema 1.0" in out["advertencias"][-1]
    futuro = json.dumps({"version_esquema": "2.0", "respuestas": []}).encode()
    with pytest.raises(ErrorImportacion):
        importar(futuro, "futuro.json", matriz)


def test_ejemplo_descargable_igual_al_del_backend():
    """La interfaz ofrece el ejemplo desde frontend/public: debe ser la misma copia que usan las pruebas."""
    publico = Path(__file__).resolve().parents[2] / "frontend" / "public" / "evidencia_ejemplo.yaml"
    assert publico.read_bytes() == EJEMPLO


@pytest.mark.parametrize("nombre,contenido", [
    ("profundo.json", b"[" * 30000 + b"]" * 30000),
    ("profundo.yaml", b"[" * 30000 + b"]" * 30000),
], ids=["json", "yaml"])
def test_seguridad_anidamiento_excesivo(matriz, nombre, contenido):
    with pytest.raises(ErrorImportacion, match="anidamiento"):
        importar(contenido, nombre, matriz)


@pytest.mark.parametrize("nombre,contenido", [
    ("dup.yaml", b'version_esquema: "1.1"\nrespuestas: []\nrespuestas: []\n'),
    ("dup.json", b'{"version_esquema": "1.1", "respuestas": [], "respuestas": []}'),
], ids=["yaml", "json"])
def test_claves_duplicadas_se_rechazan(matriz, nombre, contenido):
    with pytest.raises(ErrorImportacion, match="repite la clave"):
        importar(contenido, nombre, matriz)
