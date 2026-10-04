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
  },
});
