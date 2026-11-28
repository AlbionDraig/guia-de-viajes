---
name: verificar
description: Corre localmente la misma puerta de calidad que .github/workflows/ci.yml (lint, tests, auditoría de dependencias, build en seco del pipeline y del frontend) y reporta con la salida real. Úsala antes de decir que algo está listo, antes de commitear o abrir un PR.
---

# Verificar (puerta de calidad local)

Corre todo, aunque falle algo a la mitad, y reporta cada paso. Nunca digas "pasa" sin haberlo
visto en la salida.

```bash
mise run check                              # check:py + check:audit + check:web
uv run python scripts/build.py              # build en seco: usa data/generado/ commiteado
```

Si una tarea falla, corre las otras por separado (`mise run check:py`, `check:audit`,
`check:web`) para reportarlas todas. `check:audit` requiere red; si no hay, dilo.
Sin mise: los mismos comandos están en las tareas de `mise.toml`, con `uv run` y
`npm --prefix web`.

## Reporte

| Paso | Resultado | Detalle |
|---|---|---|
| ruff (lint y formato) | ✅ / ❌ | n.º de errores |
| mypy | ✅ / ❌ | n.º de errores |
| pytest | ✅ / ❌ | n pasaron, n fallaron, cobertura |
| pip-audit | ✅ / ❌ / omitido | vulnerabilidades |
| build.py | ✅ / ❌ | ciudades, avisos |
| ESLint / Prettier | ✅ / ❌ | n.º de problemas |
| vitest | ✅ / ❌ | n tests, cobertura |
| vite build | ✅ / ❌ | tamaño del bundle |

Nota: `uv run python scripts/build.py` reescribe `web/public/datos.json` (cambia `generado`). Si no
había cambios de datos, avisa a la persona para que decida si descartar ese diff.
