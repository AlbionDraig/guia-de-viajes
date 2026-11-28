# Registro de decisiones de arquitectura (ADR)

Formato [MADR](https://adr.github.io/madr/) simplificado; plantilla en
[0000-plantilla.md](0000-plantilla.md). Un ADR aceptado no se reescribe: se reemplaza por otro.
Para crear uno nuevo: skill `/nuevo-adr`.

| # | Decisión | Estado | Fase |
|---|---|---|---|
| [0001](0001-datos-como-codigo.md) | Los datos se descargan en CI y viven en git; el navegador no llama APIs | Aceptado | vigente |
| [0002](0002-monorepo-y-toolchain.md) | Monorepo con `mise`, `uv` y `pnpm` | Aceptado en parte (`mise` + `uv` hechos) | 1, 3 |
| [0003](0003-contrato-de-datos-tipado.md) | Contrato pydantic → JSON Schema → tipos TS | Propuesto | 2–3 |
| [0004](0004-astro-con-islas-react.md) | Astro (SSG) con islas React en TypeScript | Propuesto | 3 |
| [0005](0005-maplibre-y-pmtiles.md) | Mapa con MapLibre GL y teselas PMTiles estáticas | Propuesto | 3 |
| [0006](0006-cloudflare-pages.md) | Hosting en Cloudflare Pages | Propuesto | 4 |
| [0007](0007-vuelos-curados-como-rango.md) | Vuelos curados a mano como rango con fecha; sin agregadores | Propuesto | 2 |
| [0008](0008-supabase-para-estado-de-usuario.md) | Supabase para cuentas, favoritos y suscripciones | Propuesto | 5 |
| [0009](0009-agentes-proponen-humanos-aprueban.md) | Los agentes de IA proponen; las personas aprueban | Aceptado | 0 |
| [0010](0010-modelo-de-observacion-y-procedencia.md) | Modelo de observación y procedencia obligatoria | Propuesto | 2 |
| [0011](0011-alertas-de-varios-gobiernos.md) | Alertas triangulando varios gobiernos | Propuesto | 2 |
