# Guía: curaduría de datos

Los datos que no tienen fuente automática (catálogo, costos, requisitos de entrada) se curan
a mano en `data/*.yml`. Esta guía es para personas. Los agentes siguen las mismas reglas desde
`.claude/agents/curador-datos.md` y las skills `/agregar-destino` y `/revisar-costos`.

## Reglas

1. **Ninguna cifra sin fuente.** Si no hay fuente, no se publica, o se publica marcada como pendiente.
2. **Jerarquía de fuentes:** gubernamental u oficial > operador oficial (aerolínea, oficina de turismo) > terceros, y solo si no hay alternativa. Nunca agregadores comerciales opacos como fuente ([fuentes.md](../datos/fuentes.md)).
3. **`verificado` es la fecha real en que se comprobó el dato**, no la fecha de la edición.
4. **`fuente` permite repetir la verificación:** dominio o documento y qué se tomó, incluida la tasa de conversión si había otra moneda.
5. **No edites `data/generado/` ni `web/public/datos.json`.** Los escribe el pipeline.

## Unidades (`data/costos.yml`, todo en USD)

| Campo | Unidad |
|---|---|
| `vuelo` | ida y vuelta desde BOG, por persona |
| `aloj_eco`, `aloj_med` | por habitación (dos personas) por noche |
| `pers_eco`, `pers_med` | por persona por día: comida, transporte local y actividades |

`data/entradas.yml`: `tipo` ∈ `free` / `form` / `evisa` / `visa`; `tarifa` en USD por persona.

## Agregar un destino

1. `data/ciudades.yml`: `id` único en minúsculas sin tildes, `ciudad`, `zona`, `pais` (en español, igual a la clave de `entradas.yml`), `region` existente, `lat`/`lon`, `iso3`, `iata` si existe, `nivel_respaldo`.
2. `nivel_manual` solo con un aviso gubernamental que distinga esa región; explícalo en `nota` y registra su procedencia (ver [abajo](#procedencia-de-un-nivel_manual)).
3. País nuevo: el nombre en inglés del feed del Departamento de Estado en `data/paises_iso.yml`, y su fila en `data/entradas.yml`.
4. Fila en `data/costos.yml` con fuente y fecha.
5. `uv run python scripts/build.py && mise run check:py`.

## Procedencia de un `nivel_manual`

Un `nivel_manual` gana siempre sobre el feed, así que es el dato más sensible del sitio. Se
documenta con dos campos en la misma ciudad de `data/ciudades.yml` (ejemplo ilustrativo, no
una verificación real):

```yaml
- id: merida
  # ...
  nivel_manual: 1
  nota: Yucatán es uno de los dos únicos estados mexicanos en nivel 1
  fuente_nivel: travel.state.gov (Mexico Travel Advisory, sección del estado de Yucatán)
  verificado_nivel: AAAA-MM-DD
```

- `fuente_nivel`: el aviso gubernamental y la sección que distingue la región, de forma que otra persona pueda repetir la verificación.
- `verificado_nivel`: la fecha real en que se comprobó el aviso. Exige `fuente_nivel`.
- Ninguno de los dos se admite sin `nivel_manual` (el esquema lo rechaza).
- Hoy son opcionales para no romper los 34 overrides existentes; pasarán a obligatorios cuando estén curados ([ADR 0010](../adr/0010-modelo-de-observacion-y-procedencia.md)). Mientras tanto, `vigilar_datos_vencidos.py` lista todo `nivel_manual` sin `verificado_nivel` o con más de 6 meses.
- Por ahora no llegan a `datos.json`; el sitio no los muestra.

## Revisión periódica

```bash
uv run python scripts/vigilar_datos_vencidos.py  # vencidos por fecha (> 6 meses)
mise run auditar                                 # incluye filas sin fuente con fecha estampada
```

Revisa por muestras de 10–20 filas, estratificadas por región (el método está descrito en el
encabezado de `data/costos.yml`). Prioridad: requisitos de entrada con fuente de prensa, luego
costos sin fuente de los destinos más consultados, luego lo vencido.

> Atención: 162 filas de `costos.yml` están marcadas `fuente: "sin fuente puntual: …pendiente de
> verificar"` y `verificado: null` (hasta el 2026-12-01 llevaban una fecha estampada por una
> migración, no por una verificación). Son estimados sin respaldo
> ([diagnóstico](../datos/diagnostico.md)).
