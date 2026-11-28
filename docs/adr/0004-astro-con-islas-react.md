# 0004 · Astro (SSG) con islas React en TypeScript

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

El frontend es una SPA de una sola página: no hay URL por destino, no hay metadatos por ciudad
para buscadores ni para compartir, y todo el JavaScript se descarga aunque solo se quiera leer
una ficha. El producto vive de búsquedas como "¿es seguro viajar a X desde Colombia?" y de
comparaciones que la gente comparte.

## Opciones consideradas

1. **Seguir con la SPA de Vite + React Router.** En contra: sin HTML prerenderizado por ruta; SEO y vistas previas pobres.
2. **Next.js con exportación estática.** A favor: ecosistema enorme. En contra: el framework está pensado para un servidor; más JS del necesario para un sitio mayormente de lectura.
3. **Astro SSG con islas React.** A favor: HTML estático por ciudad y país generado desde `datos.json` en el build; JS solo en las islas interactivas (mapa, comparador, filtros); reutiliza los componentes React y la lógica pura (`calc.js`, `filtros.js`) casi sin cambios. En contra: dos modelos mentales (componentes `.astro` y React).

## Decisión

Opción 3, con TypeScript `strict` y rutas `/destinos/{id}`, `/paises/{iso3}` y
`/comparar?c=a,b,c` (estado del comparador en la URL).

## Consecuencias

- El sitio se regenera cuando cambia `datos.json` (ya pasa: el job `publicar` corre después del cron).
- La lógica pura se porta a TS con sus tests; los componentes se migran isla por isla.
- Presupuesto de JS inicial < 100 KB gz, medido con `size-limit` en CI.
