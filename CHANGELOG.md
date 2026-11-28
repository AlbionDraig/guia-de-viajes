# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). El proyecto
adoptará versiones semánticas con release-please en la Fase 1.

## [Sin publicar]

### Agregado

- Plan de acción y modernización por fases en `docs/plan-modernizacion.md`.
- Diagnóstico medido de la base de datos (`docs/datos/diagnostico.md`) y catálogo de fuentes oficiales candidatas (`docs/datos/fuentes.md`).
- Registro de decisiones de arquitectura: ADRs 0001–0011 en `docs/adr/`.
- Arquitectura actual y objetivo (`docs/arquitectura.md`), referencia del contrato de `datos.json` y guías de curaduría, operación y uso de agentes.
- Capa de IA en `.claude/`: 6 agentes especializados, 8 skills (incluida `auditar-datos`, con un script que reproduce el diagnóstico) y 3 hooks (bloqueo de archivos generados en ediciones y comandos de shell, validación de YAML con el esquema real, lint de Python sin modificar el archivo).
- `tests/test_hooks_claude.py`: 47 tests de los hooks y de la heurística de la auditoría; el lint del CI ahora también cubre `.claude/`.
- `CONTRIBUTING.md`, `SECURITY.md` y este changelog.

### Cambiado

- `AGENTS.md` pasa a ser la instrucción canónica para agentes de IA; `CLAUDE.md` la importa en lugar de duplicarla.
- `.gitignore` versiona `.claude/` salvo `settings.local.json`.

### Corregido

- Documentación: el servicio de Docker Compose que sirve `web/dist/` se llama `prd`, no `sitio`; el de recarga en caliente es `dev`.

## Commit inicial · 2026-10-03 (`0c3fbca`, sin versión)

- Comparador estático de costos y alertas de viaje desde Bogotá, con pipeline de datos diario.
