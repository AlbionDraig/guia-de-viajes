# 0003 · Contrato pydantic → JSON Schema → tipos TS

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

`web/public/datos.json` es el único punto de contacto entre el pipeline y el sitio, pero su
forma es implícita: la define el diccionario que arma `resolver_ciudad()` en `scripts/build.py`,
y el frontend la consume sin tipos. Renombrar un campo rompe el sitio en producción sin que
falle ningún test.

## Opciones consideradas

1. **Documentarlo y confiar.** En contra: la documentación se desactualiza en silencio.
2. **Tipos TS escritos a mano.** En contra: dos fuentes de verdad que divergen.
3. **Modelos pydantic de salida como fuente de verdad → JSON Schema exportado en el build → tipos TS generados en `packages/contracts`.** A favor: una sola definición; CI falla si el esquema commiteado no coincide con el generado; el frontend valida en tiempo de compilación. En contra: un paso de generación más.

## Decisión

Opción 3. El esquema lleva versión semántica (`version_esquema` en la raíz de `datos.json`):
campo nuevo = menor, cambio o retiro = mayor y requiere ADR.

## Consecuencias

- `build.py` valida su propia salida contra el modelo antes de escribir.
- Test de contrato en CI: `generar esquema` + `git diff --exit-code`.
- Mientras tanto, la skill `cambiar-contrato` y [la referencia](../referencia/datos-json.md) cubren el proceso manual.
