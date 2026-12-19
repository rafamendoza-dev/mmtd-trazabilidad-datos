"use client";
import { useEffect, useState } from "react";
import Cuestionario from "@/components/Cuestionario";
import Inicio from "@/components/Inicio";
import Perfil from "@/components/Perfil";
import Roadmap from "@/components/Roadmap";
import { evaluar, obtenerMatriz } from "@/lib/api";
import { VERSION_INSTRUMENTO } from "@/lib/version";
import type { Esfuerzo, Importacion, Matriz, Perfil as TPerfil, Resultado, Valor } from "@/lib/tipos";

type Paso = "inicio" | "cuestionario" | "resultados";

const PERFIL_TEXTO: Record<string, string> = {
  ninguno: "no calificada por la Ley N° 21.663",
  PSE: "prestador de servicios esenciales",
  OIV: "operador de importancia vital",
};

export default function Pagina() {
  // Todo el estado vive en memoria del navegador: nada se guarda ni se envía a terceros (Tabla 5.4).
  const [matriz, setMatriz] = useState<Matriz | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [paso, setPaso] = useState<Paso>("inicio");
  const [perfil, setPerfil] = useState<TPerfil | null>(null);
  const [objetivo, setObjetivo] = useState(3);
  const [respuestas, setRespuestas] = useState<Record<string, Valor>>({});
  const [evidencias, setEvidencias] = useState<Record<string, string>>({});
  const [esfuerzo, setEsfuerzo] = useState<Record<string, Esfuerzo>>({});
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [calculando, setCalculando] = useState(false);

  useEffect(() => {
    obtenerMatriz().then(setMatriz).catch(() => setError("No fue posible conectar con el motor de evaluación. Verifique que la API esté en ejecución."));
  }, []);

  async function calcular(esf = esfuerzo) {
    if (!perfil) return;
    setCalculando(true); setError(null);
    try {
      setResultado(await evaluar(perfil, objetivo, respuestas, esf));
      setPaso("resultados");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setCalculando(false);
    }
  }

  function alImportar(i: Importacion) {
    setRespuestas(i.respuestas); setEvidencias(i.evidencias); setEsfuerzo(i.esfuerzo);
    if (i.perfil_legal) setPerfil(i.perfil_legal);
  }

  function cambiarEsfuerzo(id: string, e: Esfuerzo) {
    const nuevo = { ...esfuerzo };
    if (e === "Sin estimar") delete nuevo[id]; else nuevo[id] = e;
    setEsfuerzo(nuevo);
    calcular(nuevo);
  }

  function descargar() {
    if (!resultado) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(resultado, null, 2)], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url; a.download = `diagnostico_mmtd_${resultado.evaluacion.fecha.slice(0, 10)}.json`; a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <>
      <header className="cabecera">
        <h1>MMTD · Autoevaluación de la trazabilidad de datos</h1>
        <p>Modelo de Madurez de Trazabilidad de Datos alineado con las Leyes N° 21.663 y N° 21.719 · instrumento versión {VERSION_INSTRUMENTO}{matriz && ` · matriz versión ${matriz.version}`}</p>
      </header>
      <main className="contenedor">
        <nav className="pasos">
          <button className={`paso ${paso === "inicio" ? "activo" : ""}`} onClick={() => setPaso("inicio")}>1 · Inicio</button>
          <button className={`paso ${paso === "cuestionario" ? "activo" : ""}`} disabled={!perfil || !matriz} onClick={() => setPaso("cuestionario")}>2 · Cuestionario</button>
          <button className={`paso ${paso === "resultados" ? "activo" : ""}`} disabled={!resultado} onClick={() => setPaso("resultados")}>3 · Resultados</button>
        </nav>
        {error && <div className="aviso error">{error}</div>}
        {!matriz && !error && <p>Cargando la matriz de criterios…</p>}
        {matriz && paso === "inicio" && (
          <Inicio perfil={perfil} setPerfil={setPerfil} objetivo={objetivo} setObjetivo={setObjetivo}
            alImportar={alImportar} continuar={() => setPaso("cuestionario")} />
        )}
        {matriz && paso === "cuestionario" && (
          <Cuestionario matriz={matriz} respuestas={respuestas} evidencias={evidencias}
            responder={(id, v) => setRespuestas({ ...respuestas, [id]: v })} calcular={() => calcular()} calculando={calculando} />
        )}
        {matriz && paso === "resultados" && resultado && (
          <>
            {/* Solo en el PDF o la impresión: datos de la evaluación y alcance del diagnóstico */}
            <div className="solo-impresion">
              <p><b>Fecha:</b> {resultado.evaluacion.fecha.slice(0, 10)} · <b>Perfil legal:</b> {PERFIL_TEXTO[resultado.evaluacion.perfil_legal]} · <b>Nivel objetivo:</b> {resultado.evaluacion.nivel_objetivo}{resultado.evaluacion.provisional && " · Evaluación provisional: hay criterios sin responder"}</p>
              <p className="aviso-impresion">Documento confidencial: revela brechas de seguridad de la organización. Diagnóstico técnico interno basado en respuestas autodeclaradas; no constituye una certificación ni reemplaza la fiscalización de la ANCI o de la Agencia de Protección de Datos Personales.</p>
            </div>
            <Perfil matriz={matriz} r={resultado} />
            <Roadmap matriz={matriz} r={resultado} cambiarEsfuerzo={cambiarEsfuerzo} />
            <div className="fila">
              <button className="boton sec" onClick={descargar}>Descargar resultado (JSON)</button>
              {/* A-09: exportación a PDF con el diálogo de impresión del navegador (sin librerías nuevas) */}
              <button className="boton sec" onClick={() => window.print()}>Imprimir o guardar como PDF</button>
              <span className="pie">Evaluación del {resultado.evaluacion.fecha.slice(0, 10)} · matriz {resultado.evaluacion.version_matriz} (huella {resultado.evaluacion.huella_matriz})</span>
            </div>
          </>
        )}
      </main>
    </>
  );
}
