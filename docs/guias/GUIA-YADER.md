# Guía de Yader Quiroga: trip-forge-mid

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
git clone git@github.com:Subete-UD/trip-forge-mid.git
git clone https://github.com/Subete-UD/trip-forge.git trip-forge-referencia
git -C trip-forge-referencia checkout 2cbae04
git -C trip-forge-referencia fetch origin yader   # tu rama con el cliente de tokens (commit 9293f57)
git -C trip-forge-mid config user.email "(el de tu cuenta de GitHub)"
gh issue list -R Subete-UD/trip-forge-mid --assignee @me --label tarea
```

Los dos clones quedan hermanos: desde `trip-forge-mid` el código de referencia está en `../trip-forge-referencia`.

## 1. Rol y repo a cargo

Eres dueño de `trip-forge-mid`: el MID de búsqueda y panel. Historias: R-HU4 rutas que sirven, R-HU5 conductores confiables primero y R-HU6 panel del conductor, más la API de tercero (openrouteservice). No tiene base de datos: pide las rutas al CRUD por HTTP. Tu código de referencia es `internal/matching`, `internal/mid`, `internal/clients` y los handlers MID de `internal/httpapi`, más tu rama `yader`.

```text
cmd/rutas-mid/main.go         composición: lee config, crea adaptadores, arranca
internal/config/              variables de entorno
internal/domain/              geometría, proyección, ranking, Insignia, Ruta y Trazado propios (puro)
internal/app/                 BuscarCompatibles, PanelConductor, GenerarTrazado y puertos
internal/adapters/http/       chi, errores, X-Cluster-Secret, CORS, /health
internal/adapters/gateway/    cliente base HTTP, token client_credentials, reintento acotado
internal/adapters/rutascrud/  lee rutas del CRUD y las traduce al dominio (anticorrupción)
internal/adapters/reputacion/ perfil e insignia del grupo B
internal/adapters/ors/        openrouteservice: timeout, reintento, caché, degradación
api/rutas-mid.openapi.yaml
```

**El MID no importa nada del CRUD.** Hoy usa `rutas.LineString` y `rutas.ValidarTrazado`; en el repo nuevo `domain` tiene sus propios tipos `Ruta` y `Trazado`, y el adaptador `rutascrud` traduce el JSON del CRUD a ellos. Duplicar esos tipos pequeños es deliberado.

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
- `internal/adapters/http/trazados` es código del MID aunque el CRUD sea quien lo llama.

## 5. Tus tareas Y-01 a Y-12

Cada tarea es una issue en `Subete-UD/trip-forge-mid` y un PR. Las citas son del enunciado (`X1.cluster-subete.md`, en el repo viejo). Los números de línea son del commit `2cbae04`.
Orden: Y-01 a Y-04 en secuencia; Y-05 antes de Y-06 y Y-07; Y-08 y Y-09 después de Y-04; Y-10 y Y-11 después de Y-05; Y-12 al final (espera a K-05).

### Y-01. Esqueleto del repo: módulo, config y /health

- **Qué es:** El repo solo tiene README. Esta tarea deja un servicio mínimo que arranca y responde `/health`, con la estructura hexagonal vacía.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `go.mod` (go 1.27.0, chi/v5 v5.5.0; el MID no usa `mongo-driver`) y `.gitignore`
  - `cmd/rutas-mid/main.go:25` `ejecutar()` y los ayudantes `variable`, `milisegundos`, `numeroPositivo`, `enteroPositivo` :68-94 (un valor inválido vuelve al defecto con un log)
  - `internal/httpapi/server_mid.go:18-81`: `RouterMID`, `ServirMID`
- **Destino (nuevo):** `go.mod`, `.gitignore`, `.env.example`; `cmd/rutas-mid/main.go`; `internal/config/config.go`; `internal/adapters/http/servidor.go` (solo `/health`); carpetas `internal/domain` e `internal/app` con un `doc.go`
- **Pasos:**
  1. `go mod init github.com/Subete-UD/trip-forge-mid` y `go get github.com/go-chi/chi/v5@v5.5.0`.
  2. `config.Config` con HTTP_ADDR (`127.0.0.1:8082`), RUTAS_CRUD_URL (`http://127.0.0.1:8081`), RUTAS_TIMEOUT_MS (3000), RUTAS_TOKEN, REPUTACION_URL (`http://127.0.0.1:8083`), REPUTACION_TIMEOUT_MS (2000), REPUTACION_TOKEN, REPUTACION_CONCURRENCIA (4), RADIO_M (800), ORS_URL (`https://api.openrouteservice.org`), ORS_API_KEY, ORS_PROFILE (`driving-car`), ORS_TIMEOUT_MS (4000), ORS_CACHE_TTL_S (3600), GATEWAY_SECRET, CORS_ORIGINS.
  3. Servidor chi con `GET /health`, timeouts y apagado como en el CRUD.
  4. `.env.example` solo con las variables del MID.
- **Hecho cuando:** `go run ./cmd/rutas-mid` arranca y `curl -i localhost:8082/health` da 200. `go list -m all` no menciona `mongo`.
- **Verifica con:** `go vet ./... && go test ./... && go list -m all | grep -c mongo`

### Y-02. Contrato OpenAPI del MID

- **Qué es:** El contrato es lo que consumen los otros grupos. Se trae igual al original y guía Y-04 y Y-09.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `api/rutas-mid.openapi.yaml` (565 líneas, v0.3.0): `/health` :45, `/interno/trazados` :68 (POST), `/rutas/compatibles` :109 (GET), `/conductores/{id}/panel` :205 (GET); componentes: `clusterSecret` :261, respuestas :275, esquemas :335
- **Destino (nuevo):** `api/rutas-mid.openapi.yaml`
- **Pasos:**
  1. Copia el archivo tal cual desde el repo de referencia.
  2. Léelo completo y anota en el PR las operaciones, sus parámetros y códigos de respuesta.
  3. No cambies rutas ni campos.
- **Hecho cuando:** `swagger-cli validate` pasa. El PR resume las cuatro operaciones.
- **Verifica con:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml`

### Y-03. internal/domain: geometría, proyección, ranking e Insignia

- **Requisito** (R-HU4): "Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor."
- **Qué es:** El MID no debe importar nada del CRUD. Hoy usa `rutas.LineString` y `rutas.ValidarTrazado`; en el repo nuevo `domain` tiene sus propios tipos de solo lectura.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/matching/matching.go:36-188`: `Punto`, `Proyeccion{DistanciaM, AvanceM}`, `Evaluar` :77, `Compatible` :94, `ProyectarSobreTrazado` :106, `DistanciaMetros` :139 (Haversine), `fraccionProyeccion` :155, `interpolar` :179
  - `internal/matching/ranking.go:20-74`: `Insignia` (nuevo, confiable, regular, en_observacion), `Candidato`, `Puntaje` :55, `Elegible` :60, `OrdenarCandidatos` :67
  - `internal/rutas/ruta.go:38-72` y `creacion.go:60-63,119`: `Punto`, `LineString`, `ValidarPunto`, `ValidarTrazado`, `validarCoordenadas` (se reescriben aquí con tus propios tipos)
  - Pruebas: `matching_test.go` (12), `ranking_test.go` (4)
- **Destino (nuevo):** `internal/domain/` (geometria.go, ranking.go, ruta.go) y sus pruebas
- **Pasos:**
  1. Porta primero las pruebas.
  2. Compatible es: distancia del origen al trazado menor que el radio, distancia del destino menor que el radio, y avance del origen estrictamente menor que el del destino (todo estricto).
  3. La proyección toma cada segmento, calcula la fracción en un plano equirectangular (longitud escalada por el coseno de la latitud), la limita a [0, 1], interpola el punto más cercano y mide la distancia con Haversine. El avance es la longitud acumulada de los segmentos anteriores más la fracción por el largo del segmento. Gana la menor distancia; en empate, el menor avance.
  4. Puntaje = `(distanciaOrigen + distanciaDestino) / 100 - puntajeConductor * 2`; menor es mejor. Se ordena por puntaje y, en empate, por id de ruta. `en_observacion` no es elegible.
  5. Define tu propio `Ruta` (id, conductor, salida, cupos, estado, trazado), `Trazado` y `Punto` con la validación de coordenadas `[longitud, latitud]`.
- **Hecho cuando:** Las pruebas del dominio pasan sin HTTP. `internal/domain` no importa adaptadores, `net/http` ni nada del CRUD.
- **Verifica con:** `go test -race ./internal/domain/...`

### Y-04. internal/app: BuscarCompatibles, PanelConductor y puertos

- **Requisito** (R-HU5): "Como pasajero, quiero ver primero a los conductores confiables."
- **Qué es:** `internal/mid` importa hoy el paquete de adaptadores `clients`. Los puertos deben declararse en `app` con tipos propios.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/mid/busqueda.go:25-322`: `NuevoServicio` :129 (radio 0 es 800, concurrencia 0 es 4), puertos `BuscadorRutas` :62 y `ConsultorReputacion` :67, `Buscar` :168, `consultarReputaciones` :263
  - `internal/mid/panel.go:16-91`: `Panel`, `puntosDelTrazado` :75 (cambia `[lng,lat]` a lat,lng)
  - `internal/clients/vial.go:23` interfaz del proveedor vial
  - Pruebas: `mid_test.go` (20)
- **Destino (nuevo):** `internal/app/puertos.go`; `internal/app/busqueda.go`, `internal/app/panel.go`, `internal/app/trazado.go`; pruebas con dobles
- **Pasos:**
  1. Puertos: `BuscadorRutas` (con un tipo de filtros propio, no `clients.FiltrosRutas`), `ConsultorReputacion` y `ProveedorVial`.
  2. `BuscarCompatibles`: lista las rutas abiertas de la ventana; descarta duplicados, rutas no abiertas, sin cupos, sin conductor o fuera de la ventana; un trazado inválido se descarta con un log, no es un error; evalúa compatibilidad; si no quedan candidatas devuelve vacío sin llamar a reputación; consulta la reputación de cada conductor distinto en paralelo con un semáforo del tamaño de la concurrencia.
  3. Reputación: un conductor sin perfil se omite del resultado; cualquier otro fallo es `ErrorDependencia{reputacion}` y el HTTP responderá 503. Al final ordena y quita a los `en_observacion`.
  4. `PanelConductor`: consulta primero la reputación (perfil inexistente es 404; otro fallo es 503), luego las rutas del conductor, ordena por salida y calcula ocupados como total menos disponibles.
  5. `GenerarTrazado`: delega en el puerto `ProveedorVial`.
- **Hecho cuando:** `internal/app` solo importa `internal/domain`. Las pruebas cubren el 503 de reputación, el 404 de un conductor y el caso sin candidatas.
- **Verifica con:** `go test -race ./internal/app/...`

### Y-05. adapters/gateway: cliente base, token client_credentials y renovación única

- **Qué es:** Todas las llamadas salientes comparten un cliente base. Aquí vive también el proveedor de tokens que hoy está solo en la rama `yader` (PR #1 del repo viejo).
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/clientes.go:56-188`: `IDConductorValido` :56, `ConRequestID` :63, `nuevoClienteBase` :86 (solo http/https, sin redirecciones), `obtener` :117 (cabeceras Accept, X-Request-Id, X-Cluster-Secret, Bearer), `errorDeEstado` :170
  - Rama `origin/yader`, commit `9293f57`: `internal/clients/token.go` (162 líneas) y `token_test.go` (233, 6 pruebas), más los cambios de `clientes.go` y `cmd/rutas-mid/main.go` (`proveedorToken()`)
- **Destino (nuevo):** `internal/adapters/gateway/cliente.go`, `internal/adapters/gateway/token.go` y sus pruebas
- **Pasos:**
  1. Cliente base con GET, cabeceras y tope de respuesta de 4 MiB.
  2. `ProveedorToken`: POST `{GATEWAY_URL}/token` con `grant_type=client_credentials&client_id&client_secret`. Guarda el token en caché hasta 30 s antes de vencer; una renovación concurrente se hace una sola vez; si `expires_in` no es positivo vale 30 s.
  3. Ante un 401 renueva el token y reintenta una vez; un segundo 401 es error de credenciales; un 403 es permiso denegado y no se reintenta.
  4. Variables nuevas: GATEWAY_URL, RUTAS_CLIENT_ID y RUTAS_CLIENT_SECRET, REPUTACION_CLIENT_ID y REPUTACION_CLIENT_SECRET, TOKEN_TIMEOUT_MS (3000). El par id y secreto va junto y exige GATEWAY_URL; sin par se usa el `*_TOKEN` estático.
  5. Porta las 6 pruebas de `token_test.go`.
- **Hecho cuando:** Las 6 pruebas del token pasan. Un 403 nunca se reintenta (con prueba).
- **Verifica con:** `go test -race ./internal/adapters/gateway/...`

### Y-06. adapters/rutascrud: cliente del CRUD con paginación y traducción al dominio

- **Requisito** (R-HU4): "Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor."
- **Qué es:** El MID lee las rutas del CRUD por HTTP. Este adaptador traduce el JSON del CRUD a los tipos de `domain` (capa anticorrupción).
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/rutas.go:24-171`: `FiltrosRutas`, `ListarRutas` :69, `interpretarPagina` :81 (validación estricta), `ListarTodas` :117 (pagina, quita duplicados, error si pasa el tope), `consultaRutas` :150; constantes `LimitePagina=100`, `MaximoPaginas=100`
  - `internal/clients/rutas_test.go` (11 pruebas)
- **Destino (nuevo):** `internal/adapters/rutascrud/cliente.go` y su prueba
- **Pasos:**
  1. Implementa `BuscadorRutas` sobre el cliente de Y-05.
  2. Traduce cada ruta del JSON a `domain.Ruta` y rechaza lo que no cumpla el contrato.
  3. Pagina de 100 en 100 con tope de 100 páginas.
- **Hecho cuando:** Las 11 pruebas portadas pasan. Este paquete no importa nada del CRUD.
- **Verifica con:** `go test -race ./internal/adapters/rutascrud/...`

### Y-07. adapters/reputacion: 503 si falla, 404 descarta solo al conductor

- **Requisito** (R-HU5): "Como pasajero, quiero ver primero a los conductores confiables."
- **Qué es:** La insignia viene del servicio de reputación del grupo B.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/reputacion.go:16-108`: `Reputacion`, `NuevoClienteReputacion` :31, `Puntaje` :54 (GET `/perfiles/{id}/puntaje`), `validarPuntaje` :76
  - `internal/clients/reputacion_test.go` (6 pruebas)
- **Destino (nuevo):** `internal/adapters/reputacion/cliente.go` y su prueba
- **Pasos:**
  1. Implementa `ConsultorReputacion`. Un 404 es perfil no encontrado; cualquier otro estado distinto de 200 es dependencia no disponible; un fallo de red también.
  2. Valida la respuesta: puntaje en [0, 5], insignia válida, conteos mayores o iguales a 0, tasaCancelacion en [0, 1]. Una violación cuenta como no disponible.
- **Hecho cuando:** Las 6 pruebas portadas pasan.
- **Verifica con:** `go test -race ./internal/adapters/reputacion/...`

### Y-08. adapters/ors: timeout, un reintento, caché y degradación declarada

- **Qué es:** El enunciado pide para la API de tercero: tiempo máximo de espera, reintentos limitados, caché y plan de degradación.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/vial.go:20-158`: `ErrSinRutaVial`, `ClienteORS` :34, `NuevoClienteORS` :45, `Generar` :64, `consultar` :108, `copiarTrazado` :151
  - `internal/clients/vial_test.go` (3 pruebas)
- **Destino (nuevo):** `internal/adapters/ors/cliente.go` y su prueba
- **Pasos:**
  1. URL `{ORS_URL}/v2/directions/{perfil}/geojson`; el perfil debe ser `driving-car` o `driving-hgv`.
  2. POST con `Authorization: <clave>` (sin Bearer), cuerpo `{"coordinates": [[o], [d]]}` y `Accept: application/geo+json`.
  3. Caché por las dos coordenadas con TTL ORS_CACHE_TTL_S; se vacía al llegar a 1024 entradas; se consulta antes de revisar la clave.
  4. Dos intentos en total con 100 ms de pausa, solo ante fallos transitorios (red, 429, 500, 502, 503, 504). 404 o 422 es `ErrSinRutaVial` sin reintento. Sin clave: dependencia no disponible.
  5. Toma `features[0].geometry` y la valida con el dominio.
- **Hecho cuando:** Las pruebas cubren timeout, reintento, caché y 503 sin clave.
- **Verifica con:** `go test -race ./internal/adapters/ors/...`

### Y-09. adapters/http: /rutas/compatibles, /conductores/{id}/panel, /interno/trazados y /health

- **Requisito** (R-HU6): "Como conductor, quiero ver cómo va la ocupación de mis rutas y mi reputación."
- **Qué es:** Los handlers del MID traducen HTTP a casos de uso. El MID duplica a propósito los tres middlewares transversales del CRUD (identidad del gateway, CORS, JSON de error).
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/httpapi/server_mid.go:18-81` `RouterMID` y rutas :44-47
  - `internal/httpapi/mid.go:18-134`: `buscarRutasCompatibles`, `panelConductor` :36, `mapearErrorMID` :84
  - `internal/httpapi/mid_solicitudes.go:20-92` (`origenLat`, `origenLng`, `destinoLat`, `destinoLng`, `desde`, `hasta`)
  - `internal/httpapi/trazados.go:17-56` `generarTrazado`
  - Transversales: `errores.go`, `identidad.go`, `cors.go`, `middleware.go`, `solicitudes.go:211` `decodificar`
  - Pruebas: `mid_test.go` (13), `trazados_test.go` (4), `cors_test.go` (8), `cors_router_test.go` (2), `server_test.go` (1)
- **Destino (nuevo):** `internal/adapters/http/` (router, handlers, errores, identidad, cors, middleware); `internal/adapters/http/parametros.go` con `IDConductorValido`
- **Pasos:**
  1. `GET /rutas/compatibles`: `hasta` debe ser posterior a `desde`; latitudes en [-90, 90] y longitudes en [-180, 180]; fechas RFC3339Nano.
  2. `GET /conductores/{id}/panel`: 400 si el id está vacío o no cumple `^[A-Za-z0-9_-]{1,128}$` (mueve `IDConductorValido` aquí).
  3. `POST /interno/trazados`: valida origen y destino; sin proveedor vial es 503; `ErrSinRutaVial` es 422 `ruta_vial_no_encontrada`; otro fallo es 503 con `{servicio: "openrouteservice"}`; éxito es 200 con el `LineString`.
  4. Errores: dependencia caída es 503 `dependencia_no_disponible` con `detalle.servicio`; conductor sin perfil es 404; validación es 400; el resto 500.
  5. Reescribe las pruebas de integración contra un doble HTTP del CRUD y de reputación.
- **Hecho cuando:** Las pruebas HTTP portadas pasan. `main.go` solo lee config, crea adaptadores y arranca.
- **Verifica con:** `go test -race ./internal/adapters/http/...`

### Y-10. Llamadas por el gateway con alcances propios y OpenAPI del MID

- **Qué es:** Hoy las URLs de los vecinos son directas. Con el gateway cada llamada lleva su token y alcance. Además el contrato del MID no declara 403 ni OAuth2.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `cmd/rutas-mid/main.go:25-105` (URLs y tokens)
  - `api/rutas-mid.openapi.yaml:261` esquema actual y respuestas :275
- **Destino (nuevo):** `internal/config/config.go`; `api/rutas-mid.openapi.yaml`; README (sección de alcances)
- **Pasos:**
  1. Apunta RUTAS_CRUD_URL y REPUTACION_URL al gateway y usa el proveedor de tokens de Y-05 con el alcance mínimo de cada llamada.
  2. Pide al líder del gateway que otorgue también `rutas:leer` al MID Rutas: la tabla de alcances de la guía solo se lo da al MID Reservas, pero el MID Rutas también lee el CRUD. Deja el acuerdo por escrito en el README.
  3. OpenAPI: esquema `clientCredentials` con alcances por operación y respuestas 401 y 403 con `{codigo, mensaje, detalle}`. Alcances válidos: `rutas:leer`, `rutas:escribir`, `perfiles:leer`, `reservas:leer`.
- **Hecho cuando:** `swagger-cli validate` pasa. No queda ninguna llamada entre servicios fuera del gateway.
- **Verifica con:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml`

### Y-11. Un reintento limitado hacia los vecinos (CRUD y reputación)

- **Requisito** (R-HU4): "Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor."
- **Qué es:** Las llamadas a vecinos no reintentan: un tiempo agotado o un 5xx transitorio se vuelve 503 de inmediato.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - `internal/clients/clientes.go:117-170` `obtener` y `errorDeEstado`
  - `internal/clients/vial.go:64-108` (el patrón de reintento de ORS, que sí existe)
- **Destino (nuevo):** `internal/adapters/gateway/cliente.go`
- **Pasos:**
  1. Reintenta una vez ante tiempo agotado o 5xx, dentro del plazo ya definido, tanto para el CRUD como para reputación.
  2. Nunca reintentes ante 403 ni ante un 404.
  3. Pruebas con `httptest`: un 5xx seguido de un 200 responde bien; dos 5xx dan 503; un 403 no reintenta.
- **Hecho cuando:** Las tres pruebas pasan.
- **Verifica con:** `go test -race ./internal/adapters/gateway/...`

### Y-12. Test de arquitectura, Dockerfile, CI por PR y README

- **Qué es:** La regla hexagonal debe defenderse sola en CI y el servicio debe poder empaquetarse.
- **Fuente en el repo de referencia (commit 2cbae04):**
  - Plantilla de CI y Dockerfile que publica Kevin en `trip-forge-infra/docs/plantilla-ci/` (tarea K-05)
- **Destino (nuevo):** `internal/arquitectura_test.go`; `Dockerfile`; `.github/workflows/ci.yml`; `README.md`
- **Pasos:**
  1. `internal/arquitectura_test.go`: falla si `domain` importa `adapters`, `net/http` o `chi`, o si `app` importa `adapters`. Pruébalo una vez rompiendo la regla.
  2. Dockerfile multi-stage (distroless, nonroot) y workflow por pull request adoptando la plantilla de Kevin. Esta parte espera a K-05.
  3. Ajusta el README a lo real.
- **Hecho cuando:** El test falla si se rompe la regla. El PR corre verify e image; la publicación solo ocurre al fusionar.
- **Verifica con:** `go test ./internal/... && docker build -t mid .`


## 6. Flujo Scrumban

- Tablero: https://github.com/orgs/Subete-UD/projects/2 (Backlog, Ready, En curso, Revisión, Hecho).
- Máximo **2 tareas en curso** por persona. Toma la siguiente de Ready cuando termines una.
- Rama `feat/<n>-<slug>`, PR con `Closes #N`, revisión de otra persona (ciclo Kevin → Jhojan → Yader → Kevin) y squash.
- Nadie aprueba su propio PR. Aprobar es el botón **Approve**; un comentario no cuenta.

```bash
gh issue list -R Subete-UD/trip-forge-mid --assignee @me --label tarea
gh pr create --fill --body "Closes #N"
```

## 7. Prompts de arranque para tu agente

Pega primero el **prompt base** y luego el de la tarea que vas a hacer.

**Prompt base**
```text
Trabajo en trip-forge-mid (Go, hexagonal: domain <- app <- adapters). El repo solo tiene README; el código de referencia está en ../trip-forge-referencia (commit 2cbae04). Reglas: portar entendiendo, no copiar carpetas; un commit por paso verificable con tiempo real entre commits; nunca fechas falsas; mensajes en inglés; sin Co-Authored-By ni 'Generated with'; identidad de git = la mía; go vet y go test -race en verde antes de cada commit.
```

**Y-01**
```text
Tarea Y-01 de trip-forge-mid: Esqueleto del repo: módulo, config y /health. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: go.mod, mongo-driver, cmd/rutas-mid/main.go:25, ejecutar(), internal/httpapi/server_mid.go:18-81, RouterMID. Reescríbelo en `go.mod`, `.gitignore`, `.env.example`; `cmd/rutas-mid/main.go`; `internal/config/config.go`; `internal/adapters/http/servidor.go` (solo `/health`); carpetas `internal/domain` e `internal/app` con un `doc.go` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `go mod init github.com/Subete-UD/trip-forge-mid` y `go get github.com/go-chi/chi/v5@v5.5.0`. (2) `config.Config` con HTTP_ADDR (`127.0.0.1:8082`), RUTAS_CRUD_URL (`http://127.0.0.1:8081`), RUTAS_TIMEOUT_MS (3000), RUTAS_TOKEN, REPUTACION_URL (`http://127.0.0.1:8083`), REPUTACION_TIMEOUT_MS (2000), REPUTACION_TOKEN, REPUTACION_CONCURRENCIA (4), RADIO_M (800), ORS_URL (`https://api.openrouteservice.org`), ORS_API_KEY, ORS_PROFILE (`driving-car`), ORS_TIMEOUT_MS (4000), ORS_CACHE_TTL_S (3600), GATEWAY_SECRET, CORS_ORIGINS. (3) Servidor chi con `GET /health`, timeouts y apagado como en el CRUD. (4) `.env.example` solo con las variables del MID. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go vet ./... && go test ./... && go list -m all | grep -c mongo.
```

**Y-02**
```text
Tarea Y-02 de trip-forge-mid: Contrato OpenAPI del MID. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: api/rutas-mid.openapi.yaml, /health. Reescríbelo en `api/rutas-mid.openapi.yaml` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Copia el archivo tal cual desde el repo de referencia. (2) Léelo completo y anota en el PR las operaciones, sus parámetros y códigos de respuesta. (3) No cambies rutas ni campos. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml.
```

**Y-03**
```text
Tarea Y-03 de trip-forge-mid: internal/domain: geometría, proyección, ranking e Insignia. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/matching/matching.go:36-188, Punto, internal/matching/ranking.go:20-74, Insignia, internal/rutas/ruta.go:38-72, creacion.go:60-63,119, matching_test.go, ranking_test.go. Reescríbelo en `internal/domain/` (geometria.go, ranking.go, ruta.go) y sus pruebas respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Porta primero las pruebas. (2) Compatible es: distancia del origen al trazado menor que el radio, distancia del destino menor que el radio, y avance del origen estrictamente menor que el del destino (todo estricto). (3) La proyección toma cada segmento, calcula la fracción en un plano equirectangular (longitud escalada por el coseno de la latitud), la limita a [0, 1], interpola el punto más cercano y mide la distancia con Haversine. El avance es la longitud acumulada de los segmentos anteriores más la fracción por el largo del segmento. Gana la menor distancia; en empate, el menor avance. (4) Puntaje = `(distanciaOrigen + distanciaDestino) / 100 - puntajeConductor * 2`; menor es mejor. Se ordena por puntaje y, en empate, por id de ruta. `en_observacion` no es elegible. (5) Define tu propio `Ruta` (id, conductor, salida, cupos, estado, trazado), `Trazado` y `Punto` con la validación de coordenadas `[longitud, latitud]`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/domain/....
```

**Y-04**
```text
Tarea Y-04 de trip-forge-mid: internal/app: BuscarCompatibles, PanelConductor y puertos. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/mid/busqueda.go:25-322, NuevoServicio, internal/mid/panel.go:16-91, Panel, internal/clients/vial.go:23, mid_test.go. Reescríbelo en `internal/app/puertos.go`; `internal/app/busqueda.go`, `internal/app/panel.go`, `internal/app/trazado.go`; pruebas con dobles respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Puertos: `BuscadorRutas` (con un tipo de filtros propio, no `clients.FiltrosRutas`), `ConsultorReputacion` y `ProveedorVial`. (2) `BuscarCompatibles`: lista las rutas abiertas de la ventana; descarta duplicados, rutas no abiertas, sin cupos, sin conductor o fuera de la ventana; un trazado inválido se descarta con un log, no es un error; evalúa compatibilidad; si no quedan candidatas devuelve vacío sin llamar a reputación; consulta la reputación de cada conductor distinto en paralelo con un semáforo del tamaño de la concurrencia. (3) Reputación: un conductor sin perfil se omite del resultado; cualquier otro fallo es `ErrorDependencia{reputacion}` y el HTTP responderá 503. Al final ordena y quita a los `en_observacion`. (4) `PanelConductor`: consulta primero la reputación (perfil inexistente es 404; otro fallo es 503), luego las rutas del conductor, ordena por salida y calcula ocupados como total menos disponibles. (5) `GenerarTrazado`: delega en el puerto `ProveedorVial`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/app/....
```

**Y-05**
```text
Tarea Y-05 de trip-forge-mid: adapters/gateway: cliente base, token client_credentials y renovación única. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/clientes.go:56-188, IDConductorValido, origin/yader, 9293f57. Reescríbelo en `internal/adapters/gateway/cliente.go`, `internal/adapters/gateway/token.go` y sus pruebas respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Cliente base con GET, cabeceras y tope de respuesta de 4 MiB. (2) `ProveedorToken`: POST `{GATEWAY_URL}/token` con `grant_type=client_credentials&client_id&client_secret`. Guarda el token en caché hasta 30 s antes de vencer; una renovación concurrente se hace una sola vez; si `expires_in` no es positivo vale 30 s. (3) Ante un 401 renueva el token y reintenta una vez; un segundo 401 es error de credenciales; un 403 es permiso denegado y no se reintenta. (4) Variables nuevas: GATEWAY_URL, RUTAS_CLIENT_ID y RUTAS_CLIENT_SECRET, REPUTACION_CLIENT_ID y REPUTACION_CLIENT_SECRET, TOKEN_TIMEOUT_MS (3000). El par id y secreto va junto y exige GATEWAY_URL; sin par se usa el `*_TOKEN` estático. (5) Porta las 6 pruebas de `token_test.go`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/gateway/....
```

**Y-06**
```text
Tarea Y-06 de trip-forge-mid: adapters/rutascrud: cliente del CRUD con paginación y traducción al dominio. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/rutas.go:24-171, FiltrosRutas, internal/clients/rutas_test.go. Reescríbelo en `internal/adapters/rutascrud/cliente.go` y su prueba respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Implementa `BuscadorRutas` sobre el cliente de Y-05. (2) Traduce cada ruta del JSON a `domain.Ruta` y rechaza lo que no cumpla el contrato. (3) Pagina de 100 en 100 con tope de 100 páginas. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/rutascrud/....
```

**Y-07**
```text
Tarea Y-07 de trip-forge-mid: adapters/reputacion: 503 si falla, 404 descarta solo al conductor. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/reputacion.go:16-108, Reputacion, internal/clients/reputacion_test.go. Reescríbelo en `internal/adapters/reputacion/cliente.go` y su prueba respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Implementa `ConsultorReputacion`. Un 404 es perfil no encontrado; cualquier otro estado distinto de 200 es dependencia no disponible; un fallo de red también. (2) Valida la respuesta: puntaje en [0, 5], insignia válida, conteos mayores o iguales a 0, tasaCancelacion en [0, 1]. Una violación cuenta como no disponible. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/reputacion/....
```

**Y-08**
```text
Tarea Y-08 de trip-forge-mid: adapters/ors: timeout, un reintento, caché y degradación declarada. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/vial.go:20-158, ErrSinRutaVial, internal/clients/vial_test.go. Reescríbelo en `internal/adapters/ors/cliente.go` y su prueba respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) URL `{ORS_URL}/v2/directions/{perfil}/geojson`; el perfil debe ser `driving-car` o `driving-hgv`. (2) POST con `Authorization: <clave>` (sin Bearer), cuerpo `{"coordinates": [[o], [d]]}` y `Accept: application/geo+json`. (3) Caché por las dos coordenadas con TTL ORS_CACHE_TTL_S; se vacía al llegar a 1024 entradas; se consulta antes de revisar la clave. (4) Dos intentos en total con 100 ms de pausa, solo ante fallos transitorios (red, 429, 500, 502, 503, 504). 404 o 422 es `ErrSinRutaVial` sin reintento. Sin clave: dependencia no disponible. (5) Toma `features[0].geometry` y la valida con el dominio. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/ors/....
```

**Y-09**
```text
Tarea Y-09 de trip-forge-mid: adapters/http: /rutas/compatibles, /conductores/{id}/panel, /interno/trazados y /health. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/httpapi/server_mid.go:18-81, RouterMID, internal/httpapi/mid.go:18-134, buscarRutasCompatibles, internal/httpapi/mid_solicitudes.go:20-92, origenLat, internal/httpapi/trazados.go:17-56, generarTrazado, errores.go, identidad.go, mid_test.go, trazados_test.go. Reescríbelo en `internal/adapters/http/` (router, handlers, errores, identidad, cors, middleware); `internal/adapters/http/parametros.go` con `IDConductorValido` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `GET /rutas/compatibles`: `hasta` debe ser posterior a `desde`; latitudes en [-90, 90] y longitudes en [-180, 180]; fechas RFC3339Nano. (2) `GET /conductores/{id}/panel`: 400 si el id está vacío o no cumple `^[A-Za-z0-9_-]{1,128}$` (mueve `IDConductorValido` aquí). (3) `POST /interno/trazados`: valida origen y destino; sin proveedor vial es 503; `ErrSinRutaVial` es 422 `ruta_vial_no_encontrada`; otro fallo es 503 con `{servicio: "openrouteservice"}`; éxito es 200 con el `LineString`. (4) Errores: dependencia caída es 503 `dependencia_no_disponible` con `detalle.servicio`; conductor sin perfil es 404; validación es 400; el resto 500. (5) Reescribe las pruebas de integración contra un doble HTTP del CRUD y de reputación. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/http/....
```

**Y-10**
```text
Tarea Y-10 de trip-forge-mid: Llamadas por el gateway con alcances propios y OpenAPI del MID. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: cmd/rutas-mid/main.go:25-105, api/rutas-mid.openapi.yaml:261. Reescríbelo en `internal/config/config.go`; `api/rutas-mid.openapi.yaml`; README (sección de alcances) respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Apunta RUTAS_CRUD_URL y REPUTACION_URL al gateway y usa el proveedor de tokens de Y-05 con el alcance mínimo de cada llamada. (2) Pide al líder del gateway que otorgue también `rutas:leer` al MID Rutas: la tabla de alcances de la guía solo se lo da al MID Reservas, pero el MID Rutas también lee el CRUD. Deja el acuerdo por escrito en el README. (3) OpenAPI: esquema `clientCredentials` con alcances por operación y respuestas 401 y 403 con `{codigo, mensaje, detalle}`. Alcances válidos: `rutas:leer`, `rutas:escribir`, `perfiles:leer`, `reservas:leer`. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml.
```

**Y-11**
```text
Tarea Y-11 de trip-forge-mid: Un reintento limitado hacia los vecinos (CRUD y reputación). Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: internal/clients/clientes.go:117-170, obtener, internal/clients/vial.go:64-108. Reescríbelo en `internal/adapters/gateway/cliente.go` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) Reintenta una vez ante tiempo agotado o 5xx, dentro del plazo ya definido, tanto para el CRUD como para reputación. (2) Nunca reintentes ante 403 ni ante un 404. (3) Pruebas con `httptest`: un 5xx seguido de un 200 responde bien; dos 5xx dan 503; un 403 no reintenta. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test -race ./internal/adapters/gateway/....
```

**Y-12**
```text
Tarea Y-12 de trip-forge-mid: Test de arquitectura, Dockerfile, CI por PR y README. Lee en el repo de referencia (../trip-forge-referencia, commit 2cbae04) lo que indica la tarea: trip-forge-infra/docs/plantilla-ci/. Reescríbelo en `internal/arquitectura_test.go`; `Dockerfile`; `.github/workflows/ci.yml`; `README.md` respetando domain <- app <- adapters (los puertos los declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe primero las pruebas. (1) `internal/arquitectura_test.go`: falla si `domain` importa `adapters`, `net/http` o `chi`, o si `app` importa `adapters`. Pruébalo una vez rompiendo la regla. (2) Dockerfile multi-stage (distroless, nonroot) y workflow por pull request adoptando la plantilla de Kevin. Esta parte espera a K-05. (3) Ajusta el README a lo real. Haz un commit por paso verificable, con tiempo real entre commits, mensajes en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. Verifica con: go test ./internal/... && docker build -t mid ..
```

## 8. Lista de defensa

Responde en voz alta antes de mirar el archivo. Si te falta el mecanismo, abre la fuente.

- **¿Cómo sabe el MID que un carro va en sentido contrario?**
  `matching.go:94` `Compatible()` (referencia): origen y destino a menos del radio y el avance del origen estrictamente menor que el del destino. El avance (`AvanceM`) es la distancia recorrida sobre el trazado hasta la proyección del punto.
- **¿Cuál es la fórmula del ranking y por qué menor es mejor?**
  `ranking.go:55` `Puntaje`: `(distO + distD)/100 - puntajeConductor*2`.
- **¿Por qué reputación caída da 503 pero un 404 de un solo conductor solo lo descarta?**
  `internal/mid/busqueda.go:168` `Buscar` y `consultarReputaciones` :263.
- **¿Qué hace el cliente de ORS ante un fallo y por qué se declara la degradación?**
  `vial.go:64-108`: dos intentos solo ante fallos transitorios, 404 o 422 es sin ruta, sin clave es 503.
- **¿Cómo se renueva un token y por qué un 403 no se reintenta?**
  `adapters/gateway/token.go`: renueva una vez ante 401; 403 es un permiso que otro intento no arregla.
- **¿Por qué el MID tiene sus propios tipos `Ruta` y `Trazado` en vez de importar los del CRUD?**
  Capa anticorrupción: cada servicio se despliega y cambia por separado.
