# MMTD · Instrumento de autoevaluación de la trazabilidad de datos

Instrumento del **Modelo de Madurez de Trazabilidad de Datos (MMTD)**: evalúa seis dimensiones en cinco niveles,
calcula la madurez global con la regla del eslabón más débil y entrega un perfil visual y un roadmap de brechas
priorizadas, alineado con las Leyes N° 21.663 y N° 21.719.

Proyecto de título de Ingeniería en Ciberseguridad (Universidad Mayor) · Rafael Mendoza y Alex Rodríguez.

## Componentes

| Carpeta | Contenido |
|---|---|
| `backend/app` | Motor de evaluación y API REST (Python, FastAPI, Pydantic) |
| `backend/data/matriz_mmtd.json` | Matriz de 55 criterios (versión 0.4), editable sin tocar el código |
| `backend/ejemplos` | Archivo de evidencia de ejemplo para el importador (Nivel B) |
| `backend/tests` | Pruebas unitarias y de API (pytest) |
| `frontend` | Interfaz web (Next.js) |
| `pruebas_e2e` | Prueba de extremo a extremo con un navegador (Playwright) |

## Requisitos

| Herramienta | Versión | Notas |
|---|---|---|
| Python | **3.11 a 3.13** (probado con 3.13) | Python 3.15 **no sirve** por ahora: PyYAML y pydantic-core no publican paquetes precompilados para esa versión y pip intenta compilarlos (exige Visual C++ Build Tools y Rust). |
| Node.js | **20.9 o superior** (probado con 26) | Next.js 16 no funciona con versiones anteriores. |

Compruebe las versiones con `python --version` (o `py --list` en Windows) y `node --version`.

> **Ubicación del proyecto (Windows).** Se recomienda trabajar en una ruta corta y fuera de OneDrive, por ejemplo
> `C:\Codigo_mmtd\mmtd`.

## Puesta en marcha

El instrumento son **dos servicios que deben estar corriendo a la vez, cada uno en su propia terminal**:

| Servicio | Carpeta | Dirección |
|---|---|---|
| Motor de evaluación (API) | `backend` | http://127.0.0.1:8000 |
| Interfaz web | `frontend` | **http://127.0.0.1:3000** ← esta es la que se abre en el navegador |

### Terminal 1 · Motor de evaluación (API)

**Windows (PowerShell)**, desde la carpeta `backend`:

```powershell
cd C:\Codigo_mmtd\mmtd\backend
py -3.13 -m venv .venv                                   # crea el entorno con Python 3.13
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Linux / macOS**, desde la carpeta `backend`:

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Importante:

- El comando se ejecuta **desde `backend`** y el módulo es **`app.main:app`** (no `main:app`): `main.py` está dentro
  del paquete `app` y usa importaciones relativas.
- En Windows se llama directamente a `.venv\Scripts\python.exe` para no depender de `Activate.ps1`, que la política
  de ejecución de PowerShell suele bloquear.
- `--reload` reinicia la API al guardar cambios en el código; para la demo o el piloto puede omitirse.
- Al iniciar, la API valida la matriz (`backend/data/matriz_mmtd.json`); si falta el archivo o no cumple las reglas,
  no arranca y el mensaje indica el motivo.

**Comprobación:** abra http://127.0.0.1:8000/api/salud (debe responder `{"estado":"ok", ...}`). La documentación
interactiva de la API está en http://127.0.0.1:8000/docs.

> Abrir http://127.0.0.1:8000/ (la raíz) devuelve **404 Not Found**, y en la consola aparecen líneas
> `"GET / HTTP/1.1" 404` y `"GET /favicon.ico HTTP/1.1" 404`. **Es normal**: la API no tiene página de inicio.
> La interfaz web está en el puerto 3000.

### Terminal 2 · Interfaz web

Deje la Terminal 1 abierta y abra una segunda terminal.

**Windows (PowerShell):** use `npm.cmd` en lugar de `npm` (ver [Solución de problemas](#solución-de-problemas)).

```powershell
cd C:\Codigo_mmtd\mmtd\frontend
npm.cmd install
npm.cmd run dev
```

**Linux / macOS:**

```bash
cd frontend
npm install
npm run dev
```

Cuando la consola muestre `Ready`, abra **http://127.0.0.1:3000** en el navegador.

| Modo | Comandos | Cuándo usarlo |
|---|---|---|
| Desarrollo | `npm.cmd run dev` | Mientras se modifica la interfaz: recarga sola al guardar. |
| Producción | `npm.cmd run build` y luego `npm.cmd run start` | Para la demo, el piloto o la entrega: más rápido y estable. |

La interfaz llama a la API en `http://127.0.0.1:8000`. Si la API corre en otra dirección, defina la variable
`NEXT_PUBLIC_API_URL` **antes** de `npm run build` / `npm run dev` (por ejemplo,
`$env:NEXT_PUBLIC_API_URL="http://127.0.0.1:8001"` en PowerShell) y agregue el origen de la interfaz a
`MMTD_ORIGENES` en la API.

> Por seguridad, ambos servicios escuchan solo en el propio equipo (127.0.0.1) y no guardan las evaluaciones:
> el resultado existe solo en el navegador hasta que el usuario lo descarga. Use `127.0.0.1` y no `localhost`:
> en Windows, `localhost` puede resolverse a IPv6 (`::1`), donde los servicios no escuchan.

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| `pip install` falla en `Building wheel for PyYAML` / `pydantic-core` con `Microsoft Visual C++ 14.0 or greater is required` o `linker link.exe not found` | Versión de Python demasiado nueva (p. ej. 3.15): no hay paquetes precompilados y pip intenta compilarlos. | Cree el entorno con Python 3.13: `py -3.13 -m venv .venv`. Actualizar pip **no** lo soluciona. |
| `py install 3.13` → `The 'install' command is unavailable because this is the legacy py.exe command` | Está instalado el lanzador `py` antiguo, no el nuevo Python Install Manager. | Si `py --list` ya muestra 3.13, use `py -3.13 ...` directamente. Si no, instale Python 3.13 desde python.org. |
| `Error loading ASGI app. Could not import module "main"` | Se ejecutó `uvicorn main:app`. | Ejecute `uvicorn app.main:app` desde la carpeta `backend`. |
| `404 Not Found` al abrir http://127.0.0.1:8000/ | La API no tiene página raíz. | Es normal. Pruebe `/api/salud` o `/docs`; la interfaz está en el puerto 3000. |
| `No se puede cargar el archivo C:\Program Files\nodejs\npm.ps1 porque la ejecución de scripts está deshabilitada` (o lo mismo con `Activate.ps1`) | Política de ejecución de PowerShell. | Use `npm.cmd` en lugar de `npm` y `.venv\Scripts\python.exe` en lugar de activar el entorno. Alternativa solo para la ventana actual: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`. En equipos corporativos, evite cambiar la política de forma permanente. |
| `node` no se reconoce como comando | Node.js no está instalado o no está en el PATH. | Instale la versión LTS desde nodejs.org y vuelva a abrir la terminal. |
| La interfaz carga pero no muestra el cuestionario o da error de conexión | La API no está corriendo, o la interfaz se abrió en un origen no permitido. | Verifique que la Terminal 1 siga abierta y que http://127.0.0.1:8000/api/salud responda. Abra la interfaz en http://127.0.0.1:3000. |
| `FileNotFoundError` con `matriz_mmtd.json` al iniciar la API | Falta `backend/data/matriz_mmtd.json` (p. ej. al copiar el proyecto). | Copie la carpeta `data` completa, o indique otra ruta con la variable `MMTD_MATRIZ`. |
| `ValidationError` al iniciar la API | La matriz no cumple alguna de las cinco reglas (ver [Modificar la matriz](#modificar-la-matriz)). | Corrija el criterio indicado en el mensaje y reinicie la API. |

## Uso

1. **Inicio.** Elija el perfil legal de la organización (ninguno, prestador de servicios esenciales u operador de
   importancia vital) y el nivel objetivo (por defecto, 3). El nivel objetivo no cambia el diagnóstico: solo define
   hasta dónde llega el roadmap. Si ya tiene sus respuestas en un archivo, puede importarlo (opcional).
2. **Cuestionario.** Responda Sí, Parcial o No a cada criterio, dimensión por dimensión, y avance con el botón
   «Siguiente» al final de cada una. Responda «Sí» solo si el criterio se cumple completo y puede acreditarse.
3. **Resultados.** Revise la madurez global, el perfil por dimensión, el mapa de calor y el roadmap por olas. Declare
   el esfuerzo de cada brecha (Bajo, Medio o Alto) para ordenar las acciones dentro de cada ola, y descargue el
   resultado en JSON o guárdelo como PDF con el botón «Imprimir o guardar como PDF».

## Versiones

| Versión | Dónde está | Descripción |
|---|---|---|
| 1.0 | Anexo digital del informe | Versión validada en el caso piloto del 03/12/2026 (sección 11.4 del informe). Se conserva sin cambios para reproducir ese resultado. |
| 1.1 | Anexo digital del informe | Incorpora los ajustes A-01 a A-09 del caso piloto (sección 11.7 del informe). Solo cambia la interfaz: el motor y la API son los mismos de la versión 1.0, y la matriz conserva los 48 criterios y el mapeo normativo validados en el caso piloto. Lo único que cambia en la matriz es su número de versión, de 0.2 a 0.3, para distinguirla de la redacción anterior a la simplificación de 16 criterios, que también decía 0.2. Por eso su huella pasa de `5922169eab9aa70c` (versión 1.0) a `525016597bbd148e`. |
| 1.2 | Anexo digital del informe | Aplica la matriz 0.4, que acoge las observaciones de la revisión académica del informe (secciones 7.3, 7.5 y 11.7). Siete criterios que reunían dos exigencias se dividen en dos (D1-N2-a, D1-N3-a, D1-N3-b, D2-N3-a, D3-N3-b, D4-N3-a y D5-N3-b), por lo que la matriz pasa de 48 a 55 criterios; se reescriben D2-N4-b y D5-N4-b para que tengan una sola exigencia, y D4-N2-a, D4-N2-b y D4-N4-b para vincularlos a las copias del dato y a su linaje. Solo cambian el archivo JSON, las pruebas que contaban 48 criterios, el archivo de ejemplo (esquema 1.1, en sus dos copias), el importador, que acepta el esquema 1.1 y sigue aceptando el 1.0 con una advertencia, y dos textos de la interfaz: el motor no cambia. Las respuestas del caso piloto, adaptadas a la matriz 0.4, entregan el mismo diagnóstico y el mismo roadmap. Huella de la matriz: `33f23cb611c6eccb`. |
| 1.3 | Este repositorio (vigente) | Corrección de seguridad del importador detectada en la revisión del código: rechaza, con un mensaje, los archivos con anidamiento excesivo (antes provocaban un error del servidor y, en YAML, minutos de consumo de CPU) y los que repiten una clave. El PDF que se obtiene con «Imprimir o guardar como PDF» incluye además la fecha, el perfil legal, el nivel objetivo y el aviso de confidencialidad y alcance. La matriz (0.4) y el motor no cambian; se agregan cuatro pruebas. |

Ajustes de la versión 1.1:

- A-01: botones «Anterior» y «Siguiente» al final de cada dimensión del cuestionario; «Calcular diagnóstico» pasa a
  ser el botón principal en la última dimensión o con todos los criterios respondidos.
- A-02: explicación de qué es una ola y cómo leer el roadmap; cada ola muestra la madurez global que se alcanza al cerrarla.
- A-03: explicación del nivel objetivo en la pantalla de inicio y en el indicador de resultados.
- A-04: guía breve de los tres pasos al inicio.
- A-05: definición de linaje de datos, con un ejemplo, en las dimensiones D3 y D4 (en la interfaz, no en la matriz).
- A-06: la importación de evidencia queda plegada y marcada como opcional.
- A-07: explicación de que el esfuerzo solo cambia el orden de las acciones dentro de una ola.
- A-08: más separación visual entre los criterios del cuestionario.
- A-09: botón para imprimir o guardar el resultado como PDF, con el diálogo de impresión del navegador.

## Archivo de evidencia (Nivel B)

Archivo `.yaml`, `.yml` o `.json` de hasta 100 KB. Ejemplo completo en `backend/ejemplos/evidencia_ejemplo.yaml`; la
interfaz ofrece una copia idéntica en `frontend/public/evidencia_ejemplo.yaml` (botón «Descargar archivo de ejemplo»),
y una prueba comprueba que ambas copias sean iguales.

Versiones del esquema: **1.1** (vigente) corresponde a la matriz 0.4, de 55 criterios. El esquema **1.0** (matriz de
48 criterios, versiones 1.0 y 1.1 del instrumento) se sigue aceptando, por ejemplo para reproducir el caso piloto: los
criterios agregados en la matriz 0.4 quedan sin respuesta y el instrumento lo advierte.

```yaml
version_esquema: "1.1"                       # 1.1: matriz 0.4 (55 criterios); se acepta 1.0
organizacion: "Nombre anonimizado"          # opcional
perfil_legal: ninguno                       # opcional: ninguno | PSE | OIV
respuestas:
  - criterio: D1-N2-a
    valor: Sí                               # Sí | Parcial | No
    evidencia: "Inventario de repositorios v3"   # opcional, máx. 500 caracteres
esfuerzo:                                   # opcional
  D4-N2-b: Medio                            # Bajo | Medio | Alto
```

El importador rechaza, con un mensaje, los archivos mal formados, sobredimensionados, con criterios inexistentes o
repetidos, con campos no previstos, con claves duplicadas, con anidamiento excesivo, con alias YAML o con etiquetas que intenten ejecutar código.

## Pruebas

Desde la carpeta `backend`, con el entorno virtual creado:

```powershell
# Windows
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest --cov=app      # 62 pruebas: matriz, motor, diagnóstico, importador y API
```

```bash
# Linux / macOS (entorno activado)
pip install -r requirements-dev.txt
pytest --cov=app
```

Prueba de extremo a extremo (con la API y la interfaz en ejecución), desde la carpeta raíz `mmtd`:

```powershell
# Windows
.\backend\.venv\Scripts\python.exe -m pip install pytest playwright
.\backend\.venv\Scripts\python.exe -m playwright install chromium
.\backend\.venv\Scripts\python.exe -m pytest pruebas_e2e
```

```bash
# Linux / macOS (entorno activado)
pip install pytest playwright && python -m playwright install chromium
pytest pruebas_e2e
```

## Modificar la matriz

Edite `backend/data/matriz_mmtd.json` y reinicie la API. Al iniciar, la API valida cinco reglas y no arranca si
alguna falla: identificadores únicos; criterios en los niveles 2 a 5 de cada dimensión; ningún criterio en el
nivel 1; al menos una referencia normativa por criterio; y toda referencia declara a quién obliga (`obligados`).
Cada resultado registra la versión y la huella (SHA-256) de la matriz con que se calculó.

## Variables de entorno (opcionales)

| Variable | Servicio | Valor por defecto | Uso |
|---|---|---|---|
| `MMTD_MATRIZ` | API | `backend/data/matriz_mmtd.json` | Ruta de la matriz a cargar. |
| `MMTD_ORIGENES` | API | `http://localhost:3000,http://127.0.0.1:3000` | Orígenes permitidos (CORS), separados por coma. |
| `NEXT_PUBLIC_API_URL` | Interfaz | `http://127.0.0.1:8000` | Dirección de la API. Se fija al compilar: defínala antes de `npm run build`. |
