---
name: triage-alertas
description: Procesa un cambio de niveles de alerta de viaje (issue con etiqueta "alertas" o un diff de data/generado/alertas.json) y decide si hace falta un override subnacional o una corrección de mapeo ISO3. Úsala cuando el cron reporte cambios de nivel.
---

# Triage de cambios de alerta

1. **Ver qué cambió**
   ```bash
   uv run python scripts/vigilar_cambios.py
   git log -p -2 -- data/generado/alertas.json | head -200
   ```
2. **Analizar**: delega al agente `revisor-alertas` con la lista de países. Devuelve, por país, el motivo con enlace oficial, las ciudades afectadas, los overrides propuestos y la cobertura del mapa.
3. **Decidir con la persona** antes de tocar datos:
   - Override nuevo o modificado → `curador-datos` edita `nivel_manual` + `nota` en `data/ciudades.yml`.
   - País nuevo sin ISO3 → agrégalo a `data/paises_iso.yml`, o a `EXCLUIDOS` en `scripts/completar_paises_iso.py` con la razón si no es mapeable 1:1.
4. **Regenerar y probar**
   ```bash
   uv run python scripts/build.py && mise run check:py
   ```
5. **Cerrar el ciclo**: el reporte del `revisor-alertas` sirve como comentario del issue. Publicar en GitHub solo si la persona lo pide.

Regla: un nivel nunca se baja por override sin una fuente gubernamental subnacional explícita.
