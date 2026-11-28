---
name: verificar
description: Corre localmente la misma puerta de calidad que .github/workflows/ci.yml (lint, tests, auditoría de dependencias, build en seco del pipeline y del frontend) y reporta con la salida real. Úsala antes de decir que algo está listo, antes de commitear o abrir un PR.
---

# Verificar (puerta de calidad local)

Corre todo, aunque falle algo a la mitad, y reporta cada paso. Nunca digas "pasa" sin haberlo
visto en la salida.

```bash
python -m ruff check scripts/ tests/ .claude/
python -m pytest tests/ -q
pip-audit -r scripts/requirements.txt        # requiere red; si no hay, dilo
python scripts/build.py                      # build en seco: usa data/generado/ commiteado
cd web && npm test && npm run build
```

Sin Node instalado: `docker compose run --rm web npm test`. La imagen del pipeline no incluye
`tests/` ni las dependencias de desarrollo, así que para Python instala
`pip install -r scripts/requirements-dev.txt`.

## Reporte

| Paso | Resultado | Detalle |
|---|---|---|
| ruff | ✅ / ❌ | n.º de errores |
| pytest | ✅ / ❌ | n pasaron, n fallaron |
| pip-audit | ✅ / ❌ / omitido | vulnerabilidades |
| build.py | ✅ / ❌ | ciudades, avisos |
| vitest | ✅ / ❌ | n tests |
| vite build | ✅ / ❌ | tamaño del bundle |

Nota: `python scripts/build.py` reescribe `web/public/datos.json` (cambia `generado`). Si no
había cambios de datos, avisa a la persona para que decida si descartar ese diff.
