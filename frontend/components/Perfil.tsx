import type { Matriz, Resultado } from "@/lib/tipos";

const COLOR: Record<string, string> = { "Sí": "var(--si)", "Parcial": "var(--parcial)", "No": "var(--no)", "Sin respuesta": "var(--sinresp)" };
const LETRA: Record<string, string> = { "Sí": "S", "Parcial": "P", "No": "N", "Sin respuesta": "–" };

export default function Perfil({ matriz, r }: { matriz: Matriz; r: Resultado }) {
  const p = r.perfil;
  const acciones = r.roadmap.reduce((s, o) => s + o.acciones.length, 0);
  return (
    <>
      {p.provisional && <div className="aviso info">Resultado provisional: hay criterios sin responder, que se trataron como «No».</div>}
      <div className="kpis">
        <div className="kpi global"><div className="t">Madurez global (eslabón más débil)</div><div className="v">Nivel {p.madurez_global} · {p.nombre_nivel_global}</div></div>
        <div className="kpi"><div className="t">Eslabón más débil</div><div className="v">{p.eslabones.join(", ")}</div></div>
        <div className="kpi"><div className="t">Promedio informativo (no compensa)</div><div className="v">{p.promedio.toFixed(2).replace(".", ",")} / 5</div></div>
        <div className="kpi"><div className="t">Hasta el nivel objetivo ({r.evaluacion.nivel_objetivo})</div><div className="v">{acciones} {acciones === 1 ? "acción" : "acciones"} · {r.roadmap.length} {r.roadmap.length === 1 ? "ola" : "olas"}</div></div>
      </div>
      <div className="dos">
        <div className="tarjeta">
          <h2>Nivel por dimensión</h2>
          {matriz.dimensiones.map((d) => (
            <div key={d.id} className={`barra ${p.eslabones.includes(d.id) ? "debil" : ""}`}>
              <span>{d.id} {d.nombre}</span>
              <span className="segs">{[1, 2, 3, 4, 5].map((i) => <span key={i} className={`seg ${i <= p.niveles[d.id] ? "on" : ""}`} />)}</span>
              <span>Nivel {p.niveles[d.id]}</span>
            </div>
          ))}
          <p className="pie">La madurez global es el nivel más bajo entre las dimensiones (en rojo, el eslabón más débil).</p>
        </div>
        <div className="tarjeta">
          <h2>Mapa de calor de criterios</h2>
          <table className="calor">
            <thead><tr><th />{[2, 3, 4, 5].map((k) => <th key={k}>N{k}</th>)}</tr></thead>
            <tbody>
              {matriz.dimensiones.map((d) => (
                <tr key={d.id}>
                  <td className="dim">{d.id}</td>
                  {[2, 3, 4, 5].map((k) => (
                    <td key={k}>
                      <div className={`celda ${k <= p.niveles[d.id] ? "alcanzado" : ""}`}>
                        {d.criterios.filter((c) => c.nivel === k).map((c) => {
                          const v = p.respuestas[c.id];
                          return (
                            <span key={c.id} title={`${c.id}: ${v}`} style={{ background: COLOR[v] }}
                              className={`c ${p.adelantados.includes(c.id) ? "adelantado" : ""}`}>{LETRA[v]}</span>
                          );
                        })}
                      </div>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <div className="leyenda">S = Sí · P = Parcial · N = No · – = sin respuesta. Marco azul: nivel alcanzado. Contorno discontinuo: cumplimiento adelantado (no eleva el nivel).</div>
        </div>
      </div>
    </>
  );
}
