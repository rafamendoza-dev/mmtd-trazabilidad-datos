import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MMTD – Autoevaluación de trazabilidad de datos",
  description: "Instrumento de autoevaluación del Modelo de Madurez de Trazabilidad de Datos",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
