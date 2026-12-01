# Guía: operación del pipeline

El workflow `Actualizar datos` (`.github/workflows/actualizar-datos.yml`) corre todos los días a
las 06:00 de Colombia y puede lanzarse a mano desde Actions. Abre tres tipos de issue:

| Etiqueta | Cuándo | Qué hacer |
|---|---|---|
| `alertas` | cambió el nivel de algún país | [Responder a un cambio de alertas](#responder-a-un-cambio-de-alertas) |
| `datos-vencidos` | un dato manual lleva más de 6 meses sin verificarse | [curaduría](curaduria-de-datos.md#revisión-periódica) |
| `pipeline-fallido` | falló algún paso | [Depurar un cron caído](#depurar-un-cron-caído) |

## Responder a un cambio de alertas

Skill: `/triage-alertas` (usa el agente `revisor-alertas`).

1. `uv run python scripts/vigilar_cambios.py` muestra qué subió, qué bajó y qué países son nuevos.
2. Por cada país: leer el aviso oficial (campo `url` en `data/generado/alertas.json`), listar las ciudades del catálogo en ese país y decidir si alguna necesita `nivel_manual`.
3. Un nivel no se baja con un override sin una fuente gubernamental subnacional.
4. País nuevo sin ISO3: agregarlo a `data/paises_iso.yml`, o a `EXCLUIDOS` en `scripts/completar_paises_iso.py` con la razón si no es mapeable 1:1.
5. `uv run python scripts/build.py && mise run check:py`.

El issue `alertas` se abre aunque otro paso del cron haya fallado: `alertas.json` se commitea
igual, y al día siguiente `vigilar_cambios.py` ya compararía contra ese commit. Si llegan a la
vez un issue `alertas` y uno `pipeline-fallido`, atender los dos. Si lo que falló fue el
`git push` de "Guardar cambios", el cambio no quedó commiteado y el mismo issue `alertas` se
repetirá al día siguiente: es a propósito (mejor un issue duplicado que un cambio perdido);
cerrar el repetido. Una corrida cancelada no abre el issue `alertas` ni el de `datos-vencidos`.

## Depurar un cron caído

Skill: `/depurar-pipeline`.

1. `gh run list --workflow "Actualizar datos" -L 5` y `gh run view <id> --log-failed`.
2. Reproducir con la misma imagen (en Git Bash de Windows, anteponer `MSYS_NO_PATHCONV=1`):
   ```bash
   docker compose run --rm pipeline scripts/fetch_alertas.py
   docker compose run --rm pipeline scripts/fetch_trm.py
   docker compose run --rm pipeline scripts/build.py
   ```
3. Si la fuente está caída, no hay nada que arreglar: el sitio sigue con el último dato bueno.
   Los pasos de descarga ("Alertas de viaje", "TRM", "Precios de vuelo") tienen
   `continue-on-error`: si uno falla, la corrida queda en verde, el sitio se publica con el último
   dato bueno de esa fuente y el issue dice qué paso falló. Buscar el paso con el aviso amarillo
   en el log.
4. Si falla "Construir datos.json" (`build.py`), en cambio, la corrida queda en rojo y el sitio
   **no** se republica: `datos.json` no se regeneró y el publicado sigue siendo el del commit
   anterior, que es válido. "Guardar cambios" sí commitea lo que hayan descargado los fetch, así
   que la siguiente corrida verde lo publica.
5. Si cambió el formato de la fuente: primero un test en `tests/test_fetch_*.py` que reproduzca la respuesta nueva, después el arreglo.
6. Nunca editar `data/generado/*.json` a mano para destrabar el cron.
7. Si el issue dice que falló un paso "Detectar …" (`vigilar_*.py`) y la corrida está en verde, no es una contradicción: esos pasos tienen `continue-on-error` para no frenar la publicación, igual que las descargas. Buscar el paso con el aviso amarillo en el log y reproducir con `uv run python scripts/vigilar_cambios.py` o `scripts/vigilar_datos_vencidos.py`.

## Frescura

Mientras no exista el chequeo automático (Fase 4), revisar a mano:
`mise run auditar`, sección "Frescura de datos automáticos". Las
alertas no deberían tener más de 36 h.
