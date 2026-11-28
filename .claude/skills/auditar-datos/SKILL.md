---
name: auditar-datos
description: Mide qué tan respaldada, oficial y fresca está la base de datos del proyecto (procedencia de costos y requisitos de entrada, antigüedad de alertas y TRM, países sin pintar en el mapa, cobertura IATA, overrides sin fuente). Úsala antes de decidir si los datos están listos para producto, después de una tanda de curaduría, o para actualizar docs/datos/diagnostico.md.
---

# Auditar la base de datos

El script solo lee archivos. No llama APIs ni modifica nada.

## Pasos
1. Corre la auditoría sobre el working tree:
   ```bash
   python .claude/skills/auditar-datos/auditar.py
   ```
   Para compararla con lo commiteado: `--ref HEAD` (o cualquier ref). Para fijar la fecha de referencia: `--hoy AAAA-MM-DD`.
2. Interpreta contra el criterio de paso (go/no-go) de la Fase 2 en `docs/plan-modernizacion.md`:
   - 100 % de filas con fuente (columna "Sin fuente" = 0).
   - ≥ 80 % de costos con fuente oficial o verificación manual real con fecha.
   - Alertas con menos de 36 h y, a futuro, de ≥ 2 gobiernos.
   - 0 países de nivel ≥ 3 sin pintar en el mapa.
   - Overrides (`nivel_manual`) con fuente: 100 %.
3. Separa lo que se arregla solo volviendo a correr el pipeline (p. ej. `sin_iso` que ya están en `paises_iso.yml` → `python scripts/fetch_alertas.py && python scripts/build.py`) de lo que exige curaduría (→ agente `curador-datos`).
4. Si te pidieron actualizar el diagnóstico, reemplaza las cifras en `docs/datos/diagnostico.md` con la salida y la fecha de la corrida. No redondees a favor.

## Límites conocidos
- "Oficial" es una heurística por texto de `fuente` (dominios de gobierno, tratados). Una fila puede citar un portal oficial "vía" un agregador; léela antes de presentarla como oficial.
- "Fecha sin respaldo" detecta la fecha que estampó `scripts/migrar_procedencia.py` (2026-10-03) en filas sin fuente. No detecta otras fechas puestas sin verificar.
