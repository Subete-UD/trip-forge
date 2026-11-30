# Guía de Kevin: infra y gobernanza

Para Kevin Tovar (`kevintovar01`) y para el agente de código que corre en su terminal. Es autónoma: no necesitas las otras guías para trabajar. Es temporal y se borra con `trip-forge`.

Rutas que se usan abajo: el repo actual está en `/home/emma/Documents/universidad/trip-forge`; los tres repos nuevos quedan como hermanos en `~/Documents/universidad/grupo-a/` (`trip-forge-crud`, `trip-forge-mid`, `trip-forge-infra`).

**Estado actual.** Los tres repos ya existen en Subete-UD y están subidos. La división del historial ya se corrió desde `origin/main` de `trip-forge` y subió (`docs/guias` no se filtró a crud ni mid). En `main` de cada repo ya están, como primeros commits tuyos, el `README.md` breve, `docs/arquitectura.svg`, `.github/workflows/validar-tarea.yml` y `PULL_REQUEST_TEMPLATE.md`. `main` está protegida en los tres (PR + 1 aprobación, admins incluidos) y todavía sin checks requeridos. Por eso K-02 y K-03 están HECHAS y K-01 casi: faltan los checks requeridos y los campos del Project #2. Las issues viejas #4 a #14 y las cerradas #15 a #23 de `Subete-UD/trip-forge` se transfieren a los repos nuevos (los números cambian); las J-01 a J-10, Y-01 a Y-10 (salvo Y-04 e Y-08, que son issues transferidas) y K-02 a K-05 se crean en el repo dueño. Busca tus tareas siempre así, nunca por números viejos: `ghk issue list -R Subete-UD/trip-forge-infra --assignee @me --label tarea` (`ghk` se define abajo).

## Antes de empezar

**Pregunta pendiente para el profesor.** El enunciado habla del repositorio de cada grupo: la sección 1 dice «Tres grupos, tres servicios» y la sección 10 se titula «Qué debe tener el repositorio de cada grupo (lista de verificación)». Nosotros partimos el código en tres repos. Mensaje sugerido:

> Profesor, el grupo A separó su código en `trip-forge-crud`, `trip-forge-mid` y `trip-forge-infra`, todos en la organización Subete-UD. `trip-forge-infra` es el repo de entrada: README, compose para levantar todo, pruebas de la demostración y el mapa de la lista de la sección 10. ¿Acepta tres repositorios como «el repositorio del grupo», o prefiere uno solo?

Mitigaciones (ya decididas, no las debilites):
- `trip-forge-infra` es el repo de entrada. Su README mapea cada ítem de la sección 10 a un archivo de alguno de los tres repos.
- `trip-forge` (el repo actual) no se borra hasta tener la respuesta. Conserva el historial completo (las issues se transfirieron a los repos nuevos).
- Si la respuesta es que no, se decide con Jhojan y Yader. Como nada se borró y el historial se conserva por rutas, no se pierde trabajo.

Pon la fecha del envío y la respuesta en la issue K-01.

**Cuentas.** Tu `gh` activo hoy es `Emma-tl`. Para todo lo de esta guía actúas como `kevintovar01`, sin exportar nunca `GH_TOKEN` en tu shell ni en el del agente (con `GH_TOKEN` definido `gh auth refresh` se niega a correr):

```bash
# una vez, con GH_TOKEN sin definir (sin esto fallan los gh project)
gh auth switch -u kevintovar01 && gh auth refresh -s project,read:project && gh auth switch -u Emma-tl

# el token vive solo dentro de cada comando; úsalo en lugar de gh cuando debas ser kevintovar01
ghk() { GH_TOKEN="$(gh auth token -u kevintovar01)" gh "$@"; }
ghk api user -q .login        # debe imprimir kevintovar01
git config user.email         # debe imprimir kevinetl01@gmail.com
```

Cuando un comando `gh` de esta guía deba actuar como `kevintovar01`, córrelo como `ghk ...`.

## 1. Rol y repo a cargo

Eres dueño de `trip-forge-infra` y de la gobernanza de los tres repos: creación, etiquetas, plantilla de PR, `validar-tarea.yml`, protección de `main`, Project #2 y el script que dividió el historial (ya corrió). No escribes código de negocio de CRUD ni de MID; los revisas.

Los tres repos de un vistazo:
- `trip-forge-crud` (Jhojan): `cmd/rutas-crud`, `cmd/seed`, `internal/domain`, `internal/app`, `internal/adapters/{http,mongo,mid}`. R-HU1, R-HU2, R-HU3.
- `trip-forge-mid` (Yader): `cmd/rutas-mid`, `internal/domain`, `internal/app`, `internal/adapters/{http,rutascrud,reputacion,ors}` y `internal/adapters/gateway` (cliente HTTP base y tokens; es propuesta de Yader, se puede copiar en cada adaptador si lo prefieres). R-HU4, R-HU5, R-HU6.
- `trip-forge-infra` (tú), nuevo salvo lo que viene del historial:

```
compose.yaml                  # mongo, rutas-crud, rutas-mid (imágenes de GHCR), seed (perfil), reputacion-stub
compose.local.yaml            # override: build.context ../trip-forge-crud y ../trip-forge-mid
.env.example                  # viene de trip-forge; se ajusta en K-04
scripts/clonar.sh             # clona los tres repos como hermanos (nuevo)
scripts/dividir-repos.sh      # copia de docs/guias/scripts/dividir-repos.sh del repo actual
scripts/crear-repos.sh        # copia de docs/guias/scripts/crear-repos.sh
scripts/proteger-repo.sh      # copia de docs/guias/scripts/proteger-repo.sh
reputacion-stub/              # nginx con 12 JSON fijos en perfiles/usr-NN/puntaje (nuevo)
e2e/smoke.sh                  # /health de ambos, GET /rutas (nuevo)
e2e/demo.sh                   # pasos 3, 5, 8, 9, 10, 13 de la demostración, con curl y jq (nuevo)
e2e/reservas-paralelas.sh     # dos PATCH simultáneos por el último cupo: un 200 y un 409 (nuevo)
docs/                         # X1.cluster-subete.md, PROPUESTA-GRUPO-A.md y docs/site (visor OpenAPI)
.github/                      # PULL_REQUEST_TEMPLATE.md y validar-tarea.yml (ya en main, primeros commits tuyos)
README.md                     # repo de entrada: ya existe el breve (K-03); K-08 lo completa
```

Lo que infra perdió en la división: no tiene `api/` (los contratos OpenAPI viven en `../trip-forge-crud/api` y `../trip-forge-mid/api`) ni `cmd/docs` (el servidor Go del visor); `docs/site` sí llegó. El `compose.yaml` heredado es el del monorepo y K-04 lo reescribe.

## 2. Reglas de oro

- Bash y curl a propósito: los scripts de `e2e/` y `scripts/` los lee cualquiera del grupo en un minuto. Empiezan con `set -euo pipefail`, hacen una cosa y verifican con `jq -e` o con el código HTTP. Sin frameworks de prueba.
- Código corto y plano: funciones pequeñas, sin capas extra. Si un script pasa de unas 40 líneas, pártelo.
- Sin secretos en el repo. `.env` y `.env.*` están en `.gitignore` (solo `.env.example` se versiona, con valores vacíos o de ejemplo). `GATEWAY_SECRET`, tokens y claves de ORS viven en el entorno o en GitHub Secrets. Tu agente no lee `.env` (lo bloquea el guard).
- Nada corre contra una nube real. El Mongo de la demo es el contenedor local. Para cualquier prueba que toque AWS usa credenciales desechables (`AWS_ACCESS_KEY_ID=test`, `AWS_SECRET_ACCESS_KEY=test`) y el emulador local `http://localhost:4566`. Las claves reales del despliegue (K-07) las carga la plataforma, no tu terminal.
- Lo que modifica GitHub (`gh api -X PUT`, crear repos, proteger ramas) lo prepara el agente y lo ejecutas tú. Nunca `git push --force`.
- Los repos duplican a propósito `Trazado`, `Punto` y los middlewares de identidad, CORS y error. No hay módulo Go compartido: el enunciado pide despliegue independiente. Si lo ves en una revisión no es descuido; es la decisión.

## 3. Regla de commits

- Un commit por paso verificable: cambias, corres las pruebas o el comando de verificación, haces commit.
- Prohibido acumular veinte commits con la misma fecha y hora. Los commits salen a medida que avanza el trabajo, con tiempo real entre uno y otro.
- Nunca se reescriben ni se inventan fechas: ni `GIT_AUTHOR_DATE`, ni `--date`, ni `rebase` para repartirlos. Tampoco se crean en lote al final.
- Antes de empezar cada sesión: `git config user.email` debe imprimir `kevinetl01@gmail.com`.
- Sin `Co-Authored-By` y sin la línea «Generated with Claude Code», ni en commits ni en PR (regla de repos universitarios). Si tu agente intenta añadirlas, quítalas antes de commitear.
- Mensajes en inglés con prefijo convencional: `feat`, `fix`, `refactor`, `docs`, `ci`, `test`. Ejemplo: `ci: publish images only when the pull request is merged`.
- Un PR por tarea, de 3 a 8 commits, con `Closes #N` en la descripción.
- Excepción de la ola 0 (ya usada): K-02 y K-03 fueron pushes directos antes de proteger `main`, con un commit por paso. Desde que `main` está protegida todo va por PR.

## 4. Tus nueve tareas

El enunciado general (metodología y rúbrica) no está en el repo. Las citas salen de `X1.cluster-subete.md` (enunciado del clúster; hoy vive en `trip-forge-infra`, carpeta `docs/`) y, cuando se indica, de reglas del equipo. Si tienes el enunciado general, pega su texto de metodología en la issue y úsalo en la defensa.

Issues que existían en `Subete-UD/trip-forge` y ahora se transfieren a los repos nuevos (sus números cambian; encuéntralas por título): pipeline (K-06), proteger main (K-01), revisar el PR #1 (K-09), despliegue (K-07), OAuth2 en contratos, script de reservas paralelas (K-05, pasa de Yader a ti), acuerdos con B y C y README (K-08), y estas guías. Lista las tuyas con `ghk issue list -R Subete-UD/trip-forge-infra --assignee @me --label tarea`.

### K-01 Crear los tres repos y la gobernanza (ola 0)

- **Regla del equipo** (`validar-tarea.yml`): «Todo PR hacia main debe enlazar una tarea (issue) del equipo.»
- **Objetivo:** tres repos con etiquetas, plantilla de PR, check `tarea` requerido, `main` protegida y alta en Project #2.
- **Estado:** casi hecha. Hechos los pasos 1 a 4; quedan 5 a 7.
- **Archivos:** `docs/guias/scripts/crear-repos.sh` y `proteger-repo.sh` (en el repo actual); `.github/PULL_REQUEST_TEMPLATE.md` y `.github/workflows/validar-tarea.yml` en cada repo (ya en `main`).
- **Orden (no lo cambies):** primero K-02 y K-03 como pushes directos, después proteger `main`, después exigir los checks. La protección exige PR y habría bloqueado esos pushes.
- **Pasos:**
  1. (hecho) `docs/guias/scripts/crear-repos.sh` creó los repos y dio permiso de escritura a `Jhojan98` y `YeyoDev99`.
  2. (hecho) K-02 y K-03 como pushes directos; workflow y plantilla de PR incluidos entre los primeros commits.
  3. (hecho) `docs/guias/scripts/proteger-repo.sh trip-forge-crud` (y `-mid`, `-infra`): etiquetas y `main` protegida con PR y 1 aprobación, admins incluidos, sin checks requeridos.
  4. Checks requeridos, después de que `validar-tarea` haya corrido una vez en cada repo (un check solo existe tras correr): `proteger-repo.sh trip-forge-crud tarea` (y `-mid`, `-infra`). Por ahora solo `tarea`. `verify` pasa a ser requerido en crud y mid después de que se fusionen J-01 e Y-01 (seguimiento de esta issue), porque el `go.yml` heredado está rojo hasta que cada primer PR lo recorta. Infra no tiene job `verify`: ahí solo se exige `tarea`.
  5. Campos del Project #2: `ghk project field-create 2 --owner Subete-UD --name Requisito --data-type SINGLE_SELECT --single-select-options "R-HU1,R-HU2,R-HU3,R-HU4,R-HU5,R-HU6,Pipeline,Despliegue,Docs,Arquitectura"`, y lo mismo para `Repo` (`crud,mid,infra`).
  6. Termina las transferencias (`ghk issue transfer <N> Subete-UD/<repo-dueño>`): issues #4 a #14 y cerradas `hecho` #15 a #23 del repo viejo; cuentan como trabajo de Jhojan y Yader. Crea en el repo dueño las J-01 a J-10, Y-01 a Y-10 (menos Y-04 e Y-08, que son las transferidas del token con PR #1 y reintento, y de enrutar por el gateway) y K-02 a K-05.
  7. Anota en la issue la fecha del mensaje al profesor y su respuesta.
- **Hecho cuando:** los tres repos tienen protección y una issue con `Closes #N` pasa el check mientras un PR sin enlace falla.
- **Verificación:** `for r in crud mid infra; do gh api repos/Subete-UD/trip-forge-$r/branches/main/protection --jq '.required_pull_request_reviews.required_approving_review_count'; done` imprime `1` tres veces.

### K-02 Dividir el historial por rutas (ola 0) — HECHA

- **Enunciado §2:** «Cada grupo entrega un CRUD y un MID (con al menos dos endpoints), contrato OpenAPI de cada API y consumo de un API de tercero (sección 7).» La propuesta decía lo contrario: «Usar un módulo Go con dos procesos para que cada API tenga su contrato y se pueda desplegar por separado.» Por eso depende de la respuesta del profesor.
- **Objetivo:** tres clones nuevos con el historial filtrado, autores y fechas intactos.
- **Estado:** hecha. Corriste el script desde `origin/main` de `trip-forge` y subiste los tres repos; `docs/guias` no se filtró a crud ni mid.
- **Archivos:** `docs/guias/scripts/dividir-repos.sh` (existe; queda como registro, ver la sección «División del historial»).
- **Pasos:** instalar `git-filter-repo`, correr el script con `!`, revisar cada clon, subir con `push -u origin main` (hecho antes de proteger `main`).
- **Hecho cuando:** los tres repos tienen `main` con historial y Jhojan aparece con sus commits originales.
- **Verificación:** `for r in crud mid infra; do git -C ~/Documents/universidad/grupo-a/trip-forge-$r shortlog -sn --no-merges; done`.

### K-03 README breve y diagrama de los tres repos (ola 0) — HECHA

- **Enunciado §10:** «README con instalación, ejecución, pruebas, ficha del API de tercero, lenguaje y framework, y aportes de cada integrante.»
- **Objetivo:** un README de unas 60 líneas por repo (qué es, diagrama hexagonal, cómo ejecutar y probar, variables de entorno en tabla, endpoints, quién lo mantiene, enlace a infra) y un diagrama por repo. Son los primeros commits y van con tu perfil.
- **Estado:** hecha. Los tres READMEs y los tres `docs/arquitectura.svg` ya están en `main` como tus primeros commits. Solo se actualizan si cambia la arquitectura (por ejemplo, cuando K-04 reescribe el compose); el README de infra lo completa K-08 con la tabla de aportes y el mapa de la sección 10.
- **Archivos:** `README.md` y `docs/arquitectura.svg` en cada repo. El diagrama se hizo con `/diagram-design`, tipo Architecture, máximo 9 nodos.
- **Pasos (para una actualización):** un commit por README y uno por diagrama, por PR.
- **Hecho cuando:** los tres READMEs están en `main` y el SVG se ve en GitHub.
- **Verificación:** `for r in crud mid infra; do wc -l < ~/Documents/universidad/grupo-a/trip-forge-$r/README.md; done` imprime tres números de 60 o menos.

### K-04 Infra: compose, override local, `.env.example`, stub (ola 1)

- **Enunciado §10:** «Variables de entorno para URLs, credenciales y parámetros de negocio, con `.env.example`.» y «`/health` que responde 200.»
- **Objetivo:** `docker compose up -d --wait` levanta Mongo, CRUD, MID y el stub de reputación, sin el grupo B.
- **Archivos:** `compose.yaml` y `.env.example` (heredados del monorepo: se reescriben/ajustan), `compose.local.yaml` y `reputacion-stub/` (nuevos). Punto de partida: el `compose.yaml` heredado en infra, que es el del monorepo.
- **Pasos:**
  1. `compose.yaml` usa imágenes de GHCR para `rutas-crud` y `rutas-mid`, `mongo:8.0` con su healthcheck y `depends_on: service_healthy`. `seed` queda en el perfil `herramientas`, como hoy.
  2. `compose.local.yaml` apunta `build.context` a `../trip-forge-crud` y `../trip-forge-mid`. Los Dockerfiles llegan con K-06, J-09 e Y-10; mientras tanto el override puede montar los repos y usar `go run`, como hace hoy el compose.
  3. `reputacion-stub`: `nginx:alpine` sirviendo `perfiles/usr-NN/puntaje` con `{"puntaje": 4.8, "insignia": "confiable"}` y variantes. Incluye un `en_observacion` y un `nuevo`. Un id desconocido da 404 solo, y eso es lo que el MID espera. Apunta `REPUTACION_URL` al stub.
  4. `.env.example` (heredado) solo con valores de ejemplo; `GATEWAY_SECRET` y claves vacías.
  5. Visor de contratos: `docs/site` llegó a infra, pero `cmd/docs` (su servidor Go) no, y los contratos viven en `../trip-forge-crud/api` y `../trip-forge-mid/api`. Decide: servir `docs/site` con un servidor estático mínimo (por ejemplo `nginx:alpine` montando `docs/site` y los dos `api/` de los repos hermanos) o quitar el servicio `docs` del compose. Anota la decisión en el README.
- **Hecho cuando:** un clon limpio de los tres repos levanta todo con un comando.
- **Verificación:** `docker compose -f compose.yaml -f compose.local.yaml up -d --wait && for p in 8081 8082; do curl -fsS http://127.0.0.1:$p/health; done`.

### K-05 Pruebas e2e de la demostración (ola 3)

- **R-HU2:** «Si dos peticiones simultáneas piden el último cupo, una responde 200 y la otra 409. Prueben esto con un script.»
- **Demo §9, pasos que cubre el grupo A:** paso 3 «`GET /rutas/compatibles` con origen y destino de la semilla | 200, rutas ordenadas, ninguna con conductor `en_observacion`»; paso 8 «Dos reservas simultáneas por el último cupo | Una 201 y una 409»; paso 9 «Reservar una ruta inexistente | 404»; paso 13 «Apagar Pasajeros y reputación y repetir el paso 3 | 503».
- **Objetivo:** tres scripts que prueban la parte del grupo A de la demo, más lo que queda de R-HU1 a R-HU6. Es la issue de reservas paralelas que pasa de Yader a ti.
- **Archivos:** `e2e/smoke.sh`, `e2e/demo.sh`, `e2e/reservas-paralelas.sh` (nuevos).
- **Pasos:** sin Reservas ni gateway en el stack, tradúcelos al CRUD así. Paso 5 (reservar): `PATCH /rutas/ruta-0001/cupos` con `{"delta": -1}` baja `cuposDisponibles` en 1. Paso 9: `PATCH` o `GET` sobre `ruta-9999` da 404. Paso 10 (cancelar): `{"delta": 1}` devuelve el cupo. Paso 13: `docker compose stop reputacion-stub` y repetir la búsqueda da 503 `dependencia_no_disponible`. `smoke.sh` comprueba `/health` de ambos y `GET /rutas` con `jq -e '.total >= 15'`. `demo.sh` suma R-HU1 (un `POST /rutas` con 7 cupos da 400), R-HU3 (`DELETE /rutas/ruta-0004` con `X-Usuario-Id: usr-04` y cupos comprometidos da 409) y R-HU6 (`GET /conductores/usr-01/panel`). La forma exacta de cada respuesta está en `../trip-forge-mid/api/rutas-mid.openapi.yaml` y `../trip-forge-crud/api/rutas-crud.openapi.yaml` (infra no tiene `api/`).
- **Último cupo:** `ruta-0004` queda con 1 de 3 cupos en la semilla (`../trip-forge-crud/cmd/seed/semilla.go`). `reservas-paralelas.sh` lanza dos `curl -X PATCH` con `&`, usa `wait`, junta los códigos y exige `200` y `409`. Al final devuelve el cupo con `delta: 1` para poder repetirlo; si la semilla se niega a recargar, `SEED_FORCE=1`.
- **Hecho cuando:** los tres scripts pasan en un stack limpio y fallan si apagas un servicio.
- **Verificación:** `e2e/smoke.sh && e2e/demo.sh && e2e/reservas-paralelas.sh`; el último imprime `200` y `409`.

### K-06 Plantilla de CI por PR (cierra antes de J-09 e Y-10)

- **Enunciado §10:** «Pipeline por pull request (pruebas al abrirlo, despliegue al fusionar).»
- **Objetivo:** una plantilla de `.github/workflows/ci.yml` y `Dockerfile` que CRUD y MID adoptan sin reescribir. Es la issue transferida «pipeline». J-09 y Y-10 están bloqueadas hasta que esta plantilla exista en `trip-forge-infra`: Jhojan y Yader no pueden leer tu rama local.
- **Archivos:** la base es la rama local `ci/pr-pipeline` de tu clon `/home/emma/Documents/universidad/trip-forge` (no está subida): `git -C /home/emma/Documents/universidad/trip-forge show ci/pr-pipeline:.github/workflows/go.yml` y `...:Dockerfile`. Copia el Dockerfile y el workflow a `docs/plantilla-ci/` en `trip-forge-infra` (nuevo); esa carpeta es la plantilla final que los otros dos adoptan.
- **Pasos:** conserva los tres jobs `verify`, `image`, `publish` y el disparador `pull_request` con tipos `opened, synchronize, reopened, closed`; ningún job usa `push`. Quita la matriz de dos servicios: cada repo publica una imagen (`ghcr.io/${GITHUB_REPOSITORY,,}`). Decide cómo se publica la imagen del seed (segunda imagen del CRUD con `SERVICE=seed`) y déjalo escrito en la plantilla. Quita los pasos que sobran en el MID: Mongo y `swagger-cli` del otro contrato. Comenta en la plantilla qué edita cada dueño.
- **Hecho cuando:** un PR de prueba en CRUD o MID corre `verify` e `image` en verde y, al fusionarlo, `publish` sube la imagen etiquetada con el commit.
- **Verificación:** `docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:latest -color` sobre la plantilla; la prueba real es el PR.

### K-07 Despliegue con Mongo administrado y `/health` (ola 3)

- **Enunciado §10:** «Pipeline por pull request (pruebas al abrirlo, despliegue al fusionar).» Y de la propuesta: «Se usará una instancia administrada si el despliegue lo exige.»
- **Objetivo:** al fusionar, CRUD y MID quedan desplegados y un paso post-merge verifica `/health`. Es la issue transferida «despliegue».
- **Archivos:** job `deploy` y `smoke` añadidos a la plantilla de K-06 y a los workflows de cada repo.
- **Pasos:** bloqueada hasta que el clúster elija plataforma (K-08). Con la plataforma elegida: secretos en GitHub Environments (`MONGODB_URI`, `GATEWAY_SECRET`, `ORS_API_KEY`), nunca en el repo. `GATEWAY_SECRET` queda definida en despliegue: sin ella el rechazo de peticiones sin cabecera queda apagado. El job `smoke` hace `curl -fsS --retry 10 --retry-delay 5 "$URL/health"`.
- **Hecho cuando:** un merge a `main` despliega y el smoke pasa; un `/health` caído pone el job en rojo.
- **Verificación:** `curl -fsS https://<URL pública del CRUD>/health` (la URL la defines tú y la anotas en el README de infra).

### K-08 Acuerdos con B y C y README de entrada (ola 3, conversación desde la ola 1)

- **Enunciado §2:** «Formato de error común, acordado en el repositorio del clúster. Propuesta: `{ "codigo": "sin_cupos", "mensaje": "...", "detalle": {} }`.» **§10:** «Datos semilla coherentes con los de los otros grupos (mismos ids de rutas y perfiles).»
- **Objetivo:** cerrar la lista «Acuerdos pendientes con el clúster» del `README.md` de `trip-forge` (nombres de `X-Usuario-Id` y `X-Cluster-Secret`, tokens y scopes, idempotencia de cupos, ids `ruta-0001..ruta-0015` y `usr-01..usr-12`, enrutamiento de `POST /interno/trazados`) y completar el README de infra: tabla de aportes, ficha de openrouteservice, plataforma y dependencias. Son las issues transferidas «acuerdos con B y C» y «README».
- **Archivos:** `README.md` y `docs/acuerdos.md` (nuevo) en infra.
- **Pasos:** una conversación por tema con B y C, anotar la decisión con fecha en `docs/acuerdos.md`, avisar a Jhojan (CRUD) y Yader (MID) de lo que les toca. El mapa de la lista de la sección 10 apunta cada ítem a su archivo.
- **Hecho cuando:** cada acuerdo tiene fecha y responsable y el README responde a los ocho ítems de la sección 10.
- **Verificación:** `for t in acuerdos README; do ghk issue list -R Subete-UD/trip-forge-infra --state all --search "$t in:title" --json state,title --jq '.[] | .state+" "+.title'; done` imprime `CLOSED ...` para la issue de acuerdos y para la de README (se buscan por título; los números cambiaron al transferirlas).

### K-09 Revisar los PR de Jhojan y Yader (continua)

- **Regla del equipo:** nadie aprueba su propio PR. El revisor por defecto es el siguiente del ciclo Kevin, Jhojan, Yader, Kevin: Jhojan revisa tus PR (los de infra), tú revisas los de Yader (mid) y Yader los de Jhojan (crud). Excepción explícita para que crud también tenga tu revisión: revisas al menos un PR de Jhojan (por ejemplo J-01, que borra código y recorta el CI), y los de CRUD que tocan infra o gobernanza también pasan por ti. Criterio del enunciado §8 (es tarea del líder del gateway, pero aplica igual a los contratos de nuestros PR): «Revisar los pull requests de contratos junto con los grupos consumidores.»
- **Objetivo:** revisiones con comentarios útiles a los PR de Yader en mid y, por la excepción de arriba, a al menos un PR de Jhojan en crud. En infra, tus PR los revisa Jhojan. La issue transferida «revisar el PR #1» es la primera.
- **Pasos:** `gh pr diff N -R ...`, correr el comando de verificación de la tarea del PR, comentar con líneas concretas, aprobar solo si pasa. Revisa que respete `domain <- app <- adapters` y que el `Closes #N` apunte a la tarea correcta.
- **Hecho cuando:** hay una revisión tuya con comentarios en mid y en al menos un PR de crud, y cada PR tuyo de infra se fusionó con la aprobación de Jhojan.
- **Verificación:** `for r in crud mid; do ghk pr list -R Subete-UD/trip-forge-$r --state all --json number,reviews --jq '.[] | select(any(.reviews[]; .author.login == "kevintovar01")) | .number'; done`.

## 5. Flujo Scrumban

Tablero: Project #2, columnas Backlog, Ready, En curso, Revision, Hecho. Sin sprints. Reposición semanal del Ready (lunes), máximo 6 tarjetas. WIP: 2 en curso por persona, 3 en Revision en total. Tomas de Ready, abres PR con `Closes #N`, otro autor revisa, squash.

Todos los `gh` de abajo van como `ghk` (definido en «Cuentas»): el token solo existe dentro de cada comando.

```bash
# Mis tareas abiertas en cada repo
for r in trip-forge-crud trip-forge-mid trip-forge-infra; do
  ghk issue list -R Subete-UD/$r --assignee @me --label tarea
done

# Tablero: número, columna y título (mira la forma con: ... --format json | jq '.items[0]')
gh project item-list 2 --owner Subete-UD --limit 100 --format json \
  | jq -r '.items[] | "\(.content.number)\t\(.status)\t\(.title)"'

# Agregar una issue al tablero
gh project item-add 2 --owner Subete-UD --url https://github.com/Subete-UD/trip-forge-infra/issues/1

# Mover una tarjeta: mover <numero-de-issue> "En curso"
mover() {
  local proj field opt item
  proj=$(gh project view 2 --owner Subete-UD --format json --jq .id)
  field=$(gh project field-list 2 --owner Subete-UD --format json --jq '.fields[] | select(.name=="Status") | .id')
  opt=$(gh project field-list 2 --owner Subete-UD --format json --jq ".fields[] | select(.name==\"Status\") | .options[] | select(.name==\"$2\") | .id")
  item=$(gh project item-list 2 --owner Subete-UD --limit 100 --format json --jq ".items[] | select(.content.number==$1) | .id")
  gh project item-edit --id "$item" --project-id "$proj" --field-id "$field" --single-select-option-id "$opt"
}

# Rama, PR y revisión
git switch -c feat/12-e2e-smoke
gh pr create -R Subete-UD/trip-forge-infra --title "test: add e2e smoke script" --body-file /tmp/pr.md   # el cuerpo incluye "Closes #12"
gh pr list -R Subete-UD/trip-forge-infra --search "review-requested:@me"
gh pr review 7 -R Subete-UD/trip-forge-infra --comment --body "..."
gh pr merge 7 -R Subete-UD/trip-forge-infra --squash   # solo con la aprobación de otro autor
```

Si hay varias tarjetas con el mismo número (cada repo numera aparte), añade al `select` el repositorio de la tarjeta.

## 6. Prompts de arranque para tu agente

Pégalos tal cual al abrir la sesión en el repo de la tarea. Todos empiezan igual.

Prefijo común: «Lee `/home/emma/Documents/universidad/trip-forge/docs/guias/GUIA-KEVIN.md`, secciones 2 y 3, y respétalas: un commit por paso verificable con tiempo real entre ellos, sin fechas manipuladas, sin Co-Authored-By ni Generated with Claude Code, commits en inglés. Antes de empezar confirma `git config user.email` = kevinetl01@gmail.com. No ejecutes comandos que modifiquen GitHub ni reescriban historial: déjamelos listos y yo los corro.»

- **K-01:** «Tarea K-01 de la guía (hecho: repos, protección de `main`; faltan los checks requeridos y los campos del Project #2). Revisa `docs/guias/scripts/proteger-repo.sh`, explícame qué hace cada línea de `gh api` y prepara los pasos 4 y 5 como comandos copiables (solo `tarea` como check requerido por ahora). No los ejecutes.»
- **K-02 (hecha, solo verificación):** «Tarea K-02 ya ejecutada. Con `git -C ~/Documents/universidad/grupo-a/trip-forge-<repo> shortlog -sn --no-merges` en cada clon, confirma que Jhojan conserva sus commits y que `docs/guias` no está en crud ni mid. No ejecutes nada que escriba.»
- **K-03 (hecha, solo si cambia la arquitectura):** «Tarea K-03 ya está hecha: los READMEs y `docs/arquitectura.svg` están en `main`. Si cambió la arquitectura (por ejemplo, el compose de K-04), actualiza el README afectado (60 líneas máximo) y regenera `docs/arquitectura.svg` con `/diagram-design` (Architecture, máximo 9 nodos). Un commit por archivo.»
- **K-04:** «Tarea K-04. Reescribe `compose.yaml` (heredado del monorepo), ajusta `.env.example` y crea `compose.local.yaml` y `reputacion-stub/` según la guía. Decide el visor de contratos: `cmd/docs` no existe en infra y los contratos están en `../trip-forge-crud/api` y `../trip-forge-mid/api`; sirve `docs/site` con un servidor estático mínimo o quita el servicio `docs`. Verifica con el comando de la tarea después de cada servicio añadido y commitea cada paso.»
- **K-05:** «Tarea K-05. Escribe `e2e/smoke.sh`, `e2e/reservas-paralelas.sh` y `e2e/demo.sh`, en ese orden, con bash, curl y jq. Lee `../trip-forge-mid/api/rutas-mid.openapi.yaml` y `../trip-forge-crud/api/rutas-crud.openapi.yaml` para las formas de respuesta. Cada script falla con `exit 1` si una aserción no se cumple. Un commit por script.»
- **K-06:** «Tarea K-06. La base es la rama local `ci/pr-pipeline` del clon `/home/emma/Documents/universidad/trip-forge` (no está subida). Convierte `git -C /home/emma/Documents/universidad/trip-forge show ci/pr-pipeline:.github/workflows/go.yml` y su `Dockerfile` en una plantilla de una sola imagen por repo en `docs/plantilla-ci/` de `trip-forge-infra`. Mantén `pull_request` con `closed`, `merged == true` y `merge_commit_sha`. Valida con actionlint.»
- **K-07:** «Tarea K-07. Con la plataforma ya elegida (te la digo), añade los jobs `deploy` y `smoke` a la plantilla. Los secretos solo como `secrets.*`; nada de valores reales en el repo. Dime qué secretos debo cargar yo.»
- **K-08:** «Tarea K-08. Prepara `docs/acuerdos.md` con una sección por acuerdo pendiente del README de `trip-forge`, con campos Decisión, Fecha, Responsable; y completa el README de infra con la tabla de aportes y el mapa de la sección 10 del enunciado.»
- **K-09:** «Tarea K-09. Revisa el PR N de `<repo>` (mid, o crud si es el PR de la excepción): corre el comando de verificación de su tarea, revisa que `domain` no importe `adapters`, y dame los comentarios por archivo y línea. No apruebes ni publiques nada; yo decido.»

## 7. Lista de defensa

Qué debes poder explicar en vivo y dónde mirarlo.

- **La demo de punta a punta.** Los 13 pasos de `X1.cluster-subete.md` sección 9 y cuáles cubre el grupo A. Mira `e2e/demo.sh` y `e2e/reservas-paralelas.sh`.
- **Por qué `publish` corre solo con `merged == true` y hace checkout de `merge_commit_sha`.** El evento `closed` también ocurre cuando cierran un PR sin fusionar; `merged == true` evita publicar código rechazado. `merge_commit_sha` es el commit que quedó en `main` (en squash, el commit aplastado), así que la imagen es lo que realmente está en `main` y no la punta de la rama del PR. Además `concurrency` cancela `verify` al actualizar el PR pero nunca cancela `publish`. Mira `docs/plantilla-ci/` en infra (base: la rama local `ci/pr-pipeline`).
- **Por qué ningún job usa `push`.** El enunciado pide «pruebas al abrirlo, despliegue al fusionar»; todo pasa por eventos del PR.
- **Por qué la protección exige una aprobación.** Nadie fusiona su propio trabajo sin que otro autor lo haya leído; `enforce_admins` hace que valga también para ti, y `dismiss_stale_reviews` invalida la aprobación si cambia el código. Mira `docs/guias/scripts/proteger-repo.sh`.
- **Cómo funciona `validar-tarea`.** Busca `Closes #N` en el cuerpo del PR y exige issue abierta, con etiqueta `tarea` y responsable. Mira `.github/workflows/validar-tarea.yml`.
- **Por qué los checks se exigen después del primer PR.** Un check solo existe en GitHub después de correr una vez. Mira K-01, paso 4 (por eso el `go.yml` heredado, rojo hasta que J-01 e Y-01 lo recortan, no bloquea nada todavía).
- **Por qué tres repos y qué se duplica a propósito.** Despliegue independiente y dependencias separadas (`mongo-driver` solo en CRUD). Mira la sección «Antes de empezar».
- **Cómo se dividió el historial sin tocar el original.** Clones nuevos desde GitHub, `git filter-repo` sobre las copias. Mira `docs/guias/scripts/dividir-repos.sh` y `git shortlog -sn` de cada repo.
- **Por qué el último cupo da un 200 y un 409.** El CRUD descuenta con una sola escritura condicional en Mongo (disponibilidad y estado juntos); la segunda ya no cumple la condición.
- **Compose:** por qué `depends_on: service_healthy`, por qué `seed` va en un perfil, por qué el stub de reputación existe y qué responde. Mira `compose.yaml`.
- **Secretos:** dónde vive cada uno (`GATEWAY_SECRET`, `ORS_API_KEY`, tokens) y por qué ninguno está en el repo. Mira `.gitignore` y `.env.example`.

## División del historial

Esta sección es registro: la división ya se corrió desde `origin/main` de `trip-forge` y se subió, y `main` está protegida en los tres repos. Repetirla hoy exigiría un PR.

Los comandos que reescriben historial (`git filter-repo`) están bloqueados por tu guard hook en cualquier sesión de agente. Por eso los corres tú, en una terminal, con el prefijo `!` si estás dentro de Claude Code. El agente prepara el comando y revisa el resultado; no lo ejecuta.

Reglas:
- Solo sobre clones nuevos. Nunca sobre `/home/emma/Documents/universidad/trip-forge`. El script clona desde GitHub (`git@github.com:Subete-UD/trip-forge.git`, rama `main`) a `~/Documents/universidad/grupo-a/`, y se niega a correr si el destino ya existe.
- No uses `--force` al subir. Los repos nuevos están vacíos y el primer `push -u origin main` no lo necesita.
- Si algo sale mal, borra tú el clon nuevo y repite. El original no cambia.

```bash
sudo pacman -S git-filter-repo        # aún no está instalado; pide contraseña, córrelo en una terminal aparte
! ~/Documents/universidad/trip-forge/docs/guias/scripts/dividir-repos.sh
git -C ~/Documents/universidad/grupo-a/trip-forge-crud log --oneline | head
git -C ~/Documents/universidad/grupo-a/trip-forge-crud shortlog -sn --no-merges
! git -C ~/Documents/universidad/grupo-a/trip-forge-crud push -u origin main
```

Repite la revisión y el push para `-mid` e `-infra`. El script deja cada clon con tu `user.email` y el remoto de su repo. Los paquetes compartidos (`internal/httpapi`, `clients`, `matching`, `mid`, `rutas`) quedan en CRUD y MID; J-01 e Y-01 los quitan en commits propios. El `go.yml` heredado valida los dos YAML y corre `docker compose config`, y tras la división eso falla en crud y mid: por eso el primer commit de J-01 e Y-01 es `ci: trim the inherited workflow` (valida solo el `api/*.yaml` propio, quita `docker compose config`, conserva `go vet`, `go test` y `go build`). El `.env.example` heredado también lo ajustan ellos (quitan las variables del otro servicio).

## Orden de las olas

- **Ola 0 (hecha, K-01 con pendientes):** K-01, K-02, K-03. Quedan los checks requeridos (`tarea` ya; `verify` tras J-01 e Y-01) y los campos del Project #2.
- **Ola 1 (en paralelo):** J-01 y Y-01 (limpian los repos heredados; su primer commit recorta el CI) y tu K-04. Empieza la conversación de K-08.
- **Ola 2:** cada repo hace dominio, luego app, luego adaptadores. Tú revisas (K-09) y cierras K-06 antes de que J-09 e Y-10 la necesiten: están bloqueadas hasta que `docs/plantilla-ci/` exista en infra.
- **Ola 3:** contratos, CI, README, e2e y despliegue: K-05, K-07, K-08 (cierre) y la adopción de la plantilla en cada repo.
- **Transversal:** K-09 durante todas las olas.

Cuando termines una ola, avisa en el grupo antes de reponer el Ready del lunes.
