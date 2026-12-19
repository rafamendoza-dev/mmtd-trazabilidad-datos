import type { Esfuerzo, Importacion, Matriz, Perfil, Resultado, Valor } from "./tipos";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

async function leer<T>(r: Response): Promise<T> {
  if (r.ok) return r.json();
  let mensaje = `Error ${r.status}`;
  try {
    const cuerpo = await r.json();
    mensaje = typeof cuerpo.detail === "string" ? cuerpo.detail : "Los datos enviados no son válidos.";
  } catch { /* respuesta sin JSON */ }
  throw new Error(mensaje);
}

export const obtenerMatriz = () => fetch(`${API}/api/matriz`).then((r) => leer<Matriz>(r));

export const evaluar = (perfil_legal: Perfil, nivel_objetivo: number, respuestas: Record<string, Valor>, esfuerzo: Record<string, Esfuerzo>) =>
  fetch(`${API}/api/evaluaciones`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ perfil_legal, nivel_objetivo, respuestas, esfuerzo }),
  }).then((r) => leer<Resultado>(r));

export const importarArchivo = (archivo: File) => {
  const datos = new FormData();
  datos.append("archivo", archivo);
  return fetch(`${API}/api/importar`, { method: "POST", body: datos }).then((r) => leer<Importacion>(r));
};
