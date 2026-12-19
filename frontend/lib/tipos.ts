export type Valor = "Sí" | "Parcial" | "No";
export type Perfil = "ninguno" | "PSE" | "OIV";
export type Esfuerzo = "Bajo" | "Medio" | "Alto" | "Sin estimar";

export interface Referencia { marco: string; referencia: string; obligados: string[] }
export interface Criterio { id: string; nivel: number; texto: string; mapeo_normativo: Referencia[] }
export interface Dimension { id: string; nombre: string; proposito: string; pregunta: string; criterios: Criterio[] }
export interface Matriz { modelo: string; version: string; niveles: { numero: number; nombre: string }[]; dimensiones: Dimension[] }

export interface Accion {
  orden: number; criterio: string; dimension: string; texto: string; estado: string;
  confirmar_respuesta: boolean; exigencia: "Legal directa" | "Buena práctica"; respaldo: string[];
  esfuerzo: Esfuerzo; esfuerzo_sugerido: Esfuerzo | null; nivel_dimension_al_cerrar: number;
}
export interface Ola {
  ola: number; prioridad: string; nivel_global_que_desbloquea: number; acciones: Accion[];
  proyeccion: { madurez_global: number; promedio: number; niveles: Record<string, number> };
}
export interface Resultado {
  evaluacion: { fecha: string; version_matriz: string; huella_matriz: string; perfil_legal: Perfil; nivel_objetivo: number; provisional: boolean };
  perfil: {
    niveles: Record<string, number>; madurez_global: number; nombre_nivel_global: string; promedio: number;
    eslabones: string[]; adelantados: string[]; provisional: boolean; respuestas: Record<string, string>;
  };
  roadmap: Ola[];
  posteriores_al_objetivo: Record<string, string[]>;
}
export interface Importacion {
  perfil_legal: Perfil | null; respuestas: Record<string, Valor>; evidencias: Record<string, string>;
  esfuerzo: Record<string, Esfuerzo>; advertencias: string[];
}
