# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). El proyecto
adoptará versiones semánticas con release-please en la Fase 1.

## [0.2.0](https://github.com/AlbionDraig/guia-de-viajes/compare/guia-de-viajes-v0.1.0...guia-de-viajes-v0.2.0) (2026-12-01)


### Agregado

* **alertas:** avisa si dos avisos dan el mismo ISO3 con niveles distintos ([5b100ab](https://github.com/AlbionDraig/guia-de-viajes/commit/5b100ab40f27993994c8bc34dad98bb8a2e89d73))
* **auditar:** contar nivel_manual con verificado_nivel ([d1de547](https://github.com/AlbionDraig/guia-de-viajes/commit/d1de547b89ea6098e31c2489a83edb72edd43dbc))
* **esquema:** fuente y fecha para los nivel_manual ([d4b5776](https://github.com/AlbionDraig/guia-de-viajes/commit/d4b5776b42c8f1e24ffd3e84499840fdc242f8f7))
* **esquema:** fuente_nivel y verificado_nivel opcionales en Ciudad ([b17d5c2](https://github.com/AlbionDraig/guia-de-viajes/commit/b17d5c2e69bce951e22958dfda22648827a28b99))
* **vigilar:** reportar nivel_manual sin verificado_nivel o vencido ([5880be2](https://github.com/AlbionDraig/guia-de-viajes/commit/5880be24b7be6cd46fc09a4243cd037d6dacf261))
* **web:** explicar por qué una ciudad no tiene nivel de alerta ([6d2e289](https://github.com/AlbionDraig/guia-de-viajes/commit/6d2e28915997c32a246e42a708ad0d1bc021da35))
* **web:** la TRM aparece en el resumen de filtros ([0fcb080](https://github.com/AlbionDraig/guia-de-viajes/commit/0fcb080ebae94e487c629b205a13c84161353919))
* **web:** resumen de una línea de los controles activos ([354bb4e](https://github.com/AlbionDraig/guia-de-viajes/commit/354bb4e01ca482920bb27fdf9a882f1a69f65cb8))


### Datos

* actualización automática 2026-11-28 ([8b25c46](https://github.com/AlbionDraig/guia-de-viajes/commit/8b25c467a93c5ab82103d36f6b49c638e653a521))
* actualización automática 2026-11-29 ([38747c8](https://github.com/AlbionDraig/guia-de-viajes/commit/38747c82da0e3e89718d14920de3f82a7e21fe56))
* actualización automática 2026-11-30 ([771d360](https://github.com/AlbionDraig/guia-de-viajes/commit/771d3603778c4537c5488982d08e37f1ac5339a5))
* actualización automática 2026-12-01 ([91b9c3d](https://github.com/AlbionDraig/guia-de-viajes/commit/91b9c3dc3ee878cade9bd58f5f656e37dcc1f63e))
* procedencia del nivel_manual 0 de las 14 ciudades de EE. UU. ([0cb7c25](https://github.com/AlbionDraig/guia-de-viajes/commit/0cb7c25db44883f2b1de55a6e037598572eff913))
* procedencia del nivel_manual 3 de Guayaquil ([4ee6674](https://github.com/AlbionDraig/guia-de-viajes/commit/4ee6674016792e7333c7e9eeea52227a62fe5648))
* quitar la fecha de verificación estampada en 162 costos sin fuente ([ab52979](https://github.com/AlbionDraig/guia-de-viajes/commit/ab52979be8475a9fdc9fd5a8a4d4cab742dbab7b))
* verifica una muestra de 29 costos y cita fuentes por país en entradas ([3920eb5](https://github.com/AlbionDraig/guia-de-viajes/commit/3920eb58e81c12e398f4cf4143179d7fa4e43394))


### Corregido

* **alertas:** ISO3 desde la URL del aviso, con el nombre como respaldo ([5bc0a15](https://github.com/AlbionDraig/guia-de-viajes/commit/5bc0a150080040fd433948cf4d9f16fb793827d9))
* **alertas:** no pinta Antártida aunque la URL traiga ATA ([021c0ea](https://github.com/AlbionDraig/guia-de-viajes/commit/021c0eaf7e0d8ab9abf226883750724014450788))
* **alertas:** resuelve el ISO3 desde la URL del aviso antes que por nombre ([ad68094](https://github.com/AlbionDraig/guia-de-viajes/commit/ad6809410ff41f03b439bb73fe467ef0970332b5))
* **auditar:** solo fuente_nivel cuenta como fuente de un nivel_manual ([7d22ffa](https://github.com/AlbionDraig/guia-de-viajes/commit/7d22ffa71d3fb6ae845fb2cb6a403990c22911a8))
* avisos de alertas que no se pierdan y escritura atómica de JSON ([460b981](https://github.com/AlbionDraig/guia-de-viajes/commit/460b981430623f92a228227c018dd7e3195dd395))
* **ci:** cuenta el tamaño del PR contra el primer padre del merge ([29efcb2](https://github.com/AlbionDraig/guia-de-viajes/commit/29efcb27f08aa91d33b05f5f42c632d2a5d9eae4))
* **ci:** precisar el aviso pipeline-fallido del cron ([1962e4a](https://github.com/AlbionDraig/guia-de-viajes/commit/1962e4a2a1938de24bb261fcfc59bf4097dc94b4))
* **ci:** publicar el sitio aunque falle una descarga del cron ([8507972](https://github.com/AlbionDraig/guia-de-viajes/commit/850797221bf7a35dbfb76c3e783c65c973ac2e65))
* **ci:** publicar el sitio aunque falle una descarga del cron ([00462f6](https://github.com/AlbionDraig/guia-de-viajes/commit/00462f60afead304a7b7391aa317e908b6be76d1))
* **cron:** abrir los avisos de alertas y vencidos aunque el job haya fallado ([7ee64f7](https://github.com/AlbionDraig/guia-de-viajes/commit/7ee64f757b9872918b03f4f3d834364881f20026))
* **cron:** el issue pipeline-fallido dice qué paso vigilar_* falló ([f804fed](https://github.com/AlbionDraig/guia-de-viajes/commit/f804fed6dbff38b8034ed64ea78a882a1c2a4da8))
* **cron:** no abrir los avisos de alertas y vencidos si la corrida se canceló ([40cdf26](https://github.com/AlbionDraig/guia-de-viajes/commit/40cdf26d0f40c3a00203fa44c7fc181071341829))
* **cron:** un fallo de vigilar_* ya no impide publicar el sitio ([40fcbe6](https://github.com/AlbionDraig/guia-de-viajes/commit/40fcbe6711a2be688cfd0ede9f05e6d108d4f4e8))
* **cron:** un fallo en vigilar_* ya no impide publicar el sitio ([541945f](https://github.com/AlbionDraig/guia-de-viajes/commit/541945f846b3c4cf3c2e9a97f3c76435036e928c))
* **esquema:** Ciudad rechaza claves desconocidas ([31f3184](https://github.com/AlbionDraig/guia-de-viajes/commit/31f3184a4fa016921783157be066adfac9f9f5aa))
* **esquema:** fuente_nivel no puede estar vacía ([bdb9bb3](https://github.com/AlbionDraig/guia-de-viajes/commit/bdb9bb38355ae67bade7bb1c58236d71aa1115a8))
* **hooks:** &gt;&archivo, git que redirige a generados y timeout de ruff ([05b7ead](https://github.com/AlbionDraig/guia-de-viajes/commit/05b7ead1d3360ef38ab5a134a209e56d785102fd))
* **hooks:** formatear-python cae al siguiente ruff si el del .venv no corre ([110fb4c](https://github.com/AlbionDraig/guia-de-viajes/commit/110fb4c17f5eaf0b6345ccd64d75d999f6f43e25))
* **hooks:** formatear-python usa el ruff del .venv antes que el del PATH ([61c8dd3](https://github.com/AlbionDraig/guia-de-viajes/commit/61c8dd347c9e632a4c990d74f062aa4715b5b49c))
* **hooks:** formatear-python verifica el ruff del PATH y limita --version a 5 s ([8a432e0](https://github.com/AlbionDraig/guia-de-viajes/commit/8a432e0320a3a168351a2f97c53421c88aa6ff38))
* **hooks:** proteger-generados decide las comillas con un solo escáner ([8390d48](https://github.com/AlbionDraig/guia-de-viajes/commit/8390d4821f8cb13eecb4cbddf95ac07187c3ac1a))
* **hooks:** proteger-generados no exime de git un segmento con comilla abierta ([9e39f80](https://github.com/AlbionDraig/guia-de-viajes/commit/9e39f800ef79cbc328ed58b2d26787fbd51009e5))
* **hooks:** proteger-generados no toma un # entre comillas como comentario ([b0b0bde](https://github.com/AlbionDraig/guia-de-viajes/commit/b0b0bdec432e147917a6c5e4043c691655213619))
* **hooks:** proteger-generados reconoce &gt;&archivo y no exime a git que redirige ([fb12b29](https://github.com/AlbionDraig/guia-de-viajes/commit/fb12b2950e24f8c106662184ae5f6a5f44919116))
* **hooks:** proteger-generados separa también en | y & sueltos ([5487e4b](https://github.com/AlbionDraig/guia-de-viajes/commit/5487e4b95d06ea1107d90ef8602246091445ed0a))
* **hooks:** ruff del .venv y escáner de comillas en proteger-generados ([6cd0234](https://github.com/AlbionDraig/guia-de-viajes/commit/6cd02346f507ff89c90d45094ff37ea31baff8c3))
* **salida:** conservar el modo del archivo en la escritura atómica ([71d8a8d](https://github.com/AlbionDraig/guia-de-viajes/commit/71d8a8d8b56909a1726e938c042d874fe845deaf))
* **salida:** escribir los JSON de forma atómica y tolerar uno truncado ([02ba02c](https://github.com/AlbionDraig/guia-de-viajes/commit/02ba02ce7cde224efd2c1893e14636d124a7eccf))
* **salida:** ignorar los temporales de la escritura atómica ([cffcc7e](https://github.com/AlbionDraig/guia-de-viajes/commit/cffcc7e74d23e98ba8dc900b5c290eff9e9d561c))
* **vigilar:** acepta `verificado` como texto ISO y cubre vigilar_* con tests ([7d88824](https://github.com/AlbionDraig/guia-de-viajes/commit/7d88824ee9e4e19acafdcd3609fa8649b05a7645))
* **web:** el lector de pantalla no lee dos veces el trámite ([279032d](https://github.com/AlbionDraig/guia-de-viajes/commit/279032d87f75de1d73cce20ca501adcf103c6bca))
* **web:** el resumen de filtros no se lee dos veces ([65cf654](https://github.com/AlbionDraig/guia-de-viajes/commit/65cf65460a2ed5c8b51564e9d468f896d4773abb))
* **web:** la etiqueta de trámite no desborda la tarjeta ni la celda ([3a4de67](https://github.com/AlbionDraig/guia-de-viajes/commit/3a4de67ef18dbee35ab9eef129bc80fa549e5509))
* **web:** la tarjeta del mapa no desborda y explica el nivel 0 ([97071e8](https://github.com/AlbionDraig/guia-de-viajes/commit/97071e811c4a3abb0c5346a7787bd908018905ce))
* **web:** la tarjeta del mapa se ubica según su alto real ([a3897bc](https://github.com/AlbionDraig/guia-de-viajes/commit/a3897bc3370647a3b85dec6aa213450bfe1bc5bb))
* **web:** la versión corta del trámite no esconde una salvedad ([32a0d3e](https://github.com/AlbionDraig/guia-de-viajes/commit/32a0d3e7fd629d7ee8a20d9e13854b0ea86bc31d))
* **web:** panel de filtros plegable para que no tape el mapa ([d450d5e](https://github.com/AlbionDraig/guia-de-viajes/commit/d450d5ef0501a99e08ae4475495045275f9499e1))
* **web:** panel de filtros plegable para que no tape el mapa ([1d54bab](https://github.com/AlbionDraig/guia-de-viajes/commit/1d54babfcf9d0c56bbfb80d445804ff5077689d7))
* **web:** solo el cuerpo del panel de filtros hace scroll ([d946ef7](https://github.com/AlbionDraig/guia-de-viajes/commit/d946ef788f47aac83e3fd07ecec72cc447386014))


### Documentación

* atribuir la independencia de fuentes también a continue-on-error ([d1673fb](https://github.com/AlbionDraig/guia-de-viajes/commit/d1673fbba1e2e4e0b4e4892492e21f33d1265f88))
* avance de la procedencia de nivel_manual (15/34) ([7293099](https://github.com/AlbionDraig/guia-de-viajes/commit/7293099d2d374775c475c4337fd794a124b646c9))
* avance parcial de la procedencia de nivel_manual ([f920172](https://github.com/AlbionDraig/guia-de-viajes/commit/f920172177a3ce481d133e6d64291b5020b681d6))
* **changelog:** ISO3 de las alertas desde la URL del aviso ([fdde2c0](https://github.com/AlbionDraig/guia-de-viajes/commit/fdde2c056dd732b08fb5a738c04f34ca143e8512))
* comandos con mise/uv, estado de la Fase 1 y ajustes de los hooks ([228ed3d](https://github.com/AlbionDraig/guia-de-viajes/commit/228ed3dd47c6670ff148bc5f3a0dde9a21ff9012))
* comandos de Python con uv run o tareas de mise ([9b40ab7](https://github.com/AlbionDraig/guia-de-viajes/commit/9b40ab7f5c8fe278cce3c54e6315341eee4284a6))
* comandos de Python con uv run o tareas de mise ([e0e04fe](https://github.com/AlbionDraig/guia-de-viajes/commit/e0e04fe95fb5fd2f957bd51b9439a6aae06e16ea))
* cómo registrar la fuente y la fecha de un nivel_manual ([defabe0](https://github.com/AlbionDraig/guia-de-viajes/commit/defabe008b2eba736d0f090eb0ac95ea72a8f8e4))
* documentador usa mise run auditar para las cifras de datos ([886191b](https://github.com/AlbionDraig/guia-de-viajes/commit/886191b1ad06636b1f2ef63e6f528900e04bbd5e))
* documentar que una descarga caída no frena la publicación ([6a60ddd](https://github.com/AlbionDraig/guia-de-viajes/commit/6a60ddde299447e9dc6c1ab7ea8d5f29f56e34c6))
* **gitignore:** aclara que el ignore no evita que Vite copie un temporal ([d1e13d9](https://github.com/AlbionDraig/guia-de-viajes/commit/d1e13d99aff5af536d576b5106ec0ee9a9594efd))
* guías de curaduría al día tras quitar las fechas sin respaldo ([0335413](https://github.com/AlbionDraig/guia-de-viajes/commit/033541384827f2f276dd25cc1c6d3295532be4dc))
* ISO3 de las alertas desde la URL, con el nombre como respaldo ([db55a34](https://github.com/AlbionDraig/guia-de-viajes/commit/db55a342ece7db3500f39fcaa58376cb7ad818f9))
* **operacion:** explicar el issue de alertas repetido si falla el push ([abe64db](https://github.com/AlbionDraig/guia-de-viajes/commit/abe64dbcbf3ea6ff46cc42c5400de6f7d52d65b9))
* piso de cobertura en 75 %, línea base 76 % y entrada en el changelog ([c9c3f60](https://github.com/AlbionDraig/guia-de-viajes/commit/c9c3f608d6882323486bded7de20992fbd873ad6))
* plan de modernización, diagnóstico de datos y capa de IA (Fase 0) ([881f9c5](https://github.com/AlbionDraig/guia-de-viajes/commit/881f9c5d7c88d873dba2f9a065a11be591c85322))
* política de commits y PRs pequeños ([1866ac9](https://github.com/AlbionDraig/guia-de-viajes/commit/1866ac9f4be95c5fbfc4105510bd0422f17e5f12))
* política de commits y PRs pequeños, con aviso de tamaño en CI ([e89b532](https://github.com/AlbionDraig/guia-de-viajes/commit/e89b5326051b8efbfcc6597c05aab4e8274c7bd4))
* registrar la quita de fechas de verificación sin respaldo en costos ([6303544](https://github.com/AlbionDraig/guia-de-viajes/commit/6303544c9cdc474e72d047f6937fc8dc17082fb6))
* **tests:** corrige el comentario sobre la codificación de los hooks ([a36d323](https://github.com/AlbionDraig/guia-de-viajes/commit/a36d323b7f4419554351e4d06c86b5fd138ca58a))
* textos.js y posicion.js en la lista de módulos puros del frontend ([814eb13](https://github.com/AlbionDraig/guia-de-viajes/commit/814eb13701cc18cba936281b98b4271e4286792b))

## [Sin publicar]

### Agregado

- Fase 1: `mise.toml` (versiones y tareas; `mise run check` es la puerta de calidad), `uv` con `uv.lock`, mypy estricto, cobertura con piso (Python 54 %, lógica del frontend 95 %), ESLint 9 con reglas de accesibilidad, Prettier, CodeQL, gitleaks, OpenSSF Scorecard, títulos de PR con Conventional Commits, release-please (apagado) y CODEOWNERS.
- Repositorio publicado en GitHub, sitio en GitHub Pages y primera corrida del cron (2026-11-28).
- `fuente_nivel` y `verificado_nivel` (opcionales) en `data/ciudades.yml` para registrar la procedencia de cada `nivel_manual`; el esquema los rechaza sin `nivel_manual`. El aviso de datos vencidos ahora lista los `nivel_manual` sin `verificado_nivel` o con más de 6 meses (hoy, los 34), y la auditoría cuenta cuántos tienen fecha. No cambia la forma de `datos.json`.

- Plan de acción y modernización por fases en `docs/plan-modernizacion.md`.
- Diagnóstico medido de la base de datos (`docs/datos/diagnostico.md`) y catálogo de fuentes oficiales candidatas (`docs/datos/fuentes.md`).
- Registro de decisiones de arquitectura: ADRs 0001–0011 en `docs/adr/`.
- Arquitectura actual y objetivo (`docs/arquitectura.md`), referencia del contrato de `datos.json` y guías de curaduría, operación y uso de agentes.
- Capa de IA en `.claude/`: 6 agentes especializados, 8 skills (incluida `auditar-datos`, con un script que reproduce el diagnóstico) y 3 hooks (bloqueo de archivos generados en ediciones y comandos de shell, validación de YAML con el esquema real, lint de Python sin modificar el archivo).
- `tests/test_hooks_claude.py`: 47 tests de los hooks y de la heurística de la auditoría; el lint del CI ahora también cubre `.claude/`.
- `CONTRIBUTING.md`, `SECURITY.md` y este changelog.

### Cambiado

- Datos: 15 de los 34 `nivel_manual` tienen procedencia (`fuente_nivel` + `verificado_nivel: 2026-12-01`): las 14 ciudades de EE. UU. (nivel 0 = decisión del catálogo; el Departamento de Estado no publica aviso para EE. UU. ni Puerto Rico) y Guayaquil (nivel 3 = Reconsider Travel al norte de la Av. Portete de Tarqui en el aviso de Ecuador del 2026-08-17). Los niveles no cambian. Pendientes: las 18 de México (el texto oficial al que se pudo acceder, del 2026-05-28, no trae niveles por estado y la página completa responde 403 a la descarga automática) y Galápagos (el aviso no le da nivel propio: hereda el 2 del país frente al 1 curado).
- Datos: las 162 filas de `data/costos.yml` sin fuente pierden la fecha `verificado: 2026-10-03` que estampó la migración (no era una verificación) y pasan a `verificado: null` con una fuente honesta; el aviso `datos-vencidos` las lista como pendientes de curaduría. Las cifras no cambian.
- Dependencias de Python en `pyproject.toml` + `uv.lock` (se eliminan `scripts/requirements*.txt`); la imagen de Docker instala desde el lock.
- Todas las GitHub Actions fijadas por SHA, con permisos mínimos por job; Dependabot agrupa y espera 14 días.
- Código formateado con ruff format y Prettier; saltos de línea LF fijados con `.gitattributes`.
- `AGENTS.md` pasa a ser la instrucción canónica para agentes de IA; `CLAUDE.md` la importa en lugar de duplicarla.
- `.gitignore` versiona `.claude/` salvo `settings.local.json`.

### Corregido

- `fetch_alertas.py` toma el ISO3 del código de la URL del aviso (`destination.<iso3>.html`) antes que del nombre, y lo registra en `iso3_origen`: el feed renombró países (Côte d’Ivoire, Denmark, Republic of Congo…) y el mapa dejaba de pintarlos. Los códigos `x..` del Departamento de Estado (Gaza, Cisjordania, Kosovo) no se aceptan como ISO3.
- En Windows, con la unidad en minúscula (`c:\`), Vitest no recogía ningún test; `web/scripts/vitest.mjs` lo evita.
- Los scripts `vigilar_*.py` del cron ya no ocultan sus fallos con `|| true`.
- Un fallo de `vigilar_*.py` ya no impide publicar el sitio (sigue abriendo el issue `pipeline-fallido`, que indica qué paso falló), y `verificado` como texto (`"2026-05-01"`) ya no rompe el aviso de datos vencidos.
- Una descarga caída (`fetch_*.py`) en el cron ya no impide publicar el sitio: antes el job quedaba en failure, los datos nuevos se commiteaban a `main` y el sitio no se republicaba hasta el día siguiente. Ahora se publica con el último dato bueno de esa fuente y el issue `pipeline-fallido` lista qué pasos fallaron. Si falla `build.py`, el job sigue fallando y no se publica.
- Hooks: salida en UTF-8 (los acentos llegaban como "�"), `validar-datos` usa el `.venv` del proyecto, y el hook de shell ya no confunde flechas `->` o comentarios con redirecciones.
- Documentación: el servicio de Docker Compose que sirve `web/dist/` se llama `prd`, no `sitio`; el de recarga en caliente es `dev`.
- Cron: los avisos de cambio de alerta y de datos vencidos se abren aunque un paso anterior haya fallado; antes, un fallo de `build.py` commiteaba el `alertas.json` nuevo sin abrir el issue `alertas` y el cambio se perdía.
- `guardar_json` escribe de forma atómica (temporal + `os.replace`): un proceso interrumpido ya no deja un JSON truncado en `data/generado/`, y `build.py` cae al respaldo si encuentra uno.

## Commit inicial · 2026-10-03 (`0c3fbca`, sin versión)

- Comparador estático de costos y alertas de viaje desde Bogotá, con pipeline de datos diario.
