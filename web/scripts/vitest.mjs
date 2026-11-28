// Lanza Vitest con la letra de unidad normalizada.
//
// En Windows, si el directorio actual llega como "c:\..." (minúscula, como lo
// abre la terminal de VS Code), Vitest carga dos copias de sí mismo y no
// recoge ningún test: "Cannot read properties of undefined (reading 'config')"
// en el primer describe(). Con "C:\..." funciona. En Linux/macOS (CI) este
// envoltorio no cambia nada.
import { spawnSync } from "node:child_process";
import path from "node:path";

const cwd =
  process.platform === "win32" ? process.cwd().replace(/^[a-z]:/, d => d.toUpperCase()) : process.cwd();
const bin = path.join(cwd, "node_modules", "vitest", "vitest.mjs");

const r = spawnSync(process.execPath, [bin, ...process.argv.slice(2)], { cwd, stdio: "inherit" });
process.exit(r.status ?? 1);
