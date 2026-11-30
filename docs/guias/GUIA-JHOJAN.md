# Guía de Jhojan: `trip-forge-crud`

Para Jhojan Aragón (GitHub `Jhojan98`) y para el agente de código que corres en tu terminal (Claude Code
u otro). Si eres el agente: lee esta guía entera antes de tocar nada y respeta las secciones 2 y 3.

Las rutas de archivo con "viejo -> nuevo" parten del repo actual `Subete-UD/trip-forge`. Si una ruta dice
"nuevo", no existe todavía: la creas tú en esa tarea.

## Primer paso

El repo `Subete-UD/trip-forge-crud` ya existe y está subido: Kevin ya dividió el historial (script `docs/guias/scripts/dividir-repos.sh` del repo viejo) y subió el resultado desde `origin/main` de `trip-forge`, así que `docs/guias` no está en tu repo. Tú no corres nada de esa división ni tocas el repo viejo. En `main` ya están, como primeros commits de Kevin, el `README.md` breve, `docs/arquitectura.svg`, `.github/workflows/validar-tarea.yml` y `PULL_REQUEST_TEMPLATE.md`. `main` está protegida (PR + 1 aprobación, admins incluidos).

```bash
git clone git@github.com:Subete-UD/trip-forge-crud.git
cd trip-forge-crud
git config user.email          # debe ser el tuyo; si no, corrígelo antes de commitear
git shortlog -sn               # debes verte con tus commits originales
go build ./... && go test ./...
gh issue list -R Subete-UD/trip-forge-crud --assignee @me --label tarea   # tus tareas; nunca las busques por números viejos
```

Las issues del repo viejo se transfirieron a los repos nuevos y sus números cambiaron. El repo ya trae tus commits originales (publicar, cupos atómicos, editar y cerrar). Tu primera acción es la tarea J-01.

El repo nace con restos del MID (`internal/httpapi/mid.go`, `internal/mid`, `internal/matching` y compañía) y con el `.github/workflows/go.yml` heredado, que valida los dos YAML y corre `docker compose config`: tras la división eso falla porque ya no existen `api/rutas-mid.openapi.yaml` ni `compose.yaml`. Por eso el CI está rojo en todo PR hasta que el primer commit de J-01 lo recorta. J-01 limpia todo esto.

## 1. Rol y repo a cargo

Eres dueño de `Subete-UD/trip-forge-crud`: la API CRUD de rutas y la única pieza que habla con MongoDB.
Cubres tres historias del enunciado (`X1.cluster-subete.md`, hoy en `trip-forge-infra`, carpeta `docs/`, sección 4.1): R-HU1 publicar, R-HU2 descontar
cupos de forma atómica y R-HU3 editar o cerrar.

- Yader es dueño de `trip-forge-mid` (búsqueda y panel); Kevin de `trip-forge-infra` (compose, e2e, README del grupo).
- El MID te llama por HTTP (`GET /rutas`); tú llamas al MID una sola vez: `POST /interno/trazados`.
- No existe módulo Go compartido. `identidad`, CORS y el JSON de error se duplican entre repos a propósito.
- Tus PRs los revisa Yader (Kevin además revisa al menos uno por excepción, K-09). Tú revisas los de Kevin.

Mapa de paquetes (la regla es `domain <- app <- adapters`; solo `cmd/rutas-crud/main.go` conoce a todos):

```
cmd/rutas-crud/main.go          composición: lee config, crea adaptadores, arranca HTTP
cmd/seed/                       carga las 15 rutas de demostración (se queda en este repo)
internal/domain/                nuevo. Ruta, Trazado, Punto, Estado, validaciones R-HU1, cierre R-HU3, errores
internal/app/                   nuevo. Casos de uso + puertos.go (AlmacenRutas, GeneradorTrazado)
internal/adapters/http/         chi, DTO, error {codigo,mensaje,detalle}, X-Cluster-Secret, CORS, /health
internal/adapters/mongo/        persistencia, índice 2dsphere, AjustarCupos atómico
internal/adapters/mid/          nuevo. Cliente de POST /interno/trazados
internal/config/                nuevo. Struct Config leída de variables de entorno
internal/arquitectura_test.go   nuevo. Falla si se rompe la regla de dependencias
api/rutas-crud.openapi.yaml     contrato
```

Los nombres de paquete se conservan (`httpapi`, `mongorutas`) aunque el directorio cambie: así no chocan con
`net/http` ni con el driver `mongo`.

## 2. Reglas de oro

- Dependencias: `domain <- app <- adapters`. `domain` no importa nada de `adapters`, `net/http`, `chi`,
  `mongo-driver` ni `os.Getenv`. `app` no importa `adapters`.
- Los puertos (interfaces) los declara `internal/app` en `puertos.go`, no el adaptador que los implementa.
- Código corto y plano: funciones pequeñas, sin generics, sin capas ni "managers" extra, sin interfaces que
  tengan una sola implementación y ningún consumidor.
- Identificadores en español como el dominio actual (`Ruta`, `CuposDisponibles`, `AjustarCupos`).
- Sin comentarios que repitan el código. Comenta solo el porqué (una carrera, un límite del enunciado).
- No toques un contrato (`api/rutas-crud.openapi.yaml`) sin tocar sus pruebas, ni al revés: contrato,
  handler y prueba van en el mismo cambio.
- `go fmt ./...`, `go vet ./...` y `go test -race ./...` en verde antes de cada commit.
- `internal/arquitectura_test.go` (nace en J-09) debe quedar siempre en verde.
- Secretos y tokens solo por entorno; nunca en logs, contratos ni commits.
- Las coordenadas son GeoJSON `[longitud, latitud]` y las fechas de salida van en UTC.

## 3. Regla de commits

Esta regla la pidió Kevin y se revisa en cada PR.

- Un commit por paso verificable: cambias algo, corres los tests del paquete tocado, commiteas. Si no
  puedes decir qué prueba confirma el commit, el paso es demasiado grande o está mal cortado.
- Los commits salen a medida que avanza el trabajo, con tiempo real entre uno y otro. Prohibido acumular
  veinte commits con la misma fecha y hora.
- Nunca reescribas ni falsees fechas: nada de `GIT_AUTHOR_DATE`, `GIT_COMMITTER_DATE`, `--date`, ni `rebase`
  para repartir commits. Tampoco se crean en lote al final de la tarea.
- Antes de empezar cada sesión: `git config user.email` debe ser el tuyo. Si el agente va a commitear, es
  esa identidad la que firma.
- Sin trailer `Co-Authored-By` y sin la línea "Generated with Claude Code" en commits ni en PRs (regla de
  repos universitarios). Dile esto a tu agente al arrancar.
- Mensajes en inglés, prefijo convencional: `feat`, `fix`, `refactor`, `docs`, `ci`, `test`.
  Ejemplos: `refactor: move internal/rutas to internal/domain`, `test: cover the two-requests-for-last-seat race`.
- Un PR por tarea, con 3 a 8 commits, y `Closes #N` en la descripción.

## 4. Tus tareas J-01 a J-10

Cada tarea es una issue en `Subete-UD/trip-forge-crud` y un PR. Orden recomendado: J-01 a J-06 en
secuencia (cada una compila sobre la anterior), J-07 y J-08 en cualquier momento después de J-04,
J-09 y J-10 al final. WIP máximo: 2 tareas en curso a la vez. J-09 queda bloqueada por K-06 (Kevin publica la plantilla de CI en `trip-forge-infra`, `docs/plantilla-ci/`): hasta que exista, no abras ese PR.

Las citas son del enunciado (`X1.cluster-subete.md`, sección 4.1) y, donde la tarea no es una historia de
usuario, de `AGENTS.md` del repo.

### J-01. Repo nuevo desde el historial

- **Requisito** (`AGENTS.md`): "El CRUD es el único dueño de MongoDB." El CRUD no debe enlazar nada del MID.
- **Objetivo:** que `trip-forge-crud` compile solo con lo del CRUD, tenga su propio nombre de módulo y su CI en verde.
- **Archivos:**
  - Cambia: `go.mod` (módulo `github.com/git-init-ud/trip-forge` -> `github.com/Subete-UD/trip-forge-crud`)
    y todos los imports internos.
  - `.github/workflows/go.yml` (heredado): valida solo `api/rutas-crud.openapi.yaml`, quita `docker compose config`
    y conserva `go vet`, `go test` y `go build`. Es el primer commit: sin él, todo PR sale en rojo.
  - `.env.example` (heredado, no es nuevo): ajústalo; quita las variables del MID (`ORS_*`, `REPUTACION_*`,
    `RUTAS_*`, `RADIO_M` y similares) y deja las del CRUD.
  - Borra los directorios completos `internal/mid` e `internal/matching` (con sus pruebas): son del MID, y
    `internal/mid` importa `clients/rutas.go` y `clients/reputacion.go`, así que `go build` se rompe si
    borras esos dos archivos antes.
  - Borra lo del MID si vino en el historial filtrado: `internal/httpapi/mid.go`,
    `internal/httpapi/mid_solicitudes.go`, `internal/httpapi/server_mid.go`, `internal/httpapi/trazados.go`
    (es el handler `POST /interno/trazados` del MID; Yader lo conserva en su repo), sus `*_test.go`,
    `internal/clients/reputacion.go`, `internal/clients/rutas.go` y sus pruebas, `test/integration/mid_*_test.go`.
  - `internal/clients/vial.go`: deja solo `GeneradorVial` y `ClienteGeneradorMID`; borra `ClienteORS`
    (openrouteservice es del MID). J-06 mueve lo que queda.
  - `errores.go` y `rutas.go` en `internal/httpapi` usan `clients.ErrNoDisponible`; ese error queda por ahora.
- **Pasos:**
  1. Recorta `go.yml` como se describe arriba. Commit `ci: trim the inherited workflow`.
  2. `go mod edit -module github.com/Subete-UD/trip-forge-crud` y reescribe los imports. Commit `refactor: rename module to trip-forge-crud`.
  3. Borra primero `internal/mid` e `internal/matching`, luego el resto de lo del MID; corre `go build ./...` y arregla lo que se rompa. Commit `refactor: drop MID code from the CRUD repo`.
  4. Quita `ClienteORS` de `vial.go` y su prueba. Commit `refactor: drop the openrouteservice client`.
  5. `go mod tidy` (el driver de Mongo se queda, chi también). Commit `refactor: tidy go.mod`.
  6. Ajusta `.env.example`. Commit `docs: keep only CRUD variables in .env.example`.
- **Hecho cuando:** `go build ./...` y `go test ./...` pasan, `internal/mid` e `internal/matching` ya no existen, el CRUD no enlaza `matching` ni `mid` y el PR muestra el workflow en verde.
- **Verificación:**
  ```bash
  go build ./... && go vet ./... && go test ./... && test ! -d internal/mid && test ! -d internal/matching && ! go list -deps ./cmd/rutas-crud | grep -E 'matching|internal/mid'
  ```

### J-02. `internal/domain`

- **Requisito R-HU1:** "Como conductor, quiero publicar mi ruta con horario, cupos y precio para ofrecer mi
  viaje. Rechaza `cuposTotales` menor a 1 o mayor a 6, precio negativo, salida en el pasado y trazados con
  menos de 2 puntos (400)."
- **Requisito R-HU3:** "Cerrar una ruta con reservas confirmadas responde 409."
- **Objetivo:** el modelo y las reglas puras viven en `domain`, sin HTTP ni Mongo.
- **Archivos (viejo -> nuevo, con `git mv`, y `package domain`):**
  - `internal/rutas/ruta.go` -> `internal/domain/ruta.go`
  - `internal/rutas/creacion.go` -> `internal/domain/creacion.go` (validaciones R-HU1)
  - `internal/rutas/actualizacion.go` -> `internal/domain/actualizacion.go`
  - `internal/rutas/cierre.go` -> `internal/domain/cierre.go` (regla de cierre R-HU3: `ValidarCierre`)
  - `internal/rutas/cupos.go`, `errores.go`, `listado.go` -> `internal/domain/` con el mismo nombre
  - los `*_test.go` de `internal/rutas/` viajan con su archivo.
- **Pasos:**
  1. `git mv` de todo y `package domain`; actualiza imports (`rutas.` -> `domain.`) en los demás paquetes. Commit `refactor: move internal/rutas to internal/domain`.
  2. Renombra el tipo `LineString` a `Trazado` (el plan lo llama así; deja la constante `TipoLineString`, es el valor GeoJSON). Commit `refactor: rename LineString to Trazado`.
  3. Revisa que `domain` no importe nada de afuera salvo la biblioteca estándar. Si algo se cuela, sácalo. Commit `refactor: keep domain free of external imports`.
  4. Si falta cubrir una regla (salida igual al instante actual, 7 cupos, trazado de 1 punto), agrega la prueba. Commit `test: cover R-HU1 boundaries`.
- **Hecho cuando:** `internal/rutas` ya no existe y todas las pruebas de dominio pasan desde `internal/domain`.
- **Verificación:**
  ```bash
  go test ./internal/domain/... && ! go list -deps ./internal/domain | grep -E 'net/http|chi|mongo|adapters'
  ```

### J-03. `internal/app`: casos de uso y puertos

- **Requisitos:** R-HU1, R-HU2 y R-HU3 (textos en J-02 y J-04).
- **Objetivo:** sacar la lógica de los handlers y dejarla en casos de uso testeables sin red.
- **Archivos (todos nuevos en `internal/app/`):** `puertos.go`, `publicar.go`, `obtener.go`, `listar.go`,
  `editar.go`, `cerrar.go`, `cupos.go` y pruebas con un almacén en memoria.
  - `AlmacenRutas`: hoy vive en `internal/httpapi/rutas.go` línea 16 (es la violación que corriges).
    Se mueve a `internal/app/puertos.go` con los mismos seis métodos.
  - `GeneradorTrazado`: reemplaza a `clients.GeneradorVial` (`internal/clients/vial.go` línea 23):
    `Generar(ctx, origen, destino domain.Punto) (domain.Trazado, error)`.
  - Error `ErrTrazadoNoDisponible` en `app`, en lugar de `clients.ErrNoDisponible`.
  - La lógica sale de los handlers: `crearRuta` (generar trazado, `ValidarSinTrazado`, `Nueva`, `Crear`),
    `actualizarRuta` (`Validar`, `Actualizar`), `cerrarRuta`, `ajustarCupos`.
- **Pasos:**
  1. Crea `puertos.go` con las dos interfaces. Commit `feat: declare AlmacenRutas and GeneradorTrazado ports in app`.
  2. `PublicarRuta` con su prueba (incluye el camino con trazado generado y el camino con `generador == nil`). Commit `feat: add PublicarRuta use case`.
  3. `ObtenerRuta` y `ListarRutas`. Commit `feat: add read use cases`.
  4. `EditarRuta`, `CerrarRuta`. Commit `feat: add EditarRuta and CerrarRuta use cases`.
  5. `AjustarCupos` (valida delta con `domain.ValidarDelta`, delega al almacén). Commit `feat: add AjustarCupos use case`.
  - Una struct pequeña (`almacen`, `generador`, `ahora func() time.Time`) con un método por caso. Nada más.
- **Hecho cuando:** los casos de uso se prueban sin HTTP ni Mongo y `app` solo importa `domain`.
- **Verificación:**
  ```bash
  go test -race ./internal/app/... && ! go list -deps ./internal/app | grep -E 'adapters|net/http|mongo'
  ```

### J-04. `adapters/mongo`

- **Requisito R-HU2:** "Como sistema de reservas, quiero descontar un cupo de forma atómica para no vender
  de más. `PATCH` con `delta: -1` cuando `cuposDisponibles` es 0 responde 409 `sin_cupos`. Si dos peticiones
  simultáneas piden el último cupo, una responde 200 y la otra 409. Prueben esto con un script. Cuando los
  cupos llegan a 0, la ruta pasa a `llena`; al devolver un cupo vuelve a `abierta`."
- **Objetivo:** el repositorio implementa `app.AlmacenRutas`, crea el índice 2dsphere y demuestra la carrera
  del último cupo contra Mongo real.
- **Archivos:**
  - `internal/mongorutas/repositorio.go` -> `internal/adapters/mongo/repositorio.go` (`package mongorutas`):
    `AsegurarIndices()` (índice `trazado_2dsphere`) y `AjustarCupos()` con `ajuste()` ya existen.
  - `internal/mongorutas/repositorio_test.go` -> `internal/adapters/mongo/repositorio_test.go`.
  - Prueba nueva con Mongo real: `internal/adapters/mongo/cupos_test.go` (nuevo), que se omite si falta
    `MONGODB_TEST_URI`. La versión por HTTP que ya existe es `test/integration/cupos_test.go`
    (`TestDosSolicitudesPorElUltimoCupo`); esa se queda y se ajusta en J-05.
  - `cmd/rutas-crud/main.go`: cambia la aserción `var _ httpapi.AlmacenRutas = (*mongorutas.Repositorio)(nil)`
    por `var _ app.AlmacenRutas = ...`.
- **Pasos:**
  1. `git mv` y actualiza imports a `domain`. Commit `refactor: move mongorutas to adapters/mongo`.
  2. Compila contra el puerto con la aserción en `main.go`. Commit `refactor: assert the mongo repository implements app.AlmacenRutas`.
  3. Prueba de índices: tras `AsegurarIndices` existe `trazado_2dsphere`. Commit `test: assert the 2dsphere index exists`.
  4. Prueba de carrera: ruta con 1 cupo, dos goroutines llaman `AjustarCupos(id, -1)`; exactamente una devuelve `nil`
     y la otra `domain.ErrSinCupos`; el documento queda con 0 cupos y estado `llena`. Commit `test: two concurrent requests for the last seat`.
- **Hecho cuando:** la prueba de carrera pasa 20 veces seguidas con `-race` contra Mongo real.
- **Verificación:**
  ```bash
  docker run -d --rm --name mongo-test -p 127.0.0.1:27017:27017 mongo:8.0
  MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test -race -count=20 ./internal/adapters/mongo/...
  docker rm -f mongo-test
  ```

### J-05. `adapters/http`

- **Requisito R-HU1:** "Rechaza `cuposTotales` menor a 1 o mayor a 6, precio negativo, salida en el pasado y
  trazados con menos de 2 puntos (400)."
- **Requisito R-HU2:** "`PATCH` con `delta: -1` cuando `cuposDisponibles` es 0 responde 409 `sin_cupos`."
- **Requisito R-HU3:** "Cerrar una ruta con reservas confirmadas responde 409."
- **Objetivo:** capa HTTP delgada: decodifica, llama a un caso de uso de `app`, traduce errores.
- **Archivos (viejo -> nuevo; `package httpapi`):**
  - `internal/httpapi/rutas.go` -> `internal/adapters/http/rutas.go` (los handlers llaman a `app`, no al almacén)
  - `internal/httpapi/solicitudes.go` -> `internal/adapters/http/solicitudes.go`
  - `internal/httpapi/errores.go` -> `internal/adapters/http/errores.go` (error `{codigo,mensaje,detalle}`)
  - `internal/httpapi/identidad.go` -> `internal/adapters/http/identidad.go` (`X-Cluster-Secret`, `X-Usuario-Id`)
  - `internal/httpapi/cors.go`, `middleware.go`, `server.go` -> `internal/adapters/http/` (`/health` está en `server.go`)
  - sus pruebas: `rutas_test.go`, `server_test.go`, `main_test.go`, `cors_test.go`, `cors_router_test.go`
  - `internal/config/config.go` (nuevo): `Config` con `HTTP_ADDR`, `MONGODB_URI`, `MONGODB_DB`, `MID_URL`,
    `MID_TIMEOUT_MS`, `GATEWAY_SECRET`, `CORS_ORIGINS`, hoy dispersas entre `cmd/rutas-crud/main.go` y los paquetes.
  - `test/integration/{main,crud_helpers,crud_listado,crud_edicion,cupos}_test.go`: ajusta imports.
    Los `mid_*_test.go` ya los quitaste en J-01.
- **Pasos:**
  1. `git mv` y arregla imports. Commit `refactor: move httpapi to adapters/http`.
  2. Los handlers reciben el caso de uso en vez de `AlmacenRutas`; `errores.go` traduce `domain.Err*` y `app.ErrTrazadoNoDisponible`. Commit `refactor: handlers call app use cases`.
  3. Quita de `errores.go` y `rutas.go` toda referencia a `clients`. Commit `refactor: drop the clients dependency from the HTTP adapter`.
  4. Crea `internal/config/config.go` y úsalo desde `cmd/rutas-crud/main.go`. Commit `feat: load configuration from the environment in internal/config`.
  5. Verifica que 400, 403, 404, 409 conservan sus códigos (`solicitud_invalida`, `no_autorizado`, `no_encontrada`,
     `sin_cupos`, `cupos_excedidos`, `ruta_cerrada`, `reservas_activas`). Commit `test: pin error codes of the CRUD contract`.
- **Hecho cuando:** ningún handler importa `adapters/mongo` ni `domain` más allá de tipos de entrada y salida, y las
  57 pruebas de `httpapi` pasan en la nueva ubicación.
- **Verificación:**
  ```bash
  go test -race ./internal/adapters/http/... && MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test -race ./test/integration/...
  ```

### J-06. `adapters/mid`

- **Requisito R-HU1:** "Rechaza ... trazados con menos de 2 puntos (400)." Cuando el conductor pide trazado
  automático, el CRUD debe validar el LineString que devuelve el MID antes de guardarlo.
- **Objetivo:** el cliente de `POST /interno/trazados` vive en un adaptador y cumple el puerto `app.GeneradorTrazado`.
- **Archivos:**
  - `internal/clients/vial.go` (`ClienteGeneradorMID`, `NuevoClienteGeneradorMID`) -> `internal/adapters/mid/cliente.go`
  - la parte de `internal/clients/vial_test.go` que prueba ese cliente -> `internal/adapters/mid/cliente_test.go`
  - de `internal/clients/clientes.go` copia solo lo que use el cliente (propagación de `X-Request-Id`, plazo, cierre
    del cuerpo). Después `internal/clients/` se borra entera.
  - `cmd/rutas-crud/main.go`: recompone con `config.Config`, el repositorio, el cliente MID y `app`.
- **Pasos:**
  1. `git mv` del cliente y su prueba, adaptado a `domain.Punto` y `domain.Trazado`. Commit `refactor: move the MID client to adapters/mid`.
  2. Aserción `var _ app.GeneradorTrazado = (*ClienteGeneradorMID)(nil)`. Commit `refactor: implement the GeneradorTrazado port`.
  3. Borra `internal/clients/`. Commit `refactor: remove the clients package`.
  4. `main.go` compone todo y sigue por debajo de ~60 líneas. Commit `refactor: compose the service in main`.
- **Hecho cuando:** `internal/clients` no existe, el CRUD arranca y `POST /rutas` con `generarTrazado: true` sigue
  respondiendo igual contra un MID de prueba.
- **Verificación:**
  ```bash
  go test -race ./internal/adapters/mid/... && test ! -d internal/clients && go build ./cmd/rutas-crud
  ```

### J-07. `cmd/seed` con las 15 rutas

- **Requisito R-HU1:** "Se cargan 15 rutas semilla en una zona de la ciudad, acordadas con Reservas."
- **Objetivo:** la semilla usa el dominio nuevo y sigue siendo repetible sin duplicar rutas.
- **Archivos:** `cmd/seed/main.go`, `sembrar.go`, `semilla.go` y sus `*_test.go`. Cambian los imports a
  `internal/domain` y `internal/adapters/mongo`. Los ids (`ruta-0001` a `ruta-0015`) y los conductores (`usr-01`...)
  están acordados con el clúster: no los cambies sin hablar con Kevin (acuerdos K-08).
- **Pasos:**
  1. Actualiza imports. Commit `refactor: point the seed at domain and adapters/mongo`.
  2. Revisa que `semilla_test.go` exija exactamente 15 rutas, ids con prefijo `ruta-` y trazados válidos según
     `domain`. Si alguna de esas comprobaciones falta, agrégala. Commit `test: pin the 15 seed routes`.
  3. Prueba la guarda `SEED_FORCE`: revisa en `sembrar.go` qué hace hoy (sin la variable la semilla se niega a recargar
     si ya hay rutas; con `SEED_FORCE=1` recarga, y Kevin la usa en sus pruebas e2e) y fija ese comportamiento con una prueba.
     Commit `test: cover SEED_FORCE guard`.
- **Hecho cuando:** `go run ./cmd/seed` dos veces seguidas deja exactamente 15 rutas.
- **Verificación:**
  ```bash
  go test ./cmd/seed/... && MONGODB_URI=mongodb://127.0.0.1:27017 go run ./cmd/seed && MONGODB_URI=mongodb://127.0.0.1:27017 go run ./cmd/seed
  ```

### J-08. OpenAPI: OAuth2 y alcances (parte CRUD de la issue de OAuth2 en contratos)

- **Requisito** (`AGENTS.md`): "En operaciones de negocio, verifica identidad, propietario, scopes y cabecera del
  gateway según el contrato acordado."
- **Objetivo:** el contrato declara cómo se autentica cada operación y qué 401 y 403 puede devolver.
- **Archivos:** `api/rutas-crud.openapi.yaml`. Hoy declara solo `securitySchemes.clusterSecret` (apiKey en
  `X-Cluster-Secret`, línea ~451) y un `security:` global (línea 31). Agrega el esquema `oauth2` con flujo
  `clientCredentials`, alcances por operación (propuesta: `rutas:leer` para `GET`, `rutas:escribir` para
  `POST`/`PUT`/`DELETE` y también para `PATCH .../cupos`, que es lo que usa Reservas; son los alcances del
  enunciado, no inventes otros; Kevin los confirma con el clúster en K-08) y responses `401` y `403` donde falten (`PUT` y `DELETE` ya traen 401 y 403).
- **Pasos:**
  1. Define `oauth2` y los alcances en `components.securitySchemes`. Commit `docs: declare the oauth2 clientCredentials scheme`.
  2. Aplica `security` por operación. Commit `docs: assign scopes per operation`.
  3. Completa 401 y 403 y verifica que el código de cada uno coincida con `errores.go` (`no_autorizado` es 403). Commit `docs: document 401 and 403 responses`.
- **Hecho cuando:** el contrato valida y cada operación nombra su alcance. El servicio no verifica el token (lo hace
  el gateway); eso queda escrito en la descripción del esquema.
- **Verificación:**
  ```bash
  npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml
  ```

### J-09. Test de arquitectura, Dockerfile y CI

- **Requisito** (`AGENTS.md`): "Mantén `cmd/` pequeño." y "Mantén el cálculo de distancias y ranking independiente
  de HTTP y Mongo." En el CRUD, lo equivalente: el dominio no sabe de HTTP ni de Mongo.
- **Objetivo:** que la regla de dependencias falle en CI si alguien la rompe, y que el servicio se construya como imagen.
- **Archivos (todos nuevos salvo el workflow):**
  - `internal/arquitectura_test.go`: recorre los paquetes con `go list -deps -f` (o `go/build`) y falla si `domain`
    importa `adapters`, `net/http`, `go-chi/chi` o `mongo-driver`, o si `app` importa `adapters`.
  - `Dockerfile` (nuevo): parte del `Dockerfile` de la plantilla de Kevin y compila `./cmd/rutas-crud`
    (build multi-etapa con `golang:1.27` y una imagen final mínima).
  - `.github/workflows/go.yml` (existe, ya recortado en J-01): reemplázalo por la plantilla de CI que Kevin publica en
    `trip-forge-infra`, carpeta `docs/plantilla-ci/` (K-06: jobs `verify`, `image`, `publish`). Ajusta la ruta del
    contrato a `api/rutas-crud.openapi.yaml` y deja los pasos propios del CRUD (Mongo).
  - **Bloqueada por K-06:** el Dockerfile y el workflow salen de esa plantilla. Hasta que Kevin la publique, haz solo
    el paso 1 y no abras el PR.
- **Pasos:**
  1. Test de arquitectura con un caso que falle a propósito (importa `net/http` en un `domain` de prueba) para ver que detecta. Commit `test: enforce the dependency rule between domain, app and adapters`.
  2. Dockerfile desde la plantilla. Commit `ci: add the service Dockerfile`.
  3. Workflow desde la plantilla. Commit `ci: adopt the per-PR pipeline template`.
- **Hecho cuando:** el test de arquitectura está en verde, `docker build` termina y el PR muestra el job `verify` verde.
- **Verificación:**
  ```bash
  go test -count=1 -run Arquitectura ./internal/ && docker build -t trip-forge-crud .
  ```

### J-10. README breve

- **Requisito:** no hay historia del enunciado. Criterio del plan: máximo unas 60 líneas.
- **Objetivo:** que alguien nuevo entienda y levante el CRUD en un minuto.
- **Archivos:** `README.md`. Kevin ya dejó en `main` el README breve y el diagrama hexagonal (K-03 hecha); tú completas:
  qué es, cómo ejecutar y probar, tabla de variables de entorno (`HTTP_ADDR`, `MONGODB_URI`, `MONGODB_DB`, `MID_URL`,
  `MID_TIMEOUT_MS`, `GATEWAY_SECRET`, `CORS_ORIGINS`, `MONGODB_TEST_URI`), endpoints (`/health`, `GET/POST /rutas`,
  `GET/PUT/DELETE /rutas/{id}`, `PATCH /rutas/{id}/cupos`), quién lo mantiene, enlace a `trip-forge-infra`, y una
  nota de que `identidad`, CORS y el JSON de error están duplicados a propósito.
- **Pasos:** un commit para estructura y comandos (`docs: add run and test instructions`), otro para la tabla de
  variables (`docs: document environment variables`), otro para endpoints y enlaces (`docs: list endpoints and owners`).
- **Hecho cuando:** cada variable del README existe en el código y cada comando del README funciona copiado tal cual.
- **Verificación:**
  ```bash
  wc -l README.md && for v in HTTP_ADDR MONGODB_URI MONGODB_DB MID_URL MID_TIMEOUT_MS GATEWAY_SECRET CORS_ORIGINS; do grep -rq "$v" cmd internal || echo "falta $v"; done
  ```

## 5. Flujo Scrumban

- Tablero: Project #2 (https://github.com/orgs/Subete-UD/projects/2). Columnas: Backlog, Ready, En curso, Revision, Hecho.
- Tomas una tarjeta de **Ready**, nunca de Backlog. **WIP 2**: máximo dos tareas tuyas en curso. Máximo 3 PRs en
  Revisión entre los tres. Kevin repone el Ready cada lunes con un máximo de 6 tarjetas.
- Rama `feat/<n>-slug` (por ejemplo `feat/31-domain`), PR con `Closes #N`, squash al aprobar. Nadie aprueba su propio PR.
- El revisor por defecto es el siguiente en el ciclo Kevin -> Jhojan -> Yader -> Kevin. **Yader revisa tus PRs; tú
  revisas los de Kevin.** Responde los comentarios con commits nuevos, no reescribas lo ya revisado.

Comandos:

```bash
# ver tus issues abiertas
gh issue list --repo Subete-UD/trip-forge-crud --assignee @me --label tarea --state open
gh issue view <N> --repo Subete-UD/trip-forge-crud

# empezar una tarea
git switch main && git pull --ff-only
git switch -c feat/<N>-<slug>

# abrir el PR cuando la tarea cumple su criterio de hecho
git push -u origin feat/<N>-<slug>
gh pr create --repo Subete-UD/trip-forge-crud --base main \
  --title "feat: <resumen en inglés>" \
  --body "Closes #<N>" \
  --reviewer YeyoDev99

# seguir el PR
gh pr list --repo Subete-UD/trip-forge-crud --author Jhojan98
gh pr checks <PR> --repo Subete-UD/trip-forge-crud

# revisar un PR de Kevin
gh pr checkout <PR> --repo Subete-UD/trip-forge-<repo>
gh pr review <PR> --repo Subete-UD/trip-forge-<repo> --comment --body "<comentario concreto>"
```

Mover tarjetas, si el Project no lo hace solo al abrir el PR (requiere `gh auth refresh -s project` una vez):

```bash
gh project item-list 2 --owner Subete-UD --format json
gh project field-list 2 --owner Subete-UD
gh project item-edit --id <ITEM_ID> --project-id <PROJECT_ID> \
  --field-id <STATUS_FIELD_ID> --single-select-option-id <OPTION_ID>
```

El cuerpo del PR lleva solo `Closes #N` y, si ayuda, una lista corta de qué cambió y cómo lo verificaste. Nada de
"Generated with Claude Code".

## 6. Prompts de arranque para tu agente

Pega primero el **bloque común** una vez por sesión, y luego el prompt de la tarea.

Bloque común:

```text
Trabajas en trip-forge-crud (Go, chi, MongoDB), API CRUD de rutas. Arquitectura hexagonal: domain <- app <- adapters;
cmd/rutas-crud/main.go es lo único que conoce a todos. Los puertos los declara internal/app/puertos.go. domain no
importa adapters, net/http, chi ni mongo-driver. Código corto y plano: funciones pequeñas, sin generics, sin capas
extra, identificadores en español como el dominio actual, sin comentarios que repitan el código. No cambies un
contrato sin tocar su prueba. Regla de commits: un commit por paso verificable (cambia, corre los tests del paquete,
commitea); nunca varios commits en lote al final; no uses GIT_AUTHOR_DATE, --date ni rebase para tocar fechas; antes
de empezar confirma que git config user.email es el de Jhojan; mensajes en inglés con prefijo feat, fix, refactor,
docs, ci o test; sin Co-Authored-By ni "Generated with Claude Code"; un PR por tarea con 3 a 8 commits y "Closes #N".
No ejecutes git push ni gh pr create: dime cuándo la tarea está lista y lo hago yo.
```

J-01:
```text
Tarea J-01. Primer commit, `ci: trim the inherited workflow`: en .github/workflows/go.yml valida solo
api/rutas-crud.openapi.yaml, quita `docker compose config` y conserva go vet, go test y go build. Después renombra el
módulo a github.com/Subete-UD/trip-forge-crud y reescribe los imports. Borra lo del MID que quedó del filtrado de
historial, empezando por los directorios completos internal/mid e internal/matching (internal/mid importa
clients/rutas y clients/reputacion), y luego internal/httpapi/{mid,mid_solicitudes,server_mid,trazados}.go y sus tests,
internal/clients/{reputacion,rutas}.go y sus tests, test/integration/mid_*_test.go, y ClienteORS en
internal/clients/vial.go. Corre go mod tidy. Ajusta .env.example (heredado): quita las variables del MID. Hecho cuando
go build, go vet y go test pasan, internal/mid e internal/matching no existen y
`go list -deps ./cmd/rutas-crud | grep -E 'matching|internal/mid'` está vacío. Un commit por paso.
```

J-02:
```text
Tarea J-02. Con git mv, mueve internal/rutas/*.go (y sus tests) a internal/domain con package domain y actualiza los
imports. Luego renombra el tipo LineString a Trazado (conserva TipoLineString). domain solo puede importar la
biblioteca estándar. Mantén las validaciones de R-HU1 (cuposTotales 1 a 6, precio no negativo, salida futura, trazado
con al menos 2 posiciones) y ValidarCierre de R-HU3. Verifica con
`go test ./internal/domain/... && ! go list -deps ./internal/domain | grep -E 'net/http|chi|mongo|adapters'`.
```

J-03:
```text
Tarea J-03. Crea internal/app con puertos.go (AlmacenRutas, movida desde internal/httpapi/rutas.go, y GeneradorTrazado
en lugar de clients.GeneradorVial) y casos de uso PublicarRuta, ObtenerRuta, ListarRutas, EditarRuta, CerrarRuta y
AjustarCupos, sacando la lógica de los handlers de internal/httpapi/rutas.go. Define ErrTrazadoNoDisponible en app. Una
struct pequeña con almacen, generador y ahora. Pruebas con un almacén en memoria, sin red. app solo importa domain.
Verifica con `go test -race ./internal/app/...`. Un commit por caso de uso.
```

J-04:
```text
Tarea J-04. Mueve internal/mongorutas a internal/adapters/mongo (package mongorutas) y apúntalo a domain. Agrega en
cmd/rutas-crud/main.go la aserción `var _ app.AlmacenRutas = (*mongorutas.Repositorio)(nil)`. Escribe
internal/adapters/mongo/cupos_test.go: se omite sin MONGODB_TEST_URI; con ruta de 1 cupo, dos goroutines llaman
AjustarCupos(id, -1) y exactamente una falla con domain.ErrSinCupos; el documento queda en 0 cupos y estado llena. Otra
prueba: existe el índice trazado_2dsphere. Verifica con `MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test -race -count=20 ./internal/adapters/mongo/...`.
```

J-05:
```text
Tarea J-05. Mueve internal/httpapi (rutas, solicitudes, errores, identidad, cors, middleware, server y sus tests, NO
trazados.go ni mid*) a internal/adapters/http conservando package httpapi. Los handlers llaman a los casos de uso de
internal/app, no al almacén. errores.go traduce domain.Err* y app.ErrTrazadoNoDisponible a {codigo,mensaje,detalle} con
los mismos códigos y estados de hoy. Crea internal/config/config.go con las variables de entorno y úsalo desde main.
Ajusta los imports de test/integration. Verifica con go test -race ./internal/adapters/http/... y la suite de
test/integration con MONGODB_TEST_URI.
```

J-06:
```text
Tarea J-06. Mueve ClienteGeneradorMID de internal/clients/vial.go a internal/adapters/mid/cliente.go con su prueba,
usando domain.Punto y domain.Trazado, y agrega `var _ app.GeneradorTrazado = (*ClienteGeneradorMID)(nil)`. Copia de
clientes.go solo lo necesario (X-Request-Id, plazo, cierre del cuerpo) y borra internal/clients. Deja cmd/rutas-crud/main.go
componiendo config, mongo, mid, app y http en menos de ~60 líneas. Verifica con
`go test -race ./internal/adapters/mid/... && test ! -d internal/clients && go build ./cmd/rutas-crud`.
```

J-07:
```text
Tarea J-07. Actualiza cmd/seed (main.go, sembrar.go, semilla.go y tests) para usar internal/domain e
internal/adapters/mongo. No cambies los ids ruta-0001 a ruta-0015 ni los conductores: están acordados con el clúster.
Asegura con semilla_test.go que son exactamente 15 rutas válidas. Agrega una prueba de la guarda SEED_FORCE (commit
`test: cover SEED_FORCE guard`) que fije lo que hace hoy sembrar.go. Verifica con `go test ./cmd/seed/...` y corriendo
`go run ./cmd/seed` dos veces contra Mongo local: deben quedar 15 rutas, no 30.
```

J-08:
```text
Tarea J-08. En api/rutas-crud.openapi.yaml agrega el esquema OAuth2 clientCredentials junto al clusterSecret existente,
aplica security por operación con alcances (propuesta: rutas:leer en GET, rutas:escribir en POST/PUT/DELETE y en
PATCH /rutas/{id}/cupos; no inventes otros alcances) y completa las responses 401 y 403 que falten, con el mismo cuerpo
{codigo,mensaje,detalle} que usa errores.go (no_autorizado es 403). Aclara en la descripción que el token lo valida el
gateway. Verifica con `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml`.
```

J-09:
```text
Tarea J-09. Crea internal/arquitectura_test.go: usando go list -deps o go/build, falla si domain importa adapters,
net/http, go-chi/chi o mongo-driver, o si app importa adapters. Prueba que detecta una violación inyectada. Crea un
Dockerfile multi-etapa que compile ./cmd/rutas-crud. Esta tarea está bloqueada por K-06: el Dockerfile y el workflow salen
de la plantilla que Kevin publica en trip-forge-infra (docs/plantilla-ci/); si no existe todavía, haz solo el test de
arquitectura y dímelo. Reemplaza .github/workflows/go.yml por esa plantilla (jobs verify, image, publish), ajustando la
ruta a api/rutas-crud.openapi.yaml. Verifica con `go test -count=1 -run Arquitectura ./internal/ && docker build -t trip-forge-crud .`.
```

J-10:
```text
Tarea J-10. Completa README.md (máximo ~60 líneas) sobre el primer commit de Kevin: qué es, cómo ejecutar y probar,
tabla de variables de entorno (HTTP_ADDR, MONGODB_URI, MONGODB_DB, MID_URL, MID_TIMEOUT_MS, GATEWAY_SECRET,
CORS_ORIGINS, MONGODB_TEST_URI), endpoints, mantenedor, enlace a trip-forge-infra, y la nota de que identidad, CORS y el
JSON de error están duplicados a propósito. Cada variable debe existir en el código y cada comando debe funcionar tal
cual. Tres commits: comandos, variables, endpoints y enlaces.
```

## 7. Lista de defensa

Qué debes poder explicar en vivo, con el archivo donde mirarlo. Las rutas son las del repo nuevo; entre paréntesis,
donde viven hoy.

- **Por qué dos peticiones por el último cupo dan exactamente un 200 y un 409.** `ajuste()` en
  `internal/adapters/mongo/repositorio.go` (hoy `internal/mongorutas/repositorio.go`) arma una sola escritura
  condicional: el filtro exige `estado == abierta` y `cuposDisponibles >= requeridos`, y el pipeline `$set` resta el
  cupo y recalcula el estado (`llena` en 0) en la misma operación. Mongo serializa las escrituras sobre un documento:
  la primera cumple el filtro; la segunda ya no lo cumple, `FindOneAndUpdate` devuelve `ErrNoDocuments`, se relee y
  `conflictoDeAjuste` devuelve `ErrSinCupos`, que el HTTP traduce a 409 `sin_cupos`. Leer y luego escribir dejaría
  pasar a las dos. Prueba en HTTP: `TestDosSolicitudesPorElUltimoCupo` en `test/integration/cupos_test.go`.
- **Por qué hay reintentos acotados (3) en `AjustarCupos`.** Entre el fallo y la relectura otra operación pudo liberar
  un cupo; reintentar evita reportar un conflicto que ya no existe, y el límite evita quedarse esperando.
- **Validaciones de R-HU1.** `internal/domain/creacion.go` (hoy `internal/rutas/creacion.go`):
  `ValidarSinTrazado` rechaza conductor vacío, lugares sin nombre o con `type` distinto de `"Point"`, salida cero o no
  futura (`!c.Salida.After(ahora)`), `cuposTotales` fuera de 1 a 6 y `precioTotal` negativo; `validarTrazado` exige
  `LineString` con al menos 2 posiciones, y `validarCoordenadas` rangos de longitud y latitud. Todo devuelve un
  `*ErrorValidacion` con el campo, y el HTTP lo vuelve 400.
- **Regla de cierre de R-HU3.** `cierreDeRuta()` en `repositorio.go` exige propiedad, ruta no cerrada y
  `cuposDisponibles == cuposTotales` (cero reservas) en la misma escritura; `ValidarCierre` en
  `internal/domain/cierre.go` es la misma regla en el dominio. Si hay reservas, 409 `reservas_activas`.
- **Por qué editar no puede bajar `cuposTotales` por debajo de lo comprometido.** `actualizacionDeRuta()` calcula
  comprometidos con el documento guardado (`cuposTotales - cuposDisponibles`) y no con lo que dice el cliente; el
  filtro `$expr` lo impide dentro de la escritura.
- **Por qué 403 antes que 404 o 409 en cerrar y editar.** `conflictoDeCierre` y `conflictoDeActualizacion`
  comprueban primero la propiedad, para no revelar el estado de una ruta ajena.
- **Para qué sirve el índice 2dsphere.** `AsegurarIndices()` crea `trazado_2dsphere` sobre el GeoJSON del trazado:
  habilita consultas espaciales (`$geoIntersects`, `$near`) y hace que Mongo rechace geometrías inválidas al insertar.
  Hoy el filtro de 800 m y el orden origen-destino los calcula el MID en Go, así que el índice deja lista la consulta
  espacial; di esto con honestidad. También existen `salida_1` (listado por ventana) y `conductorId_1`.
- **Arquitectura.** Por qué los puertos están en `internal/app` y no en el adaptador (el dominio y la aplicación no
  dependen de cómo se persiste ni de cómo llega la petición), y cómo `internal/arquitectura_test.go` lo hace cumplir
  en CI. Muestra `cmd/rutas-crud/main.go` como el único lugar donde se unen las piezas.
- **Por qué `identidad`, CORS y el JSON de error se duplican con el MID** en lugar de un módulo compartido: el
  enunciado pide despliegue independiente y separar dependencias es el objetivo; se documenta en el README.
- **Tu aporte visible.** Los commits originales (R-HU1 publicar, R-HU2 cupos atómicos, R-HU3 editar y cerrar) más
  J-01 a J-10; `git shortlog -sn` y la lista de PRs de `Jhojan98` en `trip-forge-crud` lo muestran.

Prepárate para que el profesor ejecute una de estas cosas en vivo: levantar Mongo y el CRUD, publicar una ruta con
`cuposTotales: 7` y ver el 400, y lanzar dos `PATCH` simultáneos con `delta: -1` sobre una ruta de 1 cupo.
