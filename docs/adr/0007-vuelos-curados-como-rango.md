# 0007 · Vuelos curados a mano como rango con fecha; sin agregadores

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

`scripts/fetch_vuelos.py` consultaba Amadeus Self-Service, que cerró el 2026-07-17. Desde
entonces el 100 % de los vuelos sale de `data/costos.yml`: un número fijo por ciudad, sin fecha,
sin temporada y sin decir qué se consultó. Solo 7 de 191 ciudades tienen código IATA. Las tarifas
desde BOG varían mucho según temporada y anticipación, así que un número fijo da una falsa
sensación de precisión.

## Opciones consideradas

1. **Integrar otro proveedor comercial de tarifas.** En contra: procedencia opaca, cuotas, llaves, y el dueño del proyecto prefiere explícitamente no depender de agregadores comerciales para datos que no son oficiales.
2. **Seguir con un número fijo curado.** En contra: falsa precisión, sin trazabilidad.
3. **Curaduría manual como rango (`min`–`max`) con fecha de observación, aerolínea o buscador consultado y anticipación.** A favor: honesto, trazable, verificable por cualquiera. En contra: trabajo manual periódico; mitigado con revisión por muestras (método ya usado en `costos.yml`).

## Decisión

Opción 3. Se retira `fetch_vuelos.py` y la rama `amadeus` de `resolver_ciudad()`. Aerocivil
(rutas directas desde BOG) y OurAirports (IATA) enriquecen el contexto del vuelo, no el precio.

## Consecuencias

- El frontend muestra el vuelo como rango y su fecha de observación; el cálculo de presupuesto usa el punto medio y lo dice.
- Cambio de contrato en `datos.json` (`vuelo` → `vuelo_min`/`vuelo_max`/`vuelo_observado`), que se hace con la skill `cambiar-contrato`.
- Se revisa si aparece una fuente oficial o de procedencia verificable.
