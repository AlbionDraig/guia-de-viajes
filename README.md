# Viajes desde Bogotá

Mapa y comparador de destinos desde BOG, con costos estimados y niveles de alerta
que se actualizan solos todos los días.

**Sitio publicado:** https://albiondraig.github.io/guia-de-viajes/

> **Estado:** en modernización. La base técnica es sólida, pero varios datos curados todavía son
> estimados sin fuente ([diagnóstico](docs/datos/diagnostico.md)). Rumbo y fases en
> [docs/plan-modernizacion.md](docs/plan-modernizacion.md); toda la documentación en [docs/](docs/README.md).

---

## La decisión de diseño que importa

La página **no consulta APIs desde el navegador**. Un flujo de GitHub Actions
descarga los datos cada día, los deja como archivos JSON dentro del repositorio,
y GitHub Pages sirve un sitio estático que solo lee esos archivos.

Se hace así por cinco razones:

| Problema si el navegador llamara las APIs | Cómo lo evita este diseño |
|---|---|
| CORS: la mayoría de estas fuentes no permite llamadas desde el navegador | La llamada la hace el runner de Actions, sin navegador de por medio |
| Las llaves de API quedarían expuestas en el código | Viven en GitHub Secrets y nunca salen del runner |
| Si la fuente se cae, la página se rompe | Si la descarga falla, queda el último JSON bueno |
| Los límites de la capa gratuita se agotan con el tráfico | Una descarga al día, sin importar cuántos visiten |
| No hay forma de saber qué cambió | Cada actualización es un commit: `git log` es la bitácora |

Ese último punto es el más subestimado. Como los datos viven en git, puedes
correr `git log -p data/generado/alertas.json` y ver el día exacto en que un
país cambió de nivel 2 a nivel 3.

---

## Qué se puede automatizar de verdad

| Dato | Fuente | ¿Automatizable? | Nota |
|---|---|---|---|
| Nivel de alerta por país | `cadataapi.state.gov/api/TravelAdvisories` y el RSS `travel.state.gov/_res/rss/TAsTWs.xml` | **Sí, totalmente** | Oficial, gratis, sin llave. Unos 213 países |
| TRM | `datos.gov.co/resource/32sa-8pi3.json` | **Sí, totalmente** | Oficial de la Superfinanciera, sin llave, API Socrata |
| Tipos de cambio de otras monedas | `frankfurter.app` o `exchangerate.host` | **Sí** | Gratis, sin llave |
| Precios de vuelo | Amadeus Self-Service | **Sí, con reservas** | Capa gratuita con cuota. Los precios son de referencia, no reservables |
| Alertas por estado de México | Página HTML del aviso de México | **Parcial** | Hay que raspar HTML; se rompe cuando cambian la maqueta. Mejor manual con revisión mensual |
| Requisitos de visa para colombianos | — | **No** | No existe fuente oficial legible por máquina. Hay datasets comunitarios en GitHub, pero no son autoritativos. Verificación manual contra Cancillería y embajadas |
| Costo de vida por ciudad | Numbeo | **Solo pagando** | La API es de pago y raspar viola sus términos. Revisión trimestral a mano |

La conclusión honesta: **lo crítico y volátil sí se automatiza** (alertas y TRM
cambian solos y son justo lo que se desactualiza). Lo que no tiene fuente
confiable se queda curado a mano, pero marcado con su fecha de revisión para
que sepas qué tan viejo está.

---

## Estructura

```
.
├── .github/
│   ├── workflows/
│   │   ├── actualizar-datos.yml # cron diario (corre en Docker) + publicación en Pages
│   │   ├── ci.yml               # puerta de calidad (mise run check:*), imagen del cron y gitleaks
│   │   ├── codeql.yml           # análisis estático de seguridad (Python, JS, Actions)
│   │   ├── scorecard.yml        # OpenSSF Scorecard
│   │   ├── pr.yml               # título del PR con Conventional Commits
│   │   └── release-please.yml   # versiones y CHANGELOG (apagado hasta habilitarlo)
│   ├── CODEOWNERS
│   └── dependabot.yml           # uv, npm, Docker y Actions, agrupados y con 14 días de espera
├── scripts/
│   ├── fetch_alertas.py         # Departamento de Estado -> alertas.json
│   ├── fetch_trm.py             # datos.gov.co -> trm.json
│   ├── fetch_vuelos.py          # Amadeus -> vuelos.json (opcional)
│   ├── vigilar_cambios.py       # compara con el commit anterior
│   ├── build.py                 # une todo -> web/datos.json
│   ├── esquema.py               # valida los YAML de data/ (pydantic) antes de usarlos
│   ├── sesion.py                # sesión de requests con reintentos/backoff
│   ├── salida.py                # timestamp + escritura de JSON, compartido por fetch_*.py y build.py
│   └── migrar_catalogo.py       # migración de un solo uso (ver "Historia" más abajo)
├── tests/                       # pytest: reglas de precedencia, esquema, parseo de alertas
├── data/
│   ├── ciudades.yml             # catálogo curado: ciudad, zona, coords, IATA
│   ├── costos.yml               # costos de referencia, revisión trimestral
│   ├── entradas.yml             # requisitos de visa, revisión manual
│   ├── paises_iso.yml           # nombre en inglés -> ISO3
│   └── generado/                # salida automática, no se edita a mano
├── web/                         # frontend React + Vite (build step real, ver más abajo)
│   ├── index.html               # entrada de Vite; monta <div id="root"> vía src/main.jsx
│   ├── vite.config.js           # base:"./" (subpath de GitHub Pages) + config de Vitest
│   ├── package.json             # react, vite, chart.js, vitest, testing-library
│   ├── public/
│   │   └── datos.json           # lo que consume la página — Vite lo copia tal cual, nunca lo empaqueta
│   ├── dist/                    # build de producción (generado, gitignored)
│   └── src/
│       ├── main.jsx             # createRoot + <StrictMode>
│       ├── App.jsx              # estado de la página (filtros, selección, datos) y layout
│       ├── style.css            # todo el CSS de la página
│       ├── constantes.js        # colores/etiquetas por nivel de alerta y visa, compartidos
│       ├── calc.js              # costo/filtro en funciones puras, sin DOM (por eso se pueden testear)
│       ├── calc.test.js         # vitest sobre calc.js
│       ├── filtros.js           # config de los filtros (opciones + estado inicial), una sola fuente
│       ├── filtros.test.js      # vitest sobre filtros.js
│       ├── mundo-geo.js         # geometría del mapa (paths por ISO3) + nivel nacional por defecto
│       └── components/          # Mapa, Comparador, TablaCiudades, Controles, Filtros, etc.
├── docs/                        # plan, arquitectura, diagnóstico de datos, ADRs, guías, referencia
├── .claude/                     # agentes, skills y hooks de IA (ver docs/guias/trabajar-con-agentes.md)
├── AGENTS.md                    # instrucciones canónicas para agentes de IA (CLAUDE.md lo importa)
├── mise.toml                    # versiones de herramientas (uv, Node) y tareas: mise run check, dev, datos…
├── pyproject.toml / uv.lock     # dependencias de Python (rangos / versiones exactas con hashes)
├── Dockerfile                   # imagen del pipeline (fetch_*.py + build.py), base pineada por digest
├── docker-compose.yml           # `docker compose run pipeline ...` para desarrollo local
├── pyproject.toml               # config de ruff y pytest
├── .pre-commit-config.yaml
└── README.md
```

### Precedencia de datos

`build.py` resuelve conflictos en este orden:

1. **`nivel_manual` en `ciudades.yml`** — gana siempre. Es lo que permite que
   Mérida sea nivel 1 y Mazatlán nivel 4 aunque el feed nacional diga que México
   es nivel 2.
2. **El dato descargado** — para todo lo demás.
3. **`nivel_respaldo`** — si la fuente no responde y no hay override.

Cada ciudad sale en `datos.json` con un campo `nivel_origen` (`manual`,
`state_dept` o `respaldo`), así que la página puede mostrar de dónde salió cada
cifra.

---

## Puesta en marcha

```bash
git init
git add . && git commit -m "estructura inicial"
git branch -M main
git remote add origin git@github.com:TU-USUARIO/viajes-desde-bogota.git
git push -u origin main
```

Luego en GitHub:

1. **Settings → Pages → Source: GitHub Actions**
2. Opcional: **Settings → Secrets and variables → Actions** y agrega
   `AMADEUS_CLIENT_ID` y `AMADEUS_CLIENT_SECRET`
   (regístrate gratis en `developers.amadeus.com`)
3. **Actions → Actualizar datos → Run workflow** para la primera corrida

No hace falta dar permisos de escritura por defecto a Actions: cada workflow declara
los permisos mínimos que usa.

Local, con [mise](https://mise.jdx.dev) (instala uv y Node en las versiones del repo;
Python 3.12 lo trae uv):

```bash
mise install
mise run instalar                # uv sync + npm ci
mise run datos                   # descarga las fuentes y regenera web/public/datos.json
mise run dev                     # servidor de desarrollo con recarga en caliente
# o, para previsualizar el build de producción tal cual lo sirve Pages:
cd web && npm run build && npm run preview
```

Sin mise, lo mismo con `uv sync`, `uv run python scripts/build.py` y `npm ci --prefix web`
(ver [AGENTS.md](AGENTS.md#comandos)).

Local, con Docker (no requiere instalar Python, Node ni las dependencias a mano):

```bash
docker compose run --rm pipeline scripts/fetch_alertas.py
docker compose run --rm pipeline scripts/fetch_trm.py
docker compose run --rm pipeline scripts/build.py
docker compose run --rm web npm run build   # genera web/dist/
docker compose up prd                       # sirve web/dist/ en http://localhost:8000
# o, con recarga en caliente en http://localhost:5173:
docker compose up dev
```

Antes de un commit o PR:

```bash
mise run check          # o, por partes: mise run check:py | check:audit | check:web
```

(`.github/workflows/ci.yml` corre exactamente estas tareas en cada PR. El cron
`actualizar-datos.yml` corre `fetch_*.py` y `build.py` dentro de la misma
imagen de Docker, para que el resultado sea idéntico en local, en CI y en la
corrida programada.)

---

## Calidad y CI/CD

- **`tests/`** cubre la regla de precedencia de `build.py` (manual > automático
  > respaldo), el parseo de títulos en `fetch_alertas.py`, y que el catálogo
  real en `data/` no tenga ciudades sin coordenadas, ids repetidos o niveles
  fuera de 0–4.
- **`web/src/calc.test.js`** cubre el motor de costos en `calc.js`: reparto de
  habitaciones, totales por grupo vs. por persona, el descuento del 30 días,
  la búsqueda por nombre y los filtros de nivel/visa — la lógica de negocio
  del frontend, aislada de React para poder testearla igual que el backend
  (corre en el entorno `node` de Vitest, sin DOM). **`web/src/filtros.test.js`**
  cubre la config de los controles (`filtros.js`): un filtro nuevo se agrega
  ahí, no editando componentes y estado a mano por separado.
- **`scripts/esquema.py`** valida con `pydantic` cada YAML de `data/` al
  cargarlo — un campo mal escrito falla con un mensaje claro en vez de
  colarse silenciosamente hasta `datos.json`.
- **Puerta de calidad** (`mise run check`, la misma en local y en CI): ruff
  (lint y formato), mypy estricto, pytest con cobertura mínima, pip-audit sobre
  `uv.lock`, ESLint (con reglas de accesibilidad), Prettier, Vitest con
  cobertura mínima y el build de Vite. El CI además construye la imagen del
  cron y busca secretos con gitleaks; CodeQL y OpenSSF Scorecard corren aparte.
- **Cadena de suministro:** dependencias de Python fijadas con hashes en
  `uv.lock`, de JS en `package-lock.json`, imágenes Docker por digest y
  GitHub Actions por SHA. Dependabot agrupa las actualizaciones y espera 14
  días antes de proponer una versión nueva.
- Chart.js es dependencia de `npm` (`chart.js/auto`), no un `<script>` de
  CDN — Dependabot lo mantiene al día solo, en vez de depender de que alguien
  actualice a mano un hash de integridad (SRI) cada vez que cambia de versión.
- Los tres `fetch_*.py` reintentan con backoff (`scripts/sesion.py`) antes de
  fallar, y si el cron falla igual, abre/actualiza un Issue con la etiqueta
  `pipeline-fallido` en vez de fallar en silencio.

---

## Docker, ¿y Kubernetes?

**Docker: sí.** `Dockerfile` empaqueta el pipeline (`fetch_*.py` + `build.py`)
para que corra idéntico en tu máquina, en CI y en el cron — sin depender de
qué versión de Python tenga instalada el runner ese día. `data/` y `web/` se
montan como volumen a propósito: son el estado versionado en git, no algo que
deba quedar horneado dentro de una imagen. El *pipeline* de datos sigue sin
build step (sigue siendo Python corriendo directo); el *frontend* sí lo tiene
ahora (React + Vite) — son dos decisiones independientes: una API HTTP a la
que le sobra Kubernetes no es lo mismo que decidir compilar el JS del
navegador.

**Kubernetes: no, a esta escala.** La carga de trabajo real es un job de
segundos, una vez al día, más un sitio estático. El primitivo de K8s que le
correspondería es un `CronJob`, pero eso exige tener o pagar un clúster para
reemplazar algo que GitHub Actions ya da gratis y sin mantenimiento. No hay
servicios de larga duración que orquestar, ni necesidad de auto-scaling o
rolling deploys — el conjunto de problemas que K8s resuelve no está presente
aquí. Si el proyecto llega a necesitar cuentas de usuario o alertas por
correo (ver el roadmap más abajo), la pieza que falta es un backend
*serverless* gestionado, no un clúster propio.

Si algún día cambian de host y quieren retomar la idea, el equivalente a
`actualizar-datos.yml` en K8s sería:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: actualizar-datos
spec:
  schedule: "0 11 * * *"
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: pipeline
              image: ghcr.io/tu-usuario/viajes-pipeline:latest
              command: ["python", "scripts/build.py"]
          restartPolicy: OnFailure
```

---

## Roadmap: cuentas, favoritos y alertas por correo

Ideas para cuando el sitio necesite estado por usuario, manteniendo la misma
filosofía de "sin servidor propio que operar":

- **Cuentas y favoritos**: un backend gestionado tipo Supabase (Postgres +
  Auth + Row Level Security, capa gratuita). El frontend habla directo con su
  SDK de JS — login por magic link, una tabla `favoritos(usuario_id,
  ciudad_id)` con RLS para que cada quien vea solo lo suyo. No requiere
  Docker ni K8s: es una API HTTP gestionada.
- **Alerta por correo cuando sube el nivel de una ciudad guardada**: extender
  `scripts/vigilar_cambios.py`, que ya calcula qué países cambiaron de nivel
  cada día, para que también consulte Supabase por quién tiene guardada una
  ciudad del país afectado y dispare un correo transaccional (Resend o AWS
  SES). Mismo cron, mismo runner, sin infraestructura nueva.
- **Otras ideas menores**: mostrar `nivel_origen` y la fecha de cada ficha
  para que se vea qué tan fresco está el dato; un histórico de niveles con
  `git log -p data/generado/alertas.json`, ya que los datos versionados lo
  permiten; completar los códigos IATA que faltan en las ~184 ciudades
  migradas del catálogo original, para que `fetch_vuelos.py` también les
  traiga precio real de Amadeus (hoy solo lo tienen las 7 ciudades curadas
  desde el inicio del proyecto).

---

## Historia

El catálogo de ciudades empezó como un arreglo `RAW` incrustado directamente
en `web/index.html`, separado del catálogo real que pasaba por el pipeline
(`data/ciudades.yml`). `scripts/migrar_catalogo.py` fue el script de un solo
uso que movió esas ~184 ciudades a `data/ciudades.yml` / `costos.yml` /
`entradas.yml`, completó `data/paises_iso.yml` contra una descarga real del
feed del Departamento de Estado, y dejó `web/index.html` leyendo
`datos.json` en vez de datos hardcodeados. Se deja en el repo como
referencia de cómo se hizo esa migración.

El frontend en sí pasó por dos etapas más: primero de un único
`index.html` con CSS y JS inline a módulos separados sin build step
(`calc.js`/`filtros.js`/`mundo-geo.js` puros y testeados, `app.js` como
orquestador del DOM); después, ya con esa lógica de negocio aislada del
DOM, a componentes de React con Vite como build step. La segunda migración
fue mecánicamente más grande pero de bajo riesgo real, precisamente porque
la primera ya había separado qué es cálculo puro (se movió casi sin
tocar) de qué es manipulación de DOM (lo único que se reescribió).

---

## Fuentes

- U.S. Department of State, Bureau of Consular Affairs — niveles de alerta
- Superintendencia Financiera de Colombia vía Datos Abiertos — TRM
- Amadeus Self-Service API — precios de vuelo de referencia
- Cancillería de Colombia y embajadas — requisitos de entrada

Las cifras son estimados de planeación, no cotizaciones. Verifica siempre en la
fuente oficial antes de comprar tiquetes o iniciar un trámite.
