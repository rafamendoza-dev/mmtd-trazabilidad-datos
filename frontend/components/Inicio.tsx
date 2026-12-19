"use client";
import { useState } from "react";
import { importarArchivo } from "@/lib/api";
import type { Importacion, Perfil } from "@/lib/tipos";

const PERFILES: { v: Perfil; t: string; d: string }[] = [
  { v: "ninguno", t: "Ninguno", d: "No calificada como prestador de servicios esenciales ni como operador de importancia vital" },
  { v: "PSE", t: "Prestador de servicios esenciales", d: "Ley N° 21.663, art. 4°" },
  { v: "OIV", t: "Operador de importancia vital", d: "Calificado por la ANCI (Ley N° 21.663)" },
];
const OBJETIVOS = [
  { v: 2, t: "Nivel 2 · Gestionado" }, { v: 3, t: "Nivel 3 · Definido (recomendado)" },
  { v: 4, t: "Nivel 4 · Medido" }, { v: 5, t: "Nivel 5 · Optimizado" },
];

interface Props {
  perfil: Perfil | null; setPerfil: (p: Perfil) => void;
  objetivo: number; setObjetivo: (n: number) => void;
  alImportar: (i: Importacion) => void; continuar: () => void;
}

export default function Inicio({ perfil, setPerfil, objetivo, setObjetivo, alImportar, continuar }: Props) {
  const [mensaje, setMensaje] = useState<{ tipo: "ok" | "error" | "info"; texto: string } | null>(null);
  const [cargando, setCargando] = useState(false);

  async function subir(e: React.ChangeEvent<HTMLInputElement>) {
    const archivo = e.target.files?.[0];
    e.target.value = "";
    if (!archivo) return;
    setCargando(true);
    try {
      const imp = await importarArchivo(archivo);
      alImportar(imp);
      const n = Object.keys(imp.respuestas).length;
      setMensaje({ tipo: imp.advertencias.length ? "info" : "ok",
        texto: `Se importaron ${n} respuestas desde ${archivo.name}. ${imp.advertencias.join(" ")}` });
    } catch (err) {
      setMensaje({ tipo: "error", texto: `Archivo rechazado: ${(err as Error).message}` });
    } finally {
      setCargando(false);
    }
  }

  return (
    <>
      {/* A-04: guía breve de los pasos de la evaluación */}
      <div className="tarjeta guia">
        <h2>Cómo funciona la autoevaluación</h2>
        <ol>
          <li><b>Inicio:</b> elija el perfil legal de la organización y el nivel de madurez que quiere alcanzar.</li>
          <li><b>Cuestionario:</b> responda los 55 criterios, repartidos en seis dimensiones. Avance con el botón
            «Siguiente» al final de cada dimensión. Responda «Sí» solo si el criterio se cumple completo y puede
            acreditarse.</li>
          <li><b>Resultados:</b> revise su nivel de madurez y el roadmap de acciones; puede descargarlo o guardarlo como PDF.</li>
        </ol>
        <p className="ayuda">Tiempo estimado: unos 45 minutos. El instrumento no guarda ni envía sus respuestas.</p>
      </div>
      <div className="tarjeta">
        <h2>1. Perfil legal de la organización</h2>
        <p className="ayuda">Define qué brechas tienen exigencia legal directa. La Ley N° 19.628 (modificada por la Ley N° 21.719) se considera aplicable siempre.</p>
        <div className="opciones">
          {PERFILES.map((p) => (
            <button key={p.v} className={`opcion ${perfil === p.v ? "sel" : ""}`} onClick={() => setPerfil(p.v)}>
              <b>{p.t}</b><small>{p.d}</small>
            </button>
          ))}
        </div>
      </div>
      {/* A-03: explicación del nivel objetivo */}
      <div className="tarjeta">
        <h2>2. Nivel objetivo: ¿hasta qué nivel quiere llegar?</h2>
        <p className="ayuda">No cambia el diagnóstico de su nivel actual: solo define hasta dónde llega el roadmap de
          acciones que entrega el instrumento. Por ejemplo, con el Nivel 2 verá las acciones para que todas las
          dimensiones lleguen al nivel 2. Si no está seguro, elija el Nivel 3 (recomendado).</p>
        <select value={objetivo} onChange={(e) => setObjetivo(Number(e.target.value))} style={{ fontSize: 14, padding: 6 }}>
          {OBJETIVOS.map((o) => <option key={o.v} value={o.v}>{o.t}</option>)}
        </select>
      </div>
      {/* A-06: la importación queda plegada y marcada como opcional */}
      <details className="tarjeta opcional">
        <summary>¿Ya tiene sus respuestas en un archivo? Importarlas (opcional)</summary>
        <p className="ayuda">Si es su primera evaluación, omita este paso y continúe al cuestionario. Un archivo JSON o
          YAML con respuestas y evidencia prellena el cuestionario (Nivel B). Tamaño máximo: 100 KB.{" "}
          <a href="/evidencia_ejemplo.yaml" download>Descargar archivo de ejemplo</a>.</p>
        <label className="boton sec" style={{ display: "inline-block" }}>
          {cargando ? "Importando…" : "Seleccionar archivo…"}
          <input type="file" accept=".json,.yaml,.yml" onChange={subir} disabled={cargando} hidden />
        </label>
      </details>
      {mensaje && <div className={`aviso ${mensaje.tipo}`}>{mensaje.texto}</div>}
      <button className="boton" disabled={!perfil} onClick={continuar}>Continuar al cuestionario →</button>
      {!perfil && <span className="ayuda" style={{ marginLeft: 12 }}>Seleccione el perfil legal para continuar.</span>}
    </>
  );
}
