# 0011 · Alertas triangulando varios gobiernos

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

El nivel de alerta viene de una sola fuente: el Departamento de Estado de EE. UU. Es oficial y
legible por máquina, pero refleja la política de un gobierno, a veces con sesgos geopolíticos, y
su escala nacional aplana las diferencias regionales (por eso existen 34 overrides manuales).
Colombia no publica niveles de alerta en un formato legible por máquina.

## Opciones consideradas

1. **Seguir solo con EE. UU.** En contra: punto único de falla y de sesgo.
2. **Reemplazar EE. UU. por otro gobierno.** En contra: cambia un sesgo por otro.
3. **Ingerir 2–4 gobiernos (EE. UU., Reino Unido FCDO, Canadá y, si es viable, Australia), normalizar cada escala a 1–4, mostrar el nivel más alto y la dispersión entre fuentes.** A favor: robustez; una discrepancia es una señal útil ("EE. UU. dice 3, Canadá y Reino Unido dicen 2"). En contra: hay que mapear escalas distintas con criterio documentado.

## Decisión

Opción 3. Cada fuente es un adaptador independiente en el pipeline (si una cae, las demás
siguen). Nivel mostrado: el **máximo** entre fuentes, por prudencia, con detalle por fuente
visible. La precedencia sigue: `nivel_manual` > máximo entre fuentes automáticas > `nivel_respaldo`.

## Consecuencias

- `nivel_origen` pasa de un valor (`state_dept`) a una lista de fuentes con su nivel.
- La tabla de equivalencias entre escalas vive en el repo y tiene tests.
- `revisor-alertas` reporta las discrepancias entre gobiernos en cada triage.
