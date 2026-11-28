# Referencia: `web/public/datos.json`

Contrato entre el pipeline (`scripts/build.py`) y el frontend (`web/src/App.jsx`). Es implícito
hasta la Fase 2 ([ADR 0003](../adr/0003-contrato-de-datos-tipado.md)). Para cambiarlo, usa la
skill `cambiar-contrato`.

## Raíz

| Campo | Tipo | Origen | Notas |
|---|---|---|---|
| `generado` | string ISO 8601 UTC | `salida.ahora()` | momento del build |
| `trm` | number | `trm.json` → `trm`; respaldo `3144.0` | COP por USD |
| `trm_vigencia` | string `AAAA-MM-DD` o `"respaldo"` | `trm.json` → `vigencia_desde` | |
| `fuentes.alertas` | string ISO 8601 o `"respaldo"` | `alertas.json` → `actualizado` | |
| `fuentes.trm` | string ISO 8601 o `"respaldo"` | `trm.json` → `actualizado` | |
| `fuentes.vuelos` | string ISO 8601 o `"curado"` | `vuelos.json` → `actualizado` | hoy siempre `"curado"` |
| `avisos` | string[] | ciudades con `nivel_origen == "respaldo"` | `"<id>: sin alerta automática"` |
| `ciudades` | Ciudad[] | `resolver_ciudad()` | una por fila de `ciudades.yml`, mismo orden |
| `niveles_pais` | `{ [iso3]: 1–4 }` | `alertas.json` con ISO3 resuelto | pinta el mapa base |

## Ciudad

| Campo | Tipo | Origen | Notas |
|---|---|---|---|
| `id` | string | ciudades.yml | único (lo verifica `esquema.cargar_ciudades`) |
| `ciudad`, `zona`, `pais`, `region` | string | ciudades.yml | `pais` es la clave para cruzar con entradas.yml |
| `iso3` | string \| null | ciudades.yml | cruza con `niveles_pais` |
| `iata` | string \| null | ciudades.yml | 7/191 lo tienen |
| `lat`, `lon` | number | ciudades.yml | rango validado |
| `nota` | string | ciudades.yml | `""` si no hay |
| `nivel` | 0–4 | precedencia | 0 = sin nivel |
| `nivel_origen` | `"manual"` \| `"state_dept"` \| `"respaldo"` | precedencia | |
| `vuelo` | number (USD) | `vuelos.json` o costos.yml | ida y vuelta desde BOG, por persona |
| `vuelo_origen` | `"amadeus"` \| `"curado"` | precedencia | hoy siempre `"curado"` |
| `aloj_eco`, `aloj_med` | number (USD) \| null | costos.yml | por habitación (2 personas) por noche |
| `pers_eco`, `pers_med` | number (USD) \| null | costos.yml | por persona por día: comida, transporte local, actividades |
| `visa` | `"free"` \| `"form"` \| `"evisa"` \| `"visa"` \| `"verificar"` | entradas.yml → `tipo` | `"verificar"` si el país no está |
| `visa_texto` | string | entradas.yml → `texto` | `"Verificar"` si falta |
| `estadia` | string | entradas.yml → `estadia` | `"—"` si falta |
| `tarifa` | number (USD) | entradas.yml → `tarifa` | por persona; 0 si falta |

**Lo que el contrato todavía no lleva** (ver [ADR 0010](../adr/0010-modelo-de-observacion-y-procedencia.md)):
`fuente` y `verificado` de costos y entradas existen en los YAML, pero `build.py` no los pasa a
`datos.json`, así que el sitio no puede mostrar de dónde sale cada costo ni qué tan viejo es.

## Consumo en el frontend

- `App.jsx` carga el archivo una vez al montar (`fetch("./datos.json")`).
- `calc.js` usa `vuelo`, `aloj_*`, `pers_*`, `tarifa` y `trm`.
- `calc.js` filtra por `nivel`, `visa` y texto de búsqueda (`ciudad`, `zona`, `pais`); `TablaCiudades.jsx` agrupa por `region`.
- `Mapa.jsx` usa `lat`/`lon`/`nivel` por ciudad y `niveles_pais` (vía `mundo-geo.js`) para los países.
- `Footer.jsx` muestra `fuentes` y `trm_vigencia`; `Etiquetas.jsx` usa `visa_texto`; `Comparador.jsx` usa `estadia` y `tarifa`.
- **`nivel_origen`, `vuelo_origen` y `avisos` no los lee ningún componente** (verificado con `grep` el 2026-11-28): la procedencia se calcula en el pipeline pero el sitio no la muestra. Mostrarla es requisito de la Fase 3.
