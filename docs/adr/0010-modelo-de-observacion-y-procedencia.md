# 0010 · Modelo de observación y procedencia obligatoria

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

Hoy cada dato curado es un escalar (`aloj_med: 38`) con `fuente` y `verificado` **opcionales**
en el esquema. Resultado medido ([diagnóstico](../datos/diagnostico.md)): el 85 % de los costos
no tiene fuente; 162 filas llevan una fecha `verificado` que estampó una migración, no una
verificación; los 34 `nivel_manual` no pueden registrar fuente porque el modelo `Ciudad` no
tiene el campo. Además, al editar el YAML se pierde el valor anterior: no hay serie histórica
de costos.

## Opciones consideradas

1. **Hacer obligatorios `fuente` y `verificado` en el esquema actual.** A favor: cambio mínimo. En contra: sigue sin rango, moneda original ni historial.
2. **Mover los datos curados a una base de datos con interfaz de administración.** En contra: rompe la auditoría por git y la revisión por PR ([0001](0001-datos-como-codigo.md)).
3. **Modelo de observación en archivos versionados.** Cada cifra es una observación: `{valor | min–max, moneda_original, valor_usd, fecha_observacion, fuente_url, fuente_tipo (oficial|operador|tercero), metodo, verificado_por}`. Las observaciones se agregan en `data/observaciones/*.csv` (una fila por observación, nunca se sobrescribe); el build toma la vigente y calcula la serie. DuckDB en el build para las consultas de QA.

## Decisión

Opción 3, en dos pasos:

1. **Corrección inmediata, sin cambiar el formato:** `verificado: null` en las filas sin fuente (el vigilante las marca como vencidas); `fuente_nivel` y `verificado_nivel` obligatorios cuando hay `nivel_manual`.
2. **Migración al modelo de observación**, con la skill `cambiar-contrato` y el agente `curador-datos`.

## Consecuencias

- El frontend puede mostrar "fuente oficial · verificado hace 2 meses" junto a cada cifra y un rango en lugar de un número exacto.
- El build falla si una cifra visible no tiene fuente.
- Curar cuesta un poco más por fila; a cambio, el dato se puede defender.
