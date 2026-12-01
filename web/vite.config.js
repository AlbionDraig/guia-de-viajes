import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  // GitHub Pages sirve el sitio desde un subpath (usuario.github.io/repo/),
  // no la raíz del dominio — con base:"/" los assets del build romperían.
  base: "./",
  plugins: [react()],
  server: {
    host: true, // alcanzable desde Docker (docker compose run --service-ports)
  },
  test: {
    setupFiles: ["./src/test-setup.js"],
    coverage: {
      provider: "v8",
      // Lógica de negocio pura (sin React ni DOM): es lo que se prueba en el
      // entorno node. Los componentes entran cuando haya tests con jsdom.
      include: ["src/calc.js", "src/filtros.js", "src/textos.js", "src/posicion.js"],
      reporter: ["text", "json-summary"],
      thresholds: { lines: 95, functions: 95, branches: 95, statements: 95 },
    },
  },
});
