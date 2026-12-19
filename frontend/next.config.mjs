/** Cabeceras de seguridad de la interfaz (Tabla 5.4: divulgación de información). */
const api = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const nextConfig = {
  poweredByHeader: false,
  async headers() {
    return [{
      source: "/(.*)",
      headers: [
        { key: "X-Content-Type-Options", value: "nosniff" },
        { key: "X-Frame-Options", value: "DENY" },
        { key: "Referrer-Policy", value: "no-referrer" },
        { key: "Content-Security-Policy",
          value: `default-src 'self'; connect-src 'self' ${api}; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'` },
      ],
    }];
  },
};
export default nextConfig;
