# Seguridad

## Reportar una vulnerabilidad

No abras un issue público. Usa el reporte privado de GitHub
(**Security → Report a vulnerability** en este repositorio). Respuesta inicial en 7 días.

## Reportar un dato de seguridad de viaje incorrecto

Un nivel de alerta, requisito de entrada o aviso equivocado **sí** puede ir en un issue público,
con el enlace a la fuente oficial que lo contradice. Se trata con prioridad.

## Modelo de seguridad

- El sitio es estático: no hay servidor propio ni base de datos expuesta.
- El navegador solo descarga `datos.json` del mismo origen; no llama APIs externas de datos ([ADR 0001](docs/adr/0001-datos-como-codigo.md)).
- Las llaves de API viven en GitHub Secrets y solo las usa el runner del cron. Nunca van en `web/`.
- Dependencias fijadas con hashes (`uv.lock`, `package-lock.json`), imágenes Docker por digest y GitHub Actions por SHA; cada workflow declara permisos mínimos.
- En CI: `pip-audit`, gitleaks, CodeQL (Python, JS y Actions) y OpenSSF Scorecard. Dependabot propone actualizaciones agrupadas tras 14 días de espera (las de seguridad no esperan).
- Planeado (Fase 4): CSP y HSTS por cabeceras HTTP. Ver [plan](docs/plan-modernizacion.md).
- Fase 5 (cuentas de usuario): Row Level Security en Supabase, mínimo de datos personales y cumplimiento de la Ley 1581 de 2012.
