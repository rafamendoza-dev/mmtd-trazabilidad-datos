"use client";
import { useState } from "react";
import type { Matriz, Valor } from "@/lib/tipos";

const NOMBRES = ["", "Inicial", "Gestionado", "Definido", "Medido", "Optimizado"];
const VALORES: Valor[] = ["Sí", "Parcial", "No"];

// A-05: ayuda de conceptos por dimensión. Vive en la interfaz y no en la matriz JSON,
// para no alterar los criterios de la matriz validados en el caso piloto.
const LINAJE = {
  titulo: "¿Qué es el linaje de datos?",
  parrafos: [
    "El linaje de datos es el registro de dónde viene un dato, qué transformaciones sufrió y hacia dónde fue copiado o enviado. Tener linaje es poder dibujar ese recorrido, de preferencia para cada dato personal o sensible.",
    "Ejemplo: el RUT y el teléfono de un cliente se ingresan en el CRM; cada noche se copian al data warehouse; desde ahí se exportan a una planilla Excel para una campaña y se envían a un proveedor externo de cobranza. El linaje registra ese recorrido completo: origen (CRM), transformaciones (copia nocturna, exportación), destinos (data warehouse, planilla, proveedor) y responsables.",
    "Si ocurre una filtración en el proveedor, el linaje permite saber qué datos personales tenía, de dónde salieron y qué otras copias existen.",
  ],
};
const AYUDAS: Record<string, { titulo: string; parrafos: string[] }> = {
  D3: LINAJE,
  D4: {
    titulo: "¿Qué es el linaje de datos y qué tiene que ver con el acceso?",
    parrafos: [
      LINAJE.parrafos[0],
      "En esta dimensión, el linaje sirve para saber de qué dato original proviene una copia, un extracto o una réplica (por ejemplo, un respaldo, una exportación a Excel o una base de pruebas), de modo que la copia reciba al menos la misma protección y los mismos permisos de acceso que el dato original.",
    ],
  },
};

interface Props {
  matriz: Matriz; respuestas: Record<string, Valor>; evidencias: Record<string, string>;
  responder: (id: string, v: Valor) => void; calcular: () => void; calculando: boolean;
}

export default function Cuestionario({ matriz, respuestas, evidencias, responder, calcular, calculando }: Props) {
  const [activa, setActiva] = useState(matriz.dimensiones[0].id);
  const idx = matriz.dimensiones.findIndex((d) => d.id === activa);
  const dim = matriz.dimensiones[idx];
  const anterior = matriz.dimensiones[idx - 1];
  const siguiente = matriz.dimensiones[idx + 1];
  const total = matriz.dimensiones.reduce((s, d) => s + d.criterios.length, 0);
  const respondidas = Object.keys(respuestas).length;
  const completo = respondidas >= total;
  const ayuda = AYUDAS[dim.id];

  // A-01: avanzar o retroceder de dimensión y volver al inicio de la página
  function ir(id: string) {
    setActiva(id);
    window.scrollTo({ top: 0 });
  }

  return (
    <>
      <div className="tabs">
        {matriz.dimensiones.map((d) => {
          const r = d.criterios.filter((c) => respuestas[c.id]).length;
          return (
            <button key={d.id} className={`tab ${d.id === activa ? "activo" : ""}`} onClick={() => ir(d.id)}>
              {d.id} {d.nombre}<span className="cuenta">{r}/{d.criterios.length}</span>
            </button>
          );
        })}
      </div>
      <div className="tarjeta">
        <h2>{dim.id} {dim.nombre} <span className="paso-dim">(dimensión {idx + 1} de {matriz.dimensiones.length})</span></h2>
        <p className="ayuda">{dim.pregunta} Responda «Sí» solo si el criterio se cumple completo y puede acreditarse; un cumplimiento incompleto es «Parcial».</p>
        {ayuda && (
          <details className="glosario">
            <summary>{ayuda.titulo}</summary>
            {ayuda.parrafos.map((t, i) => <p key={i}>{t}</p>)}
          </details>
        )}
        {[2, 3, 4, 5].map((k) => (
          <div key={k}>
            <div className="nivel-sep">Nivel {k} · {NOMBRES[k]}</div>
            {dim.criterios.filter((c) => c.nivel === k).map((c) => (
              <div className="criterio" key={c.id}>
                <div className="id">{c.id}</div>
                <div>
                  <div className="txt">{c.texto}</div>
                  <div className="ref">{c.mapeo_normativo.map((m) => `${m.marco}, ${m.referencia}`).join(" · ")}</div>
                  {evidencias[c.id] && <div className="evid">Evidencia importada: {evidencias[c.id]}</div>}
                </div>
                <div className="resp">
                  {VALORES.map((v) => (
                    <button key={v} className={respuestas[c.id] === v ? v : ""} onClick={() => responder(c.id, v)}>{v}</button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ))}
        <div className="nav-dim">
          {anterior
            ? <button className="boton sec" onClick={() => ir(anterior.id)}>← Anterior: {anterior.id} {anterior.nombre}</button>
            : <span />}
          {siguiente && (
            <button className="boton" onClick={() => ir(siguiente.id)}>Siguiente: {siguiente.id} {siguiente.nombre} →</button>
          )}
        </div>
      </div>
      <div className="fila">
        {/* El cálculo es el botón principal solo en la última dimensión o con todos los criterios respondidos */}
        <button className={`boton ${!siguiente || completo ? "" : "sec"}`} onClick={calcular} disabled={calculando}>Calcular diagnóstico</button>
        <span className="ayuda">{respondidas} de {total} criterios respondidos.{!completo && " Los criterios sin responder se tratan como «No» y el resultado queda como provisional."}</span>
      </div>
    </>
  );
}
