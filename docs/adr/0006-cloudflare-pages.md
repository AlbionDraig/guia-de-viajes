# 0006 · Hosting en Cloudflare Pages

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

GitHub Pages sirve el sitio, pero no permite cabeceras HTTP propias (CSP, HSTS,
Permissions-Policy), no tiene vistas previas por PR y sus redirecciones son limitadas.

## Opciones consideradas

1. **Seguir en GitHub Pages.** A favor: ya funciona, cero cuentas nuevas. En contra: sin cabeceras de seguridad ni vistas previas.
2. **Netlify o Vercel.** A favor: vistas previas, cabeceras. En contra: capas gratuitas con límites de ancho de banda más estrictos para un sitio público.
3. **Cloudflare Pages.** A favor: vistas previas por PR, `_headers` y `_redirects`, CDN global, analítica sin cookies incluida, capa gratuita generosa. En contra: una cuenta y un token más (en GitHub Secrets).

## Decisión

Opción 3. El job `publicar` despliega `dist/` con la acción oficial de Cloudflare; el cron de
datos sigue en GitHub Actions.

## Consecuencias

- `_headers` con CSP estricta (solo `self`, más los orígenes de Supabase en la Fase 5).
- Si Cloudflare deja de convenir, el sitio sigue siendo estático y se mueve sin cambios de código.
