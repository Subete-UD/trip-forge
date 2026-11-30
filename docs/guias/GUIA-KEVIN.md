# Guía de Kevin Tovar: trip-forge-infra y gobernanza

> Guía temporal. **No borren el repo viejo `trip-forge` hasta que salgan las notas finales**: ahí vive
> todo el historial anterior (Jhojan y Yader) y el profesor puede revisarlo.

## Estado actual

- Los tres repos nuevos (`trip-forge-crud`, `trip-forge-mid`, `trip-forge-infra`) arrancaron con **un solo
  commit y solo el `README.md`**. El código no está en ellos: se **porta** desde el repo viejo.
- El repo de referencia es `Subete-UD/trip-forge` en el commit **`2cbae04`** (congelado). Los números de
  línea que verás en las tareas son de ese commit. No lo edites ni lo borres.
- Portar significa leer el código de referencia, entender qué hace y reescribirlo en la estructura
  hexagonal del repo nuevo, con tus propios commits. No es copiar y pegar carpetas.

## Antes de empezar: pregunta para el profesor

El enunciado (secciones 1 y 10) habla del **repositorio de cada grupo**. Nosotros tenemos tres repos más el viejo.
Pregúntale por escrito: *¿se aceptan tres repositorios (crud, mid, infra) y el repo viejo con el historial anterior,
o prefiere uno solo?* Mientras responde, `trip-forge-infra` es el repo de entrada y su README mapea la lista de
verificación de la sección 10. **El repo viejo no se borra** hasta tener la respuesta y las notas.

## Primer paso

```bash
git clone git@github.com:Subete-UD/trip-forge-infra.git
git clone https://github.com/Subete-UD/trip-forge.git trip-forge-referencia
git -C trip-forge-referencia checkout 2cbae04
git -C trip-forge-infra config user.email "kevinetl01@gmail.com"
gh issue list -R Subete-UD/trip-forge-infra --assignee @me --label tarea
```

Los dos clones quedan hermanos: desde `trip-forge-infra` el código de referencia está en `../trip-forge-referencia`.

## 1. Rol y repo a cargo

Eres dueño de `trip-forge-infra` (compose, pruebas e2e de la demostración, README de entrada del grupo) y de la gobernanza de los tres repos: workflows de PR, protección de `main`, tablero. Revisas los PRs de Yader. Historias que pruebas de punta a punta: R-HU1 a R-HU6.

```text
compose.yaml            mongo, rutas-crud, rutas-mid (imágenes de GHCR), seed (perfil herramientas)
compose.local.yaml      override: construye desde ../trip-forge-crud y ../trip-forge-mid
.env.example
reputacion-stub/        nginx con JSON estático del servicio de reputación
scripts/clonar.sh       clona los tres repos como hermanos
e2e/smoke.sh            /health de ambos servicios
e2e/demo.sh             pasos de la demostración que tocan este grupo
e2e/reservas-paralelas.sh   dos PATCH simultáneos por el último cupo: un 200 y un 409
docs/plantilla-ci/      plantilla de CI y Dockerfile que adoptan crud y mid
docs/acuerdos.md        acuerdos del clúster
README.md               repo de entrada del grupo
```

Reglas de esta parte: bash y curl a propósito (código que cualquiera lee en un minuto), nada en el repo con secretos y nada que corra contra una nube real (credenciales de prueba y emuladores locales).

## 2. Cómo se porta una tarea

1. **Lee** las fuentes que indica la tarea (archivo y líneas) y sus pruebas, en el repo de referencia.
2. **Explica con tus palabras**, en la descripción del PR, qué hace ese código y por qué. Si no puedes
   explicarlo, no lo has entendido todavía y lo vas a tener que defender.
3. **Porta primero las pruebas** y luego el código que las hace pasar.
4. **Reescribe** en la estructura destino. Copiar una función corta está bien; copiar un archivo entero sin
   entenderlo, no. Simplifica donde puedas.
5. Un commit por paso verificable (ver la regla de commits) y un PR por tarea.
6. Si el código de referencia tiene un defecto, no lo copies: arréglalo y anótalo en el PR.

## 3. Regla de commits

Esta regla la pidió Kevin y se revisa en cada PR.

- Un commit por paso verificable: cambias algo, corres las pruebas del paquete tocado, commiteas.
- Los commits salen a medida que avanza el trabajo, con tiempo real entre uno y otro. **Prohibido acumular
  veinte commits con la misma fecha y hora.**
- Nunca reescribas ni falsees fechas: nada de `GIT_AUTHOR_DATE`, `GIT_COMMITTER_DATE`, `--date` ni `rebase`
  para repartir commits. Tampoco se crean en lote al final de la tarea.
- Antes de cada sesión revisa que `git config user.email` sea el tuyo.
- **Sin trailer `Co-Authored-By` y sin la línea "Generated with ..."** en commits ni en PRs, sea cual sea
  la herramienta que uses. El check `sin-coautor` rechaza el PR. Díselo a tu agente al arrancar.
- Mensajes en inglés con prefijo convencional: `feat`, `fix`, `refactor`, `docs`, `ci`, `test`.
- Un PR por tarea, con 3 a 8 commits, y `Closes #N` en la descripción.

## 4. Reglas de oro

- Dependencias hacia adentro: `adapters` usa `app`, `app` usa `domain`. Los puertos (interfaces) los
  declara `app`, no los adaptadores. `domain` no importa `net/http`, `chi`, `mongo-driver` ni `os.Getenv`.
- Código corto y plano: funciones pequeñas, sin generics ni capas extra, sin interfaces sin consumidor.
- Identificadores en español como el dominio (`Ruta`, `CuposDisponibles`, `AjustarCupos`).
- Comenta solo el porqué (una carrera, un límite del enunciado), no lo que el código ya dice.
- Contrato, handler y prueba van en el mismo cambio.
- `go fmt ./...`, `go vet ./...` y `go test -race ./...` en verde antes de cada commit.
- Secretos y tokens solo por entorno; nunca en logs, contratos ni commits.
- Coordenadas GeoJSON `[longitud, latitud]`; fechas de salida en UTC.

## Scripts y herramientas

En `docs/guias/scripts/` del repo viejo:

- `crear-repos.sh`, `proteger-repo.sh` (con `ADMIN_BYPASS=1`) y `restaurar-issues.py`: se usaron para crear los repos.
- `tareas.py`, `generar_guias.py` y `aplicar_tareas.py`: generan estas guías y las issues desde una sola fuente.
- La división del historial por rutas se descartó: los repos nuevos arrancan con un solo commit y el script se quitó.

Usa el token de `kevintovar01` solo dentro de cada comando (`GH_TOKEN=$(gh auth token -u kevintovar01) gh ...`),
nunca exportado en la sesión del agente.

## Orden de trabajo (olas)

1. **Ola 0:** K-01 y K-05 (gobernanza y plantilla de CI); J-01 y Y-01 (esqueletos).
2. **Ola 1:** J-02 a J-04 y Y-02 a Y-04 (contrato, dominio y casos de uso); K-02 y K-03.
3. **Ola 2:** adaptadores y HTTP de cada servicio (J-05 a J-07, Y-05 a Y-09); K-04.
4. **Ola 3:** contratos con alcances, semilla, CI, README, e2e y despliegue (J-08 a J-10, Y-10 a Y-12, K-06 a K-10).

## 5. Tus tareas K-01 a K-11

Cada tarea es una issue en `Subete-UD/trip-forge-infra` y un PR. Las citas son del enunciado (`X1.cluster-subete.md`, en el repo viejo). Los números de línea son del commit `2cbae04`.


### K-01. Restaurar gobernanza en los tres repos: validar-tarea, plantilla de PR y sin-coautor

- **Qué es:** Los repos se recrearon con solo el README y perdieron los workflows de gobernanza.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `.github/workflows/validar-tarea.yml` y `.github/PULL_REQUEST_TEMPLATE.md` (rama `ci/validar-tarea` o `main` del repo viejo)
  - `.github/workflows/sin-coautor.yml` (PR #28 del repo viejo, rama `ci/sin-coautor`)
- **Destino (nuevo):** los tres archivos en cada uno de los tres repos
- **Pasos:**
  1. Copia los tres archivos a crud, mid e infra.
  2. `validar-tarea` exige `Closes #N` con una issue abierta, con etiqueta `tarea` y responsable. `sin-coautor` rechaza commits con `Co-Authored-By`.
  3. Prueba cada check una vez con un PR que falle a propósito.
- **Hecho cuando:** Un PR sin `Closes #N` queda en rojo. Un PR con un commit con `Co-Authored-By` queda en rojo.
- **Verifica con:** `gh pr checks <n>`

### K-02. Diagramas de arquitectura en el README de cada repo

- **Qué es:** Los READMEs ya existen; falta el diagrama hexagonal que se perdió al recrear los repos.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `docs/guias/diagramas/arquitectura-crud.svg`, `arquitectura-mid.svg`, `arquitectura-infra.svg` (repo viejo, rama `main`)
  - `docs/guias/scripts/hacer_diagramas.py` (generador)
- **Destino (nuevo):** `docs/arquitectura.svg` en cada repo y la línea `![...](docs/arquitectura.svg)` en su README
- **Pasos:**
  1. Copia cada SVG a su repo y enlázalo en el README.
  2. Si la arquitectura cambia durante la reescritura, regenera el diagrama (skill `diagram-design`).
- **Hecho cuando:** Los tres READMEs muestran su diagrama en GitHub.
- **Verifica con:** `abrir cada README en GitHub`

### K-03. Compose del grupo, .env.example y stub de reputación

- **Qué es:** infra levanta todos los servicios en local para las pruebas e2e.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `compose.yaml` (124 líneas): `mongo` (`mongo:8.0`, volumen `mongo-data`, healthcheck con `mongosh`), `rutas-crud` (:8081), `rutas-mid` (:8082, `extra_hosts host.docker.internal`), `docs` (:8090), `seed` (perfil `herramientas`)
  - `.env.example` (60 líneas)
  - `docs/site` y `cmd/docs/main.go` (visor OpenAPI; opcional)
- **Destino (nuevo):** `compose.yaml`, `compose.local.yaml`, `.env.example`, `reputacion-stub/` y `scripts/clonar.sh` en infra
- **Pasos:**
  1. `compose.yaml` con mongo, rutas-crud, rutas-mid y seed usando las imágenes de GHCR (`ghcr.io/subete-ud/trip-forge-crud:main` y `...-mid:main`).
  2. `compose.local.yaml` como override que construye desde `../trip-forge-crud` y `../trip-forge-mid`.
  3. Stub de reputación: un nginx con JSON estático para `GET /perfiles/{id}/puntaje`, con perfiles de las 15 rutas semilla, para que el MID funcione sin el grupo B.
  4. Visor OpenAPI (opcional): sirve `docs/site` con las dos especificaciones de los repos hermanos.
- **Hecho cuando:** `docker compose up -d` deja los servicios sanos.
- **Verifica con:** `docker compose config --quiet && docker compose up -d`

### K-04. Pruebas e2e: smoke y demostración

- **Requisito** (R-HU4): "Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor."
- **Qué es:** La demostración del enunciado se repite con scripts de bash y curl, fáciles de leer.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Sección 9 del enunciado (`X1.cluster-subete.md` del repo viejo, `docs`/raíz)
  - `cmd/seed/semilla.go:160-174` `consultaDemo` y `ventanaDemo` (la consulta que imprime la semilla)
- **Destino (nuevo):** `e2e/smoke.sh`, `e2e/demo.sh`
- **Pasos:**
  1. `smoke.sh`: `/health` de ambos servicios y un `GET /rutas`.
  2. `demo.sh`: los pasos de la demostración que tocan este grupo: rutas compatibles ordenadas y sin `en_observacion` (R-HU4, R-HU5), cupo que baja en uno con `PATCH delta: -1` (R-HU2), 404 por ruta inexistente, cupo devuelto al cancelar, panel del conductor (R-HU6) y reputación caída que da 503.
  3. Los pasos de Reservas se simulan con `PATCH` directo al CRUD.
- **Hecho cuando:** Los dos scripts pasan contra el compose local.
- **Verifica con:** `e2e/smoke.sh && e2e/demo.sh`

### K-05. Plantilla de CI por PR: verify, image y publish

- **Qué es:** El enunciado exige que todo corra en pull requests, sin `push`: pruebas, lint de contratos y construcción de imagen al abrir o actualizar el PR; despliegue y `/health` al fusionar.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Rama local `ci/pr-pipeline` del clon de Kevin (`f08a6ef`, no está en GitHub): `.github/workflows/go.yml`, `Dockerfile`, `.dockerignore`
  - Comando: `git -C ~/Documents/universidad/trip-forge show ci/pr-pipeline:.github/workflows/go.yml`
- **Destino (nuevo):** `docs/plantilla-ci/ci.yml`, `docs/plantilla-ci/Dockerfile`, `docs/plantilla-ci/README.md` en infra
- **Pasos:**
  1. Workflow con `pull_request` (opened, synchronize, reopened, closed) y sin `push`.
  2. Jobs: `verify` (gofmt, `go mod verify`, validación del contrato, vet, `go test -race` con Mongo 8, build), `image` (construye sin publicar) y `publish` (solo con `merged == true`, checkout de `merge_commit_sha`, GHCR con etiqueta del commit y `main`).
  3. Dockerfile multi-stage sin `ARG SERVICE` (un servicio por repo), distroless, nonroot, `HTTP_ADDR=:8080`.
  4. Documenta cómo adoptarla en un repo: qué cambiar (nombre del contrato, imagen).
- **Hecho cuando:** J-10 y Y-12 pueden adoptarla copiando el archivo.
- **Verifica con:** `revisar la plantilla con un PR de prueba`

### K-06. Checks requeridos en main de los tres repos

- **Qué es:** `main` ya exige PR y una aprobación. Falta exigir los checks cuando sus workflows hayan corrido al menos una vez.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `docs/guias/scripts/proteger-repo.sh` (repo viejo)
- **Destino (nuevo):** protección de `main` con `tarea` y `verify` requeridos en crud y mid; `tarea` en infra
- **Pasos:**
  1. Cuando haya corrido un PR por repo, ejecuta `ADMIN_BYPASS=1 ./proteger-repo.sh <repo> tarea verify`.
  2. En infra solo `tarea`: no tiene job `verify`.
- **Hecho cuando:** Un PR en rojo no se puede fusionar.
- **Verifica con:** `gh api repos/Subete-UD/<repo>/branches/main/protection`

### K-07. Desplegar CRUD y MID con Mongo administrado y prueba de humo /health

- **Qué es:** El enunciado exige despliegue automático al fusionar y un `curl` a `/health` como prueba de humo.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Plantilla de K-05 (job `publish`)
- **Destino (nuevo):** job de despliegue en la plantilla y README con la plataforma elegida
- **Pasos:**
  1. Elegir plataforma con el clúster y justificarla en el README.
  2. Mongo administrado que soporte el índice `2dsphere` sobre un `LineString` y la actualización condicional.
  3. `GATEWAY_SECRET` y los secretos de cliente como secretos de la plataforma, no en el repo.
  4. Despliegue en `pull_request: closed` con `merged == true`, seguido de `curl` a `/health`.
- **Hecho cuando:** Los dos servicios responden `/health` en la URL pública. Un PR fusionado despliega y el job falla si `/health` no responde.
- **Verifica con:** `curl -fsS <url>/health`
- **Ojo:** Bloqueada hasta que el clúster elija plataforma.

### K-08. Script de dos reservas en paralelo por el último cupo

- **Requisito** (R-HU2): "Como sistema de reservas, quiero descontar un cupo de forma atómica para no vender de más."
- **Qué es:** El paso 8 de la demostración pide dos reservas simultáneas por el último cupo: una debe dar 200 y la otra 409.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/mongorutas/repositorio.go:243-451` `AjustarCupos` y `ajuste` (la garantía vive en el CRUD)
  - `test/integration/cupos_test.go` (cómo se prueba hoy)
- **Destino (nuevo):** `e2e/reservas-paralelas.sh`
- **Pasos:**
  1. Con la semilla cargada, deja una ruta con un solo cupo.
  2. Lanza dos `PATCH .../cupos` con `delta: -1` a la vez (`&` y `wait` en bash).
  3. Imprime el estado de cada respuesta.
- **Hecho cuando:** El script imprime un 200 y un 409 `sin_cupos` de forma repetible.
- **Verifica con:** `e2e/reservas-paralelas.sh`

### K-09. Cerrar los acuerdos del clúster con los grupos B y C

- **Qué es:** Hay puntos abiertos con los otros grupos que afectan la demostración conjunta.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Sección 2 del enunciado (reglas del clúster) y sección 8 (líder del gateway)
- **Destino (nuevo):** `docs/acuerdos.md` en infra
- **Pasos:**
  1. Ids de la semilla compartidos con B y C.
  2. Nombres finales de las cabeceras y formato de error `{codigo, mensaje, detalle}`.
  3. Alcance `rutas:leer` para el MID Rutas (lo pide Y-10).
  4. Deja cada acuerdo escrito y con fecha.
- **Hecho cuando:** Acuerdos confirmados por los líderes de los otros grupos y escritos en `docs/acuerdos.md`.
- **Verifica con:** `leer docs/acuerdos.md`

### K-10. README de entrada: aportes, ficha de openrouteservice, plataforma y dependencias

- **Qué es:** La rúbrica pide documentación completa y la sustentación evalúa el aporte individual.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `README.md` de infra y la sección 10 del enunciado (lista de verificación)
- **Destino (nuevo):** `README.md` de infra
- **Pasos:**
  1. Tabla de aportes por integrante (apunta al repo viejo para el historial anterior: `Subete-UD/trip-forge`).
  2. Ficha de openrouteservice: límites, costo, autenticación, atribución, comportamiento ante fallas y por qué se eligió.
  3. Plataforma de despliegue y una línea por dependencia.
- **Hecho cuando:** README con las secciones, revisado por otro integrante.
- **Verifica con:** `revisión de otro integrante`

### K-11. Revisar los PRs de Yader en trip-forge-mid

- **Qué es:** La revisión cruzada es parte de la metodología y se evalúa.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - PRs de `trip-forge-mid`
- **Destino (nuevo):** comentarios de revisión en los PRs de Yader
- **Pasos:**
  1. Revisa cada PR de Yader: lee el diff, corre las pruebas y deja comentarios concretos (no solo aprobar).
  2. Revisa también al menos un PR de Jhojan, como excepción al ciclo, para que crud no quede sin revisor de Kevin.
- **Hecho cuando:** Cada PR de Yader tiene una revisión tuya con comentarios sobre el código.
- **Verifica con:** `gh pr list -R Subete-UD/trip-forge-mid`


## 6. Flujo Scrumban

- Tablero: https://github.com/orgs/Subete-UD/projects/2 (Backlog, Ready, En curso, Revisión, Hecho).
- Máximo **2 tareas en curso** por persona. Toma la siguiente de Ready cuando termines una.
- Rama `feat/<n>-<slug>`, PR con `Closes #N`, revisión de otra persona (ciclo Kevin → Jhojan → Yader → Kevin) y squash.
- Nadie aprueba su propio PR. Aprobar es el botón **Approve**; un comentario no cuenta.

```bash
gh issue list -R Subete-UD/trip-forge-infra --assignee @me --label tarea
gh pr create --fill --body "Closes #N"
```

## 7. Prompts de arranque para tu agente

Pega primero el **prompt base** y luego el de la tarea que vas a hacer.

**Prompt base**
```text
Trabajo en trip-forge-infra (Go, hexagonal: domain <- app <- adapters). El repo solo tiene README; el código de referencia está en ../trip-forge-referencia (commit 2cbae04). Reglas: portar entendiendo, no copiar carpetas; un commit por paso verificable con tiempo real entre commits; nunca fechas falsas; mensajes en inglés; sin Co-Authored-By ni 'Generated with'; identidad de git = la mía; go vet y go test -race en verde antes de cada commit.
```

**K-01**
```text
Tarea K-01 de trip-forge-infra: Restaurar gobernanza en los tres repos: validar-tarea, plantilla de PR y sin-coautor. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: .github/workflows/validar-tarea.yml, .github/PULL_REQUEST_TEMPLATE.md, .github/workflows/sin-coautor.yml, ci/sin-coautor. Reescríbelo en los tres archivos en cada uno de los tres repos respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Copia los tres archivos a crud, mid e infra. (2) `validar-tarea` exige `Closes #N` con una issue abierta, con etiqueta `tarea` y responsable. `sin-coautor` rechaza commits con `Co-Authored-By`. (3) Prueba cada check una vez con un PR que falle a propósito. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: gh pr checks <n>.
```

**K-02**
```text
Tarea K-02 de trip-forge-infra: Diagramas de arquitectura en el README de cada repo. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: docs/guias/diagramas/arquitectura-crud.svg, arquitectura-mid.svg, docs/guias/scripts/hacer_diagramas.py. Reescríbelo en `docs/arquitectura.svg` en cada repo y la línea `![...](docs/arquitectura.svg)` en su README respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Copia cada SVG a su repo y enlázalo en el README. (2) Si la arquitectura cambia durante la reescritura, regenera el diagrama (skill `diagram-design`). Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: abrir cada README en GitHub.
```

**K-03**
```text
Tarea K-03 de trip-forge-infra: Compose del grupo, .env.example y stub de reputación. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: compose.yaml, mongo, .env.example, docs/site, cmd/docs/main.go. Reescríbelo en `compose.yaml`, `compose.local.yaml`, `.env.example`, `reputacion-stub/` y `scripts/clonar.sh` en infra respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `compose.yaml` con mongo, rutas-crud, rutas-mid y seed usando las imágenes de GHCR (`ghcr.io/subete-ud/trip-forge-crud:main` y `...-mid:main`). (2) `compose.local.yaml` como override que construye desde `../trip-forge-crud` y `../trip-forge-mid`. (3) Stub de reputación: un nginx con JSON estático para `GET /perfiles/{id}/puntaje`, con perfiles de las 15 rutas semilla, para que el MID funcione sin el grupo B. (4) Visor OpenAPI (opcional): sirve `docs/site` con las dos especificaciones de los repos hermanos. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: docker compose config --quiet && docker compose up -d.
```

**K-04**
```text
Tarea K-04 de trip-forge-infra: Pruebas e2e: smoke y demostración. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: X1.cluster-subete.md, docs, cmd/seed/semilla.go:160-174, consultaDemo. Reescríbelo en `e2e/smoke.sh`, `e2e/demo.sh` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `smoke.sh`: `/health` de ambos servicios y un `GET /rutas`. (2) `demo.sh`: los pasos de la demostración que tocan este grupo: rutas compatibles ordenadas y sin `en_observacion` (R-HU4, R-HU5), cupo que baja en uno con `PATCH delta: -1` (R-HU2), 404 por ruta inexistente, cupo devuelto al cancelar, panel del conductor (R-HU6) y reputación caída que da 503. (3) Los pasos de Reservas se simulan con `PATCH` directo al CRUD. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: e2e/smoke.sh && e2e/demo.sh.
```

**K-05**
```text
Tarea K-05 de trip-forge-infra: Plantilla de CI por PR: verify, image y publish. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: ci/pr-pipeline, f08a6ef, git -C ~/Documents/universidad/trip-forge show ci/pr-pipeline:.github/workflows/go.yml. Reescríbelo en `docs/plantilla-ci/ci.yml`, `docs/plantilla-ci/Dockerfile`, `docs/plantilla-ci/README.md` en infra respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Workflow con `pull_request` (opened, synchronize, reopened, closed) y sin `push`. (2) Jobs: `verify` (gofmt, `go mod verify`, validación del contrato, vet, `go test -race` con Mongo 8, build), `image` (construye sin publicar) y `publish` (solo con `merged == true`, checkout de `merge_commit_sha`, GHCR con etiqueta del commit y `main`). (3) Dockerfile multi-stage sin `ARG SERVICE` (un servicio por repo), distroless, nonroot, `HTTP_ADDR=:8080`. (4) Documenta cómo adoptarla en un repo: qué cambiar (nombre del contrato, imagen). Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: revisar la plantilla con un PR de prueba.
```

**K-06**
```text
Tarea K-06 de trip-forge-infra: Checks requeridos en main de los tres repos. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: docs/guias/scripts/proteger-repo.sh. Reescríbelo en protección de `main` con `tarea` y `verify` requeridos en crud y mid; `tarea` en infra respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Cuando haya corrido un PR por repo, ejecuta `ADMIN_BYPASS=1 ./proteger-repo.sh <repo> tarea verify`. (2) En infra solo `tarea`: no tiene job `verify`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: gh api repos/Subete-UD/<repo>/branches/main/protection.
```

**K-07**
```text
Tarea K-07 de trip-forge-infra: Desplegar CRUD y MID con Mongo administrado y prueba de humo /health. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: publish. Reescríbelo en job de despliegue en la plantilla y README con la plataforma elegida respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Elegir plataforma con el clúster y justificarla en el README. (2) Mongo administrado que soporte el índice `2dsphere` sobre un `LineString` y la actualización condicional. (3) `GATEWAY_SECRET` y los secretos de cliente como secretos de la plataforma, no en el repo. (4) Despliegue en `pull_request: closed` con `merged == true`, seguido de `curl` a `/health`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: curl -fsS <url>/health.
```

**K-08**
```text
Tarea K-08 de trip-forge-infra: Script de dos reservas en paralelo por el último cupo. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/mongorutas/repositorio.go:243-451, AjustarCupos, test/integration/cupos_test.go. Reescríbelo en `e2e/reservas-paralelas.sh` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Con la semilla cargada, deja una ruta con un solo cupo. (2) Lanza dos `PATCH .../cupos` con `delta: -1` a la vez (`&` y `wait` en bash). (3) Imprime el estado de cada respuesta. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: e2e/reservas-paralelas.sh.
```

**K-09**
```text
Tarea K-09 de trip-forge-infra: Cerrar los acuerdos del clúster con los grupos B y C. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: . Reescríbelo en `docs/acuerdos.md` en infra respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Ids de la semilla compartidos con B y C. (2) Nombres finales de las cabeceras y formato de error `{codigo, mensaje, detalle}`. (3) Alcance `rutas:leer` para el MID Rutas (lo pide Y-10). (4) Deja cada acuerdo escrito y con fecha. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: leer docs/acuerdos.md.
```

**K-10**
```text
Tarea K-10 de trip-forge-infra: README de entrada: aportes, ficha de openrouteservice, plataforma y dependencias. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: README.md. Reescríbelo en `README.md` de infra respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Tabla de aportes por integrante (apunta al repo viejo para el historial anterior: `Subete-UD/trip-forge`). (2) Ficha de openrouteservice: límites, costo, autenticación, atribución, comportamiento ante fallas y por qué se eligió. (3) Plataforma de despliegue y una línea por dependencia. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: revisión de otro integrante.
```

**K-11**
```text
Tarea K-11 de trip-forge-infra: Revisar los PRs de Yader en trip-forge-mid. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: trip-forge-mid. Reescríbelo en comentarios de revisión en los PRs de Yader respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Revisa cada PR de Yader: lee el diff, corre las pruebas y deja comentarios concretos (no solo aprobar). (2) Revisa también al menos un PR de Jhojan, como excepción al ciclo, para que crud no quede sin revisor de Kevin. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: gh pr list -R Subete-UD/trip-forge-mid.
```

## 8. Lista de defensa

Responde en voz alta antes de mirar el archivo. Si te falta el mecanismo, abre la fuente.

- **¿Por qué el job `publish` corre solo con `merged == true` y hace checkout de `merge_commit_sha`?**
  Para publicar exactamente lo que quedó en `main` al fusionar, no lo que había en la rama del PR.
- **¿Qué exige la protección de `main` y por qué tú puedes saltarla?**
  PR con una aprobación y checks; `enforce_admins` está apagado a propósito para el admin.
- **¿Dónde vive el historial anterior y por qué no se borra el repo viejo?**
  `Subete-UD/trip-forge`: los commits de Jhojan y Yader; el profesor puede ajustar la nota con ese historial.
- **¿Cómo se prueba la demostración sin el gateway ni los otros grupos?**
  `e2e/demo.sh` con el stub de reputación y `PATCH` directo al CRUD.
- **¿Qué falla en un PR sin `Closes #N`?**
  El check `tarea` (`validar-tarea.yml`).
