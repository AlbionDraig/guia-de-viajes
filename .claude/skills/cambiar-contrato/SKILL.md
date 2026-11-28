---
name: cambiar-contrato
description: Cambia de forma segura la estructura de web/public/datos.json, el contrato entre el pipeline Python y el frontend (agregar, renombrar o quitar un campo de ciudad o de la raíz). Úsala siempre que un cambio toque lo que build.py escribe o lo que web/src lee de datos.json.
---

# Cambiar el contrato de `datos.json`

`datos.json` es el único punto de contacto entre el pipeline y el sitio. Hoy el contrato es
implícito (la Fase 2 lo vuelve JSON Schema y la Fase 3 genera los tipos TS; ADR 0003). Mientras tanto, se sigue este orden.

1. **Lee el contrato actual**: `docs/referencia/datos-json.md` y `resolver_ciudad()`/`main()` en `scripts/build.py`.
2. **Encuentra a todos los consumidores**:
   ```bash
   grep -rn "<campo>" web/src scripts tests
   ```
3. **Prefiere cambios aditivos.** Un campo nuevo es compatible; renombrar o quitar un campo no lo es. Para renombrar: agrega el nuevo, migra los consumidores y quita el viejo en otro cambio.
4. **Cambia en este orden**: modelo de entrada (`scripts/esquema.py` si viene de YAML) → `scripts/build.py` → test en `tests/test_build.py` → consumo en `web/src` (en `calc.js`/`filtros.js` si es lógica, con test) → `docs/referencia/datos-json.md`.
5. **Regenera y verifica** (pega la salida real):
   ```bash
   python scripts/build.py
   python -m pytest tests/
   cd web && npm test && npm run build
   ```
6. **Registra**: entrada en `CHANGELOG.md` (`[Sin publicar]`). Si el cambio no es aditivo, escribe un ADR (`/nuevo-adr`).
