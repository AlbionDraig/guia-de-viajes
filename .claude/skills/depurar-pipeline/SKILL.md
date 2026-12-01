---
name: depurar-pipeline
description: Diagnostica y reproduce un fallo del cron diario de datos (workflow "Actualizar datos", issue "pipeline-fallido", un fetch_*.py o build.py que falla). Úsala cuando el pipeline falle en GitHub Actions o localmente.
---

# Depurar el pipeline

1. **Ubicar el paso que falló.** Lo más rápido es el issue `pipeline-fallido`, que lista los pasos que fallaron. En GitHub: `gh run list --workflow "Actualizar datos" -L 5`. Cada fuente es un paso separado con `if: always()` y `continue-on-error`, así que un fallo de una fuente no bloquea las demás ni la publicación. Por eso `gh run view <id> --log-failed` no muestra un fetch caído (su conclusión es *success*): usa `gh run view <id> --log` y busca el paso por nombre ("Alertas de viaje", "TRM", "Precios de vuelo"). `--log-failed` sí sirve para `build.py` o la imagen, que tumban el job.
2. **Reproducir con la misma imagen que el cron** (desde la raíz del repo; en Git Bash de Windows antepón `MSYS_NO_PATHCONV=1`):
   ```bash
   docker compose run --rm pipeline scripts/fetch_alertas.py
   docker compose run --rm pipeline scripts/fetch_trm.py
   docker compose run --rm pipeline scripts/build.py
   ```
   O nativo: `uv run python scripts/<script>.py`.
3. **Clasificar la causa**:
   | Síntoma | Causa probable | Acción |
   |---|---|---|
   | timeout / 5xx tras reintentos | la fuente está caída | esperar; el sitio sigue con el último JSON bueno. No "arreglar" nada |
   | "solo se obtuvieron N alertas" | la fuente cambió de formato o respondió a medias | revisar la respuesta cruda; ajustar el parser con un test que reproduzca el formato nuevo |
   | `ValidationError` en build | un YAML curado quedó mal | el mensaje dice archivo y campo |
   | "no tiene la forma esperada" en build | JSON generado corrupto o con formato nuevo | `git diff data/generado/`; comparar con la versión anterior |
   | TRM sin filas | el dataset 32sa-8pi3 no publicó en los últimos 10 días | verificar en datos.gov.co antes de tocar código |
4. **Arreglar con test primero**: un test en `tests/test_fetch_*.py` con la respuesta simulada que hace fallar el parser, y después el arreglo. Delega al agente `ingeniero-pipeline`.
5. **Verificar** con la skill `verificar`.

Nunca edites `data/generado/*.json` a mano para "destrabar" el cron (un hook lo bloquea): se pierde la auditoría.
