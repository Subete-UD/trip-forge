# Guía de Jhojan Aragón: trip-forge-crud

> Guía temporal. **No borren el repo viejo `trip-forge` hasta que salgan las notas finales**: ahí vive
> todo el historial anterior (Jhojan y Yader) y el profesor puede revisarlo.

## Estado actual

- Los tres repos nuevos (`trip-forge-crud`, `trip-forge-mid`, `trip-forge-infra`) arrancaron con **un solo
  commit y solo el `README.md`**. El código no está en ellos: se **porta** desde el repo viejo.
- El repo de referencia es `Subete-UD/trip-forge` en el commit **`2cbae04`** (congelado). Los números de
  línea que verás en las tareas son de ese commit. No lo edites ni lo borres.
- Portar significa leer el código de referencia, entender qué hace y reescribirlo en la estructura
  hexagonal del repo nuevo, con tus propios commits. No es copiar y pegar carpetas.

## Primer paso

```bash
git clone git@github.com:Subete-UD/trip-forge-crud.git
git clone https://github.com/Subete-UD/trip-forge.git trip-forge-referencia
git -C trip-forge-referencia checkout 2cbae04
git -C trip-forge-crud config user.email "(el de tu cuenta de GitHub)"
gh issue list -R Subete-UD/trip-forge-crud --assignee @me --label tarea
```

Los dos clones quedan hermanos: desde `trip-forge-crud` el código de referencia está en `../trip-forge-referencia`.

## 1. Rol y repo a cargo

Eres dueño de `trip-forge-crud`: el CRUD de rutas, **único dueño de MongoDB**. Historias: R-HU1 publicar, R-HU2 descontar cupo de forma atómica y R-HU3 editar o cerrar. Tu código de referencia es la parte CRUD del repo viejo (`internal/rutas`, `internal/mongorutas`, handlers de `internal/httpapi`, `cmd/seed`).

```text
cmd/rutas-crud/main.go        composición: lee config, crea adaptadores, arranca
cmd/seed/                     15 rutas de demostración
internal/config/              variables de entorno
internal/domain/              Ruta, Trazado, reglas de R-HU1 y R-HU3 (puro)
internal/app/                 casos de uso y puertos (AlmacenRutas, GeneradorTrazado)
internal/adapters/http/       chi, errores, X-Cluster-Secret, CORS, /health
internal/adapters/mongo/      MongoDB: índices y ajuste atómico de cupos
internal/adapters/mid/        cliente de POST /interno/trazados
api/rutas-crud.openapi.yaml
```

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
- No toques el contrato sin tocar sus pruebas ni al revés.

## 5. Tus tareas J-01 a J-10

Cada tarea es una issue en `Subete-UD/trip-forge-crud` y un PR. Las citas son del enunciado (`X1.cluster-subete.md`, en el repo viejo). Los números de línea son del commit `2cbae04`.
Orden: J-01 a J-04 en secuencia; J-05 a J-07 en cualquier orden después de J-04; J-08 después de J-05; J-09 y J-10 al final. J-10 espera a K-05 para la parte de CI.

### J-01. Esqueleto del repo: módulo, config y /health

- **Qué es:** El repo solo tiene README. Esta tarea deja un servicio mínimo que arranca y responde `/health`, con la estructura hexagonal vacía lista para llenar.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `go.mod` (go 1.27.0, chi/v5 v5.5.0) y `.gitignore`
  - `cmd/rutas-crud/main.go:26` `ejecutar()`: lee la configuración, crea los adaptadores y arranca
  - `internal/httpapi/server.go:17-73`: `salud`, `router` (solo health), `direccion` (HTTP_ADDR), `ServirRutas` con timeouts y apagado
- **Destino (nuevo):** `go.mod`, `.gitignore`, `.env.example`; `cmd/rutas-crud/main.go`; `internal/config/config.go`; `internal/adapters/http/servidor.go` (solo `/health` por ahora); carpetas vacías `internal/domain` e `internal/app` con un `doc.go`
- **Pasos:**
  1. `go mod init github.com/Subete-UD/trip-forge-crud` y `go get github.com/go-chi/chi/v5@v5.5.0`.
  2. `config.Config` con HTTP_ADDR (por defecto `127.0.0.1:8081`), MONGODB_URI (`mongodb://127.0.0.1:27017`), MONGODB_DB (`trip_forge`), MID_URL (`http://127.0.0.1:8082`), MID_TIMEOUT_MS (5000, un valor inválido vuelve al defecto), GATEWAY_SECRET, CORS_ORIGINS.
  3. Servidor chi con `GET /health` y los timeouts del original: ReadHeader 5 s, Read y Write 15 s, Idle 60 s, apagado con 10 s.
  4. `.env.example` solo con las variables del CRUD más MONGODB_TEST_URI.
- **Hecho cuando:** `go run ./cmd/rutas-crud` arranca y `curl -i localhost:8081/health` da 200. `go vet ./...` y `go test ./...` pasan.
- **Verifica con:** `go vet ./... && go test ./... && go run ./cmd/rutas-crud`

### J-02. Contrato OpenAPI del CRUD

- **Qué es:** El contrato es lo que consumen los otros grupos. Se trae igual al original y se usa de guía para J-05 y J-06.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `api/rutas-crud.openapi.yaml` (821 líneas, v0.4.0): `/health` :38, `/rutas` :58 (GET :60, POST :137), `/rutas/{id}` :222 (GET, PUT :252, DELETE :337), `/rutas/{id}/cupos` :380 (PATCH :384); componentes: seguridad `clusterSecret` :451, respuestas :498, esquemas :572
- **Destino (nuevo):** `api/rutas-crud.openapi.yaml`
- **Pasos:**
  1. Copia el archivo tal cual desde el repo de referencia.
  2. Léelo completo y anota en el PR la lista de operaciones, sus códigos de respuesta y el formato de error `{codigo, mensaje, detalle}`.
  3. No cambies rutas, campos ni códigos: los otros grupos dependen de él.
- **Hecho cuando:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml` pasa. El PR resume las cinco operaciones del CRUD.
- **Verifica con:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml`

### J-03. internal/domain: tipos y validaciones de rutas

- **Requisito** (R-HU1): "Como conductor, quiero publicar mi ruta con horario, cupos y precio para ofrecer mi viaje."
- **Qué es:** El dominio vive hoy en `internal/rutas` y debe quedar puro: sin `net/http`, sin Mongo, sin variables de entorno.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/rutas/ruta.go:12-74`: `Estado` (abierta, llena, cerrada), `CuposMaximos=6`, `CuposMinimos=1`, `DeltaMaximo=6`, `Punto`, `LineString`, `Lugar`, `Ruta`, `Ocupados()`
  - `internal/rutas/errores.go:5-39`: `ErrNoEncontrada`, `ErrSinCupos`, `ErrCuposExcedidos`, `ErrRutaCerrada`, `ErrNoAutorizado`, `ErrReservasActivas`, `ErrorValidacion{Campo,Motivo}`
  - `internal/rutas/creacion.go:14-139`: `CrearRuta`, `Validar` :26, `Nueva` :72, `validarLugar` :94, `validarCoordenadas` :119
  - `internal/rutas/actualizacion.go:8-84`: `ActualizarRuta`, `ValidarContra` :48, `Aplicar` :64
  - `internal/rutas/cierre.go:6` `ValidarCierre`, `internal/rutas/cupos.go:6` `ValidarDelta`, `internal/rutas/listado.go:11-67` (límite 20 por defecto, 100 máximo)
  - Pruebas: `creacion_test.go` (4), `actualizacion_test.go` (6)
- **Destino (nuevo):** `internal/domain/` (ruta.go, errores.go, creacion.go, actualizacion.go, cierre.go, cupos.go, listado.go) y sus pruebas
- **Pasos:**
  1. Porta primero las pruebas y luego el código que las hace pasar.
  2. Reglas de publicación, en este orden, cada una devuelve `ErrorValidacion{campo, motivo}`: conductorId no vacío; origen y destino con nombre y `Point` válido; salida posterior a ahora; cuposTotales de 1 a 6; precioTotal mayor o igual a 0; trazado `LineString` con al menos 2 posiciones válidas.
  3. Una coordenada válida son dos números `[longitud, latitud]`, sin NaN ni infinito, longitud en [-180, 180] y latitud en [-90, 90].
  4. `Nueva` recorta el conductor, pasa la salida a UTC, pone disponibles igual a totales y estado abierta, y genera el id `ruta-` más 16 hex de `crypto/rand`.
  5. Cierre: con ocupados mayor que 0 da `ErrReservasActivas`; cerrar una ruta ya cerrada no falla.
  6. Delta de cupos: 0 o valor absoluto mayor que 6 es inválido.
- **Hecho cuando:** Las pruebas del dominio pasan sin Mongo. `internal/domain` no importa `net/http`, `chi` ni `mongo-driver`.
- **Verifica con:** `go test -race ./internal/domain/...`

### J-04. internal/app: casos de uso y puertos

- **Requisito** (R-HU3): "Como conductor, quiero editar o cerrar mi ruta, pero sin dejar a pasajeros colgados."
- **Qué es:** Hoy el puerto del almacén vive en el paquete HTTP y el del generador en `clients`. Deben declararse en `app`, que es quien los necesita.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/httpapi/rutas.go:16` interfaz `AlmacenRutas` (la lista de operaciones que necesita el CRUD del almacén)
  - `internal/clients/vial.go:23` interfaz `GeneradorVial` (`Generar(ctx, origen, destino) (LineString, error)`)
  - `internal/httpapi/rutas.go:100-240`: qué hace cada handler antes de llamar al almacén (`crearRuta` con `generarTrazado`, `actualizarRuta`, `cerrarRuta`, `ajustarCupos`)
- **Destino (nuevo):** `internal/app/puertos.go`; `internal/app/rutas.go` con los casos de uso; pruebas con almacén y generador en memoria
- **Pasos:**
  1. Declara los puertos `AlmacenRutas` y `GeneradorTrazado` en `puertos.go`.
  2. Casos de uso: `PublicarRuta` (valida, si piden generar trazado lo pide al puerto, guarda), `ObtenerRuta`, `ListarRutas`, `EditarRuta` (solo el dueño, `ValidarContra`), `CerrarRuta` (`ValidarCierre`), `AjustarCupos` (`ValidarDelta`).
  3. Cada caso de uso se prueba con dobles en memoria, sin HTTP ni Mongo.
- **Hecho cuando:** `internal/app` solo importa `internal/domain`. Cada caso de uso tiene al menos una prueba de éxito y una de error.
- **Verifica con:** `go test -race ./internal/app/...`

### J-05. adapters/mongo: índice 2dsphere y ajuste atómico de cupos

- **Requisito** (R-HU2): "Como sistema de reservas, quiero descontar un cupo de forma atómica para no vender de más."
- **Qué es:** El CRUD es el único dueño de MongoDB. El descuento de cupos debe ser una sola escritura condicional para que dos reservas no compren el último asiento.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/mongorutas/repositorio.go:23-451`: `AsegurarIndices` :62, `Crear` :86, `Reemplazar` :98, `Listar` :114, `Obtener` :144, `Actualizar` :157, `Cerrar` :198, `AjustarCupos` :243, `ajuste` :398, `estadoSegun` :429, `conflictoDeAjuste` :437
  - `internal/mongorutas/repositorio_test.go` (5 pruebas de los constructores de filtros)
  - `test/integration/cupos_test.go` (9 pruebas con Mongo real; `t.Skip` si falta MONGODB_TEST_URI)
- **Destino (nuevo):** `internal/adapters/mongo/repositorio.go` y sus pruebas; `internal/adapters/mongo/cupos_integracion_test.go`
- **Pasos:**
  1. Implementa `AlmacenRutas` con `mongo-driver/v2` v2.10.1.
  2. Índices (un solo `CreateMany`): `{trazado: "2dsphere"}` llamado `trazado_2dsphere`, `{salida: 1}` y `{conductorId: 1}`.
  3. Descuento (`delta < 0`): `FindOneAndUpdate` con filtro `{_id, estado: "abierta", cuposDisponibles: {$gte: -delta}}` y actualización por pipeline `$set cuposDisponibles = $subtract[$cuposDisponibles, -delta]`.
  4. Devolución (`delta > 0`): filtro con estado abierta o llena y `$expr` de que disponibles más delta no pase de totales.
  5. En ambos casos el mismo `$set` cambia el estado con `$cond`: si los nuevos cupos son 0, `llena`; si no, `abierta`.
  6. Si no hay documento, relee la ruta y clasifica: no existe es `ErrNoEncontrada`; descuento sin cupos o ruta no abierta es `ErrSinCupos`; devolución a una ruta cerrada es `ErrRutaCerrada`; pasarse de totales es `ErrCuposExcedidos`. Hasta 3 intentos.
  7. Cierre: `UpdateOne` con filtro del dueño, estado distinto de cerrada y `$expr` de disponibles igual a totales; si no coincide, relee y devuelve `ErrNoAutorizado` o `ErrReservasActivas`.
  8. Prueba con Mongo real: dos peticiones simultáneas por el último cupo dan exactamente un éxito y un `ErrSinCupos`.
- **Hecho cuando:** La prueba de concurrencia pasa con `MONGODB_TEST_URI`. Solo este paquete importa `mongo-driver`.
- **Verifica con:** `MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test -race ./internal/adapters/mongo/...`

### J-06. adapters/http: handlers, errores, cabecera del gateway y /health

- **Requisito** (R-HU3): "Como conductor, quiero editar o cerrar mi ruta, pero sin dejar a pasajeros colgados."
- **Qué es:** Los handlers traducen HTTP a casos de uso y nada más. Aquí viven también los middlewares compartidos que el MID duplicará por su cuenta.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/httpapi/rutas.go:27-240`: `RouterRutas` con rutas y orden de middlewares (requestID, registrar, cors, secretoGateway, recuperar), handlers `listarRutas`, `crearRuta` (201 con `Location`), `obtenerRuta`, `actualizarRuta`, `cerrarRuta` (204), `ajustarCupos`
  - `internal/httpapi/solicitudes.go:17-254`: DTOs, `leerFiltroListado` :139, `decodificar` :211 (JSON obligatorio, tope 1 MiB, sin campos desconocidos ni datos al final)
  - `internal/httpapi/errores.go:26-129`: cuerpo `{codigo, mensaje, detalle}` y la tabla error de dominio a HTTP
  - `internal/httpapi/identidad.go:15-65`: `X-Usuario-Id`, `X-Cluster-Secret`, comparación en tiempo constante
  - `internal/httpapi/cors.go:32-112`, `middleware.go:19-120`
  - Pruebas: `rutas_test.go` (28), `cors_test.go` (8), `cors_router_test.go` (2), `server_test.go` (1)
- **Destino (nuevo):** `internal/adapters/http/` (router, handlers, solicitudes, errores, identidad, cors, middleware); `internal/config/config.go` completo
- **Pasos:**
  1. Router chi con `GET /health`, `GET|POST /rutas`, `GET|PUT|DELETE /rutas/{id}` y `PATCH /rutas/{id}/cupos`.
  2. Errores: `solicitud_invalida` 400 con `{campo, motivo}`, `no_encontrada` 404, `sin_cupos`, `cupos_excedidos`, `ruta_cerrada`, `reservas_activas` 409, `no_autorizado` 403, `ruta_vial_no_encontrada` 422, `dependencia_no_disponible` 503, `error_interno` 500.
  3. Identidad: con GATEWAY_SECRET definido, todo menos `/health` y el preflight exige `X-Cluster-Secret` (401 si falta o no coincide). POST exige `X-Usuario-Id`, y si viene debe coincidir con el `conductorId` del cuerpo. PUT y DELETE siempre exigen `X-Usuario-Id`.
  4. CORS desde CORS_ORIGINS (nunca `*`); valor por defecto `http://127.0.0.1:8090,http://localhost:8090`.
  5. Porta primero las pruebas HTTP con `httptest` y dobles de los casos de uso.
- **Hecho cuando:** Todas las pruebas HTTP portadas pasan. `main.go` solo lee config, crea adaptadores y arranca.
- **Verifica con:** `go test -race ./internal/adapters/http/...`

### J-07. adapters/mid: cliente de /interno/trazados detrás del puerto GeneradorTrazado

- **Requisito** (R-HU1): "Como conductor, quiero publicar mi ruta con horario, cupos y precio para ofrecer mi viaje."
- **Qué es:** Al publicar una ruta sin trazado, el CRUD pide la geometría al MID.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/vial.go:160-206`: `ClienteGeneradorMID` y `NuevoClienteGeneradorMID`
  - `internal/clients/clientes.go:56-188`: cliente base (solo http/https, sin redirecciones, tope de respuesta de 4 MiB)
  - `internal/clients/vial_test.go` (la parte del generador MID)
- **Destino (nuevo):** `internal/adapters/mid/generador.go` y su prueba
- **Pasos:**
  1. Implementa el puerto `GeneradorTrazado`: POST `{MID_URL}/interno/trazados` con `{origen, destino}`.
  2. 422 es `ErrSinRutaVial`; cualquier otro estado distinto de 200 es dependencia no disponible; valida el trazado recibido con el dominio.
  3. Plazo MID_TIMEOUT_MS y reenvío de `X-Cluster-Secret` y `X-Request-Id`.
- **Hecho cuando:** Pruebas con `httptest`: éxito, 422, 5xx, timeout y trazado inválido.
- **Verifica con:** `go test -race ./internal/adapters/mid/...`

### J-08. cmd/seed: 15 rutas de demostración

- **Qué es:** La demostración necesita datos semilla coherentes con los otros grupos.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `cmd/seed/main.go` (86 líneas): lee MONGODB_URI, MONGODB_DB, SEED_FORCE (`"1"`), MID_URL
  - `cmd/seed/sembrar.go:26` `sembrar` y `mismaSemilla` :65
  - `cmd/seed/semilla.go:33` `construirSemilla` (15 rutas `ruta-0001` a `ruta-0015`, conductores `usr-0N`, corredor de Bogotá, fechas relativas en `America/Bogota`)
  - Pruebas: `sembrar_test.go` (5), `semilla_test.go` (2)
- **Destino (nuevo):** `cmd/seed/` y sus pruebas
- **Pasos:**
  1. Porta el comando usando el adaptador Mongo y el puerto del almacén.
  2. Un segundo arranque no pisa una ruta que cambió, salvo con `SEED_FORCE=1`.
  3. Al final imprime el `curl` de demostración contra MID_URL.
  4. Los ids definitivos se acuerdan con los grupos B y C (tarea K-09).
- **Hecho cuando:** `go run ./cmd/seed` carga las 15 rutas y respeta `SEED_FORCE`.
- **Verifica con:** `MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test ./cmd/seed/...`

### J-09. OpenAPI del CRUD: OAuth2 clientCredentials y alcances por operación

- **Qué es:** El contrato solo declara el esquema `clusterSecret`; faltan los alcances y los errores 401 y 403.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `api/rutas-crud.openapi.yaml:451` esquema de seguridad actual y respuestas comunes :498
- **Destino (nuevo):** `api/rutas-crud.openapi.yaml`
- **Pasos:**
  1. Esquema `clientCredentials` con `rutas:leer` (GET) y `rutas:escribir` (POST, PUT, DELETE y el PATCH de cupos que usa Reservas).
  2. Declara 401 y 403 con el formato `{codigo, mensaje, detalle}`.
  3. Aclara que el token lo valida el gateway. No inventes otros alcances: los del enunciado son `rutas:leer`, `rutas:escribir`, `perfiles:leer` y `reservas:leer`.
- **Hecho cuando:** `swagger-cli validate` pasa. Cada operación indica su alcance.
- **Verifica con:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml`

### J-10. Test de arquitectura, Dockerfile, CI por PR y README

- **Qué es:** La regla hexagonal debe defenderse sola en CI y el servicio debe poder empaquetarse.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Plantilla de CI y Dockerfile que publica Kevin en `trip-forge-infra/docs/plantilla-ci/` (tarea K-05)
- **Destino (nuevo):** `internal/arquitectura_test.go`; `Dockerfile`; `.github/workflows/ci.yml`; `README.md`
- **Pasos:**
  1. `internal/arquitectura_test.go`: recorre los paquetes con `go list -deps` o `go/build` y falla si `domain` importa `adapters`, `net/http`, `chi` o `mongo-driver`, o si `app` importa `adapters`. Pruébalo una vez rompiendo la regla a propósito.
  2. Dockerfile multi-stage (distroless, usuario nonroot, `HTTP_ADDR=:8080`) y workflow por pull request adoptando la plantilla de Kevin. Esta parte espera a K-05.
  3. Ajusta el README a lo real (endpoints, variables, comandos).
- **Hecho cuando:** El test falla si se rompe la regla. El PR corre verify e image; la publicación solo ocurre al fusionar.
- **Verifica con:** `go test ./internal/... && docker build -t crud .`


## 6. Flujo Scrumban

- Tablero: https://github.com/orgs/Subete-UD/projects/2 (Backlog, Ready, En curso, Revisión, Hecho).
- Máximo **2 tareas en curso** por persona. Toma la siguiente de Ready cuando termines una.
- Rama `feat/<n>-<slug>`, PR con `Closes #N`, revisión de otra persona (ciclo Kevin → Jhojan → Yader → Kevin) y squash.
- Nadie aprueba su propio PR. Aprobar es el botón **Approve**; un comentario no cuenta.

```bash
gh issue list -R Subete-UD/trip-forge-crud --assignee @me --label tarea
gh pr create --fill --body "Closes #N"
```

## 7. Prompts de arranque para tu agente

Pega primero el **prompt base** y luego el de la tarea que vas a hacer.

**Prompt base**
```text
Trabajo en trip-forge-crud (Go, hexagonal: domain <- app <- adapters). El repo solo tiene README; el código de referencia está en ../trip-forge-referencia (commit 2cbae04). Reglas: portar entendiendo, no copiar carpetas; un commit por paso verificable con tiempo real entre commits; nunca fechas falsas; mensajes en inglés; sin Co-Authored-By ni 'Generated with'; identidad de git = la mía; go vet y go test -race en verde antes de cada commit.
```

**J-01**
```text
Tarea J-01 de trip-forge-crud: Esqueleto del repo: módulo, config y /health. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: go.mod, .gitignore, cmd/rutas-crud/main.go:26, ejecutar(), internal/httpapi/server.go:17-73, salud. Reescríbelo en `go.mod`, `.gitignore`, `.env.example`; `cmd/rutas-crud/main.go`; `internal/config/config.go`; `internal/adapters/http/servidor.go` (solo `/health` por ahora); carpetas vacías `internal/domain` e `internal/app` con un `doc.go` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `go mod init github.com/Subete-UD/trip-forge-crud` y `go get github.com/go-chi/chi/v5@v5.5.0`. (2) `config.Config` con HTTP_ADDR (por defecto `127.0.0.1:8081`), MONGODB_URI (`mongodb://127.0.0.1:27017`), MONGODB_DB (`trip_forge`), MID_URL (`http://127.0.0.1:8082`), MID_TIMEOUT_MS (5000, un valor inválido vuelve al defecto), GATEWAY_SECRET, CORS_ORIGINS. (3) Servidor chi con `GET /health` y los timeouts del original: ReadHeader 5 s, Read y Write 15 s, Idle 60 s, apagado con 10 s. (4) `.env.example` solo con las variables del CRUD más MONGODB_TEST_URI. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go vet ./... && go test ./... && go run ./cmd/rutas-crud.
```

**J-02**
```text
Tarea J-02 de trip-forge-crud: Contrato OpenAPI del CRUD. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: api/rutas-crud.openapi.yaml, /health. Reescríbelo en `api/rutas-crud.openapi.yaml` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Copia el archivo tal cual desde el repo de referencia. (2) Léelo completo y anota en el PR la lista de operaciones, sus códigos de respuesta y el formato de error `{codigo, mensaje, detalle}`. (3) No cambies rutas, campos ni códigos: los otros grupos dependen de él. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml.
```

**J-03**
```text
Tarea J-03 de trip-forge-crud: internal/domain: tipos y validaciones de rutas. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/rutas/ruta.go:12-74, Estado, internal/rutas/errores.go:5-39, ErrNoEncontrada, internal/rutas/creacion.go:14-139, CrearRuta, internal/rutas/actualizacion.go:8-84, ActualizarRuta, internal/rutas/cierre.go:6, ValidarCierre, creacion_test.go, actualizacion_test.go. Reescríbelo en `internal/domain/` (ruta.go, errores.go, creacion.go, actualizacion.go, cierre.go, cupos.go, listado.go) y sus pruebas respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Porta primero las pruebas y luego el código que las hace pasar. (2) Reglas de publicación, en este orden, cada una devuelve `ErrorValidacion{campo, motivo}`: conductorId no vacío; origen y destino con nombre y `Point` válido; salida posterior a ahora; cuposTotales de 1 a 6; precioTotal mayor o igual a 0; trazado `LineString` con al menos 2 posiciones válidas. (3) Una coordenada válida son dos números `[longitud, latitud]`, sin NaN ni infinito, longitud en [-180, 180] y latitud en [-90, 90]. (4) `Nueva` recorta el conductor, pasa la salida a UTC, pone disponibles igual a totales y estado abierta, y genera el id `ruta-` más 16 hex de `crypto/rand`. (5) Cierre: con ocupados mayor que 0 da `ErrReservasActivas`; cerrar una ruta ya cerrada no falla. (6) Delta de cupos: 0 o valor absoluto mayor que 6 es inválido. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/domain/....
```

**J-04**
```text
Tarea J-04 de trip-forge-crud: internal/app: casos de uso y puertos. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/httpapi/rutas.go:16, AlmacenRutas, internal/clients/vial.go:23, GeneradorVial, internal/httpapi/rutas.go:100-240, crearRuta. Reescríbelo en `internal/app/puertos.go`; `internal/app/rutas.go` con los casos de uso; pruebas con almacén y generador en memoria respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Declara los puertos `AlmacenRutas` y `GeneradorTrazado` en `puertos.go`. (2) Casos de uso: `PublicarRuta` (valida, si piden generar trazado lo pide al puerto, guarda), `ObtenerRuta`, `ListarRutas`, `EditarRuta` (solo el dueño, `ValidarContra`), `CerrarRuta` (`ValidarCierre`), `AjustarCupos` (`ValidarDelta`). (3) Cada caso de uso se prueba con dobles en memoria, sin HTTP ni Mongo. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/app/....
```

**J-05**
```text
Tarea J-05 de trip-forge-crud: adapters/mongo: índice 2dsphere y ajuste atómico de cupos. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/mongorutas/repositorio.go:23-451, AsegurarIndices, internal/mongorutas/repositorio_test.go, test/integration/cupos_test.go, t.Skip. Reescríbelo en `internal/adapters/mongo/repositorio.go` y sus pruebas; `internal/adapters/mongo/cupos_integracion_test.go` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Implementa `AlmacenRutas` con `mongo-driver/v2` v2.10.1. (2) Índices (un solo `CreateMany`): `{trazado: "2dsphere"}` llamado `trazado_2dsphere`, `{salida: 1}` y `{conductorId: 1}`. (3) Descuento (`delta < 0`): `FindOneAndUpdate` con filtro `{_id, estado: "abierta", cuposDisponibles: {$gte: -delta}}` y actualización por pipeline `$set cuposDisponibles = $subtract[$cuposDisponibles, -delta]`. (4) Devolución (`delta > 0`): filtro con estado abierta o llena y `$expr` de que disponibles más delta no pase de totales. (5) En ambos casos el mismo `$set` cambia el estado con `$cond`: si los nuevos cupos son 0, `llena`; si no, `abierta`. (6) Si no hay documento, relee la ruta y clasifica: no existe es `ErrNoEncontrada`; descuento sin cupos o ruta no abierta es `ErrSinCupos`; devolución a una ruta cerrada es `ErrRutaCerrada`; pasarse de totales es `ErrCuposExcedidos`. Hasta 3 intentos. (7) Cierre: `UpdateOne` con filtro del dueño, estado distinto de cerrada y `$expr` de disponibles igual a totales; si no coincide, relee y devuelve `ErrNoAutorizado` o `ErrReservasActivas`. (8) Prueba con Mongo real: dos peticiones simultáneas por el último cupo dan exactamente un éxito y un `ErrSinCupos`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test -race ./internal/adapters/mongo/....
```

**J-06**
```text
Tarea J-06 de trip-forge-crud: adapters/http: handlers, errores, cabecera del gateway y /health. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/httpapi/rutas.go:27-240, RouterRutas, internal/httpapi/solicitudes.go:17-254, leerFiltroListado, internal/httpapi/errores.go:26-129, {codigo, mensaje, detalle}, internal/httpapi/identidad.go:15-65, X-Usuario-Id, internal/httpapi/cors.go:32-112, middleware.go:19-120, rutas_test.go, cors_test.go. Reescríbelo en `internal/adapters/http/` (router, handlers, solicitudes, errores, identidad, cors, middleware); `internal/config/config.go` completo respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Router chi con `GET /health`, `GET|POST /rutas`, `GET|PUT|DELETE /rutas/{id}` y `PATCH /rutas/{id}/cupos`. (2) Errores: `solicitud_invalida` 400 con `{campo, motivo}`, `no_encontrada` 404, `sin_cupos`, `cupos_excedidos`, `ruta_cerrada`, `reservas_activas` 409, `no_autorizado` 403, `ruta_vial_no_encontrada` 422, `dependencia_no_disponible` 503, `error_interno` 500. (3) Identidad: con GATEWAY_SECRET definido, todo menos `/health` y el preflight exige `X-Cluster-Secret` (401 si falta o no coincide). POST exige `X-Usuario-Id`, y si viene debe coincidir con el `conductorId` del cuerpo. PUT y DELETE siempre exigen `X-Usuario-Id`. (4) CORS desde CORS_ORIGINS (nunca `*`); valor por defecto `http://127.0.0.1:8090,http://localhost:8090`. (5) Porta primero las pruebas HTTP con `httptest` y dobles de los casos de uso. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/http/....
```

**J-07**
```text
Tarea J-07 de trip-forge-crud: adapters/mid: cliente de /interno/trazados detrás del puerto GeneradorTrazado. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/vial.go:160-206, ClienteGeneradorMID, internal/clients/clientes.go:56-188, internal/clients/vial_test.go. Reescríbelo en `internal/adapters/mid/generador.go` y su prueba respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Implementa el puerto `GeneradorTrazado`: POST `{MID_URL}/interno/trazados` con `{origen, destino}`. (2) 422 es `ErrSinRutaVial`; cualquier otro estado distinto de 200 es dependencia no disponible; valida el trazado recibido con el dominio. (3) Plazo MID_TIMEOUT_MS y reenvío de `X-Cluster-Secret` y `X-Request-Id`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/mid/....
```

**J-08**
```text
Tarea J-08 de trip-forge-crud: cmd/seed: 15 rutas de demostración. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: cmd/seed/main.go, "1", cmd/seed/sembrar.go:26, sembrar, cmd/seed/semilla.go:33, construirSemilla, sembrar_test.go, semilla_test.go. Reescríbelo en `cmd/seed/` y sus pruebas respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Porta el comando usando el adaptador Mongo y el puerto del almacén. (2) Un segundo arranque no pisa una ruta que cambió, salvo con `SEED_FORCE=1`. (3) Al final imprime el `curl` de demostración contra MID_URL. (4) Los ids definitivos se acuerdan con los grupos B y C (tarea K-09). Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: MONGODB_TEST_URI=mongodb://127.0.0.1:27017 go test ./cmd/seed/....
```

**J-09**
```text
Tarea J-09 de trip-forge-crud: OpenAPI del CRUD: OAuth2 clientCredentials y alcances por operación. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: api/rutas-crud.openapi.yaml:451. Reescríbelo en `api/rutas-crud.openapi.yaml` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Esquema `clientCredentials` con `rutas:leer` (GET) y `rutas:escribir` (POST, PUT, DELETE y el PATCH de cupos que usa Reservas). (2) Declara 401 y 403 con el formato `{codigo, mensaje, detalle}`. (3) Aclara que el token lo valida el gateway. No inventes otros alcances: los del enunciado son `rutas:leer`, `rutas:escribir`, `perfiles:leer` y `reservas:leer`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml.
```

**J-10**
```text
Tarea J-10 de trip-forge-crud: Test de arquitectura, Dockerfile, CI por PR y README. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: trip-forge-infra/docs/plantilla-ci/. Reescríbelo en `internal/arquitectura_test.go`; `Dockerfile`; `.github/workflows/ci.yml`; `README.md` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `internal/arquitectura_test.go`: recorre los paquetes con `go list -deps` o `go/build` y falla si `domain` importa `adapters`, `net/http`, `chi` o `mongo-driver`, o si `app` importa `adapters`. Pruébalo una vez rompiendo la regla a propósito. (2) Dockerfile multi-stage (distroless, usuario nonroot, `HTTP_ADDR=:8080`) y workflow por pull request adoptando la plantilla de Kevin. Esta parte espera a K-05. (3) Ajusta el README a lo real (endpoints, variables, comandos). Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test ./internal/... && docker build -t crud ..
```

## 8. Lista de defensa

Responde en voz alta antes de mirar el archivo. Si te falta el mecanismo, abre la fuente.

- **¿Por qué dos peticiones por el último cupo dan exactamente un 200 y un 409?**
  `internal/mongorutas/repositorio.go` `ajuste()` :398 (referencia). El descuento es un `FindOneAndUpdate` cuyo filtro exige estado abierta y cupos suficientes; Mongo aplica la escritura de un documento de forma atómica, así que la segunda ya no coincide. Después se relee la ruta para elegir el error correcto.
- **¿Cómo se valida publicar una ruta (R-HU1) y en qué orden?**
  `internal/rutas/creacion.go:26` `Validar` (referencia) y su versión en `internal/domain`.
- **¿Para qué sirve el índice 2dsphere si ninguna consulta del CRUD lo usa hoy?**
  Se declara en `AsegurarIndices` :62; es honesto decir que hoy no lo usa ninguna consulta y que sirve a una preselección geográfica futura.
- **¿Cómo se cierra una ruta sin dejar pasajeros colgados (R-HU3)?**
  `cierreDeRuta` :357: el filtro exige disponibles igual a totales; si hay reservas, `ErrReservasActivas` (409).
- **¿Por qué `domain` no puede importar Mongo ni `net/http`?**
  `internal/arquitectura_test.go`: la regla hexagonal en CI.
- **¿Cómo se protege el CRUD frente a llamadas que no vienen del gateway?**
  `identidad.go:43` `secretoGateway`: comparación en tiempo constante de `X-Cluster-Secret`.
