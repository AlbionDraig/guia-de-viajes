---
name: revisar-costos
description: Revisión periódica de los datos curados a mano (costos.yml y entradas.yml) que están vencidos o sin fuente, priorizando lo más viejo y lo menos respaldado. Úsala cuando haya un issue "datos-vencidos", en la revisión trimestral, o para avanzar en la cobertura de fuentes.
---

# Revisar costos y requisitos vencidos

## 1. Qué revisar
```bash
uv run python scripts/vigilar_datos_vencidos.py  # filas con verificado > 6 meses o sin fecha
mise run auditar                                 # incluye filas con fecha sin respaldo
```
Las filas sin fuente llevan `fuente: "sin fuente puntual: estimado heredado del catálogo original,
pendiente de verificar"` y `verificado: null`, así que el vigilante las lista como "sin fecha de
verificación". Son la lista de trabajo principal: al verificarlas, cambia `fuente` y pon la fecha real.

## 2. Priorizar
1. Requisitos de entrada con fuente de prensa o "sin confirmar" (impactan si alguien puede viajar).
2. Costos sin fuente de los destinos más consultados o más caros.
3. Lo vencido por fecha.

Toma una muestra manejable (10–20 filas por sesión), estratificada por región como en el
encabezado de `data/costos.yml`, en lugar de intentar todo a la vez.

## 3. Verificar
Delega al agente `curador-datos` con la lista de claves. Él aplica la jerarquía de fuentes y no
reestampa fechas de filas que no revisó.

## 4. Cerrar
```bash
uv run python scripts/build.py && mise run check:py
mise run auditar   # para reportar el avance
```
Reporta el antes y el después de las columnas "Sin fuente" y "Oficial".
