# 0009 · Los agentes de IA proponen; las personas aprueban

- **Estado:** Aceptado
- **Fecha:** 2026-11-28

## Contexto

El mantenimiento del producto es sobre todo curaduría: revisar cambios de alertas, verificar
costos y requisitos contra fuentes, mantener la documentación al día. Es trabajo repetitivo que
un agente de IA hace bien, pero un error publica información de seguridad incorrecta.

## Opciones consideradas

1. **Sin agentes.** En contra: la curaduría no escala (hoy el 85 % de los costos no tiene fuente).
2. **Agentes que editan y publican solos.** En contra: un dato inventado o mal leído llega al sitio sin control; los modelos pueden alucinar fuentes.
3. **Agentes especializados que proponen cambios (diff local o PR en borrador) con fuentes citadas; una persona revisa y aprueba.** A favor: escala la curaduría sin ceder el control; cada propuesta queda auditada en git.

## Decisión

Opción 3. Capa implementada en `.claude/`:

- **Agentes** (`.claude/agents/`): `curador-datos`, `revisor-alertas`, `ingeniero-pipeline`, `ingeniero-frontend`, `revisor-calidad`, `documentador`, cada uno con herramientas mínimas y reglas duras.
- **Skills** (`.claude/skills/`): flujos repetibles (`agregar-destino`, `revisar-costos`, `triage-alertas`, `cambiar-contrato`, `verificar`, `depurar-pipeline`, `nuevo-adr`, `auditar-datos`).
- **Hooks** (`.claude/hooks/`): barreras que no dependen de que el modelo se acuerde: bloquear la edición de archivos generados (exacto en las herramientas de edición, heurístico en comandos de shell), validar el YAML con el esquema real y reportar el lint de cada `.py` editado.

En la Fase 6, `anthropics/claude-code-action` ejecuta `revisor-alertas` y `curador-datos` sobre
los issues `alertas` y `datos-vencidos` y abre **PRs en borrador**. Nunca hace push a `main`.

## Consecuencias

- `AGENTS.md` es la instrucción canónica para cualquier agente; `CLAUDE.md` la importa.
- Las reglas críticas van en hooks y tests, no solo en texto: el texto guía, los hooks garantizan.
- Métrica de la Fase 6: tasa de PRs de agentes aceptados sin cambios. Si es baja, se ajustan los prompts antes de ampliar la automatización.
