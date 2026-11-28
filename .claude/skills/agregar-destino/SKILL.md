---
name: agregar-destino
description: Agrega una ciudad nueva al catálogo de destinos de punta a punta (ciudades.yml, mapeo ISO3, costos y requisitos de entrada con fuente, build y tests). Úsala cuando pidan "agrega X", "suma esta ciudad" o "quiero comparar X".
---

# Agregar un destino

Delega la investigación de cifras al agente `curador-datos` si hay más de una ciudad. Nunca
inventes un costo ni un requisito: si no hay fuente, la ciudad no entra o entra marcada como pendiente
y se informa.

## 1. Catálogo: `data/ciudades.yml`
- Verifica que el `id` no exista: `grep -n "id: <id>" data/ciudades.yml`.
- `id` en minúsculas y sin tildes con guion bajo (`ciudad_de_panama`, como `ciudad_de_mexico`), `ciudad`, `zona` (estado o provincia), `pais` (en español, igual que la clave en `entradas.yml`), `region` (usa una de las existentes), `lat`/`lon` (de una fuente geográfica, con 1–2 decimales), `iso3` y, si existe, `iata`.
- `nivel_manual` solo si un aviso gubernamental distingue esa región del nivel nacional. Explícalo en `nota`.
- `nivel_respaldo`: el nivel nacional actual, para cuando la fuente automática no responda.

## 2. ISO3: `data/paises_iso.yml`
Si el país es nuevo, confirma que el nombre en inglés del feed del Departamento de Estado
(`grep -i "<país>" data/generado/alertas.json`) esté mapeado a su ISO3.

## 3. Costos: `data/costos.yml`
Una fila `"<id>": {vuelo, aloj_eco, pers_eco, aloj_med, pers_med, fuente, verificado}`, en USD:
- `aloj_*`: por habitación doble por noche. `pers_*`: por persona por día (comida, transporte local, actividades). `vuelo`: ida y vuelta desde BOG, por persona.
- `fuente` concreta y `verificado` = fecha real de la consulta.

## 4. Entrada: `data/entradas.yml`
Si el país es nuevo: `tipo` (`free`/`form`/`evisa`/`visa`), `texto`, `estadia`, `tarifa` (USD), `fuente` (Cancillería o el portal oficial del país), `verificado`.

## 5. Verificar (pega la salida real)
```bash
uv run python scripts/build.py
uv run pytest tests/test_esquema.py tests/test_build.py
```
Confirma en `web/public/datos.json` que la ciudad sale con el `nivel_origen` esperado.
Si es un cambio visual relevante, `cd web && npm run dev` y revisa el mapa y la tabla.
