import type { Esfuerzo, Matriz, Resultado } from "@/lib/tipos";

const ESTILO: Record<string, [string, string]> = {
  "Crítica": ["var(--critica)", "#fbf0ee"], "Alta": ["var(--alta)", "#fdf4e3"],
  "Media": ["#4a6f8a", "#eef3f7"], "Mejora continua": ["var(--primario)", "var(--primario-claro)"],
};
const ESFUERZOS: Esfuerzo[] = ["Sin estimar", "Bajo", "Medio", "Alto"];

interface Props { matriz: Matriz; r: Resultado; cambiarEsfuerzo: (id: string, e: Esfuerzo) => void }

export default function Roadmap({ matriz, r, cambiarEsfuerzo }: Props) {
  const nombre = (id: string) => matriz.dimensiones.find((d) => d.id === id)?.nombre ?? id;
  if (!r.roadmap.length) return <div className="tarjeta"><h2>Roadmap</h2><p>La organización alcanzó el nivel máximo: no hay brechas pendientes.</p></div>;
  const posteriores = Object.values(r.posteriores_al_objetivo).flat();
  const g = r.perfil.madurez_global;
  return (
    <div className="tarjeta">
      <h2>Roadmap de brechas priorizadas</h2>
      {/* A-02: cómo leer el roadmap y qué es una ola */}
      <div className="ola-ayuda">
        <b>¿Cómo leer el roadmap?</b>
        <ul>
          <li>Las acciones se agrupan en <b>olas</b>. Cada ola reúne lo que falta para que la madurez global suba un
            nivel: la ola 1 lleva a la organización del nivel {g} al nivel {g + 1}.</li>
          <li>Empiece por la ola 1. Como la madurez global es el nivel de la dimensión más débil, no sube hasta cerrar
            todas las acciones de la ola.</li>
          <li>Dentro de una ola van primero las acciones de exigencia legal directa, que exponen a sanciones; después,
            las de buena práctica.</li>
        </ul>
      </div>
      {/* A-07: qué hace el esfuerzo declarado */}
      <p className="ayuda">Orden dentro de cada ola: exigencia legal directa antes que buena práctica; menor esfuerzo
        declarado; Parcial antes que No; identificador. <b>El esfuerzo no agrega ni quita acciones:</b> solo cambia su
        orden dentro de una ola, entre acciones del mismo tipo de exigencia. Al declararlo, el orden se recalcula.</p>
      {r.roadmap.map((o) => {
        const [c1, c2] = ESTILO[o.prioridad] ?? ESTILO["Media"];
        return (
          <div className="ola" key={o.ola}>
            <div className="ola-cab" style={{ background: c2 }}>
              <span className="insignia" style={{ background: c1 }}>Ola {o.ola} · {o.prioridad}</span>
              <b>Para alcanzar madurez global Nivel {o.nivel_global_que_desbloquea} ({o.acciones.length} {o.acciones.length === 1 ? "acción" : "acciones"})</b>
              <span className="proy">Al cerrar esta ola: madurez global {o.proyeccion.madurez_global} · promedio {o.proyeccion.promedio.toFixed(2).replace(".", ",")}</span>
            </div>
            {o.acciones.map((a) => (
              <div className="accion" key={a.criterio}>
                <div className="num">{a.orden}</div>
                <div>
                  <div className="tit">{a.criterio} · {a.dimension} {nombre(a.dimension)}</div>
                  <div className="txt">{a.texto}</div>
                  <div className="resp-n">Respaldo: {a.respaldo.join(" · ")}</div>
                  {a.confirmar_respuesta && <div className="aviso info" style={{ margin: "6px 0 0" }}>Criterio sin respuesta: confirme si es una brecha real.</div>}
                </div>
                <div className="etiquetas">
                  <span className={`etq ${a.exigencia === "Legal directa" ? "legal" : ""}`}>{a.exigencia}</span>
                  <span className="etq">Estado: {a.estado}</span>
                  <label>Esfuerzo:{" "}
                    <select value={a.esfuerzo} onChange={(e) => cambiarEsfuerzo(a.criterio, e.target.value as Esfuerzo)}>
                      {ESFUERZOS.map((x) => <option key={x} value={x}>{x}{x === a.esfuerzo_sugerido && a.esfuerzo === "Sin estimar" ? " (sugerido)" : ""}</option>)}
                    </select>
                  </label>
                  <span className="etq">{a.dimension}: Nivel {r.perfil.niveles[a.dimension]} → {a.nivel_dimension_al_cerrar}</span>
                </div>
              </div>
            ))}
          </div>
        );
      })}
      {posteriores.length > 0 && (
        <p className="pie">Próximos pasos tras el objetivo (sin prioridad, {posteriores.length} criterios): {posteriores.join(", ")}.</p>
      )}
    </div>
  );
}
