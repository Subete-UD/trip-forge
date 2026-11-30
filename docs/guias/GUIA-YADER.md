# Guía de Yader (trip-forge-mid)

Esta guía es para ti y para el agente de código que corres en tu terminal (Claude Code u otro). Dice qué repo es tuyo, qué reglas no se negocian, cómo se commitea y qué tareas haces, en qué orden y con qué comando verificas cada una. Prosa en español; comandos, identificadores y mensajes de commit en inglés.

Los paths que aparecen como `viejo -> nuevo` existen hoy en el repo `Subete-UD/trip-forge` (monorepo). Los marcados `(nuevo)` los creas tú.

## 1. Rol y repo a cargo

Eres dueño de `Subete-UD/trip-forge-mid`: el MID de búsqueda y panel del conductor del grupo A. Cubre R-HU4, R-HU5 y R-HU6 y el consumo del API de tercero (openrouteservice). Hoy ese código vive en el monorepo (`cmd/rutas-mid`, `internal/matching`, `internal/mid`, `internal/clients`, parte de `internal/httpapi`). Tu trabajo es separarlo, ordenarlo en hexágono y cerrar los huecos de la auditoría.

El MID no tiene base de datos: pide rutas al CRUD por HTTP, pide reputación al grupo B por el gateway y pide trazados a openrouteservice. Calcula distancias, sentido del trayecto y ranking.

Regla de dependencia: `domain <- app <- adapters`. `cmd/rutas-mid/main.go` es el único que conoce a todos y los une.

```
trip-forge-mid/
  cmd/rutas-mid/main.go            # composición: Config -> adaptadores -> casos de uso -> HTTP
  internal/domain/                 # (nuevo) geometría, proyección, ranking, Insignia, Ruta, Trazado, Reputacion
  internal/app/                    # (nuevo) BuscarCompatibles, PanelConductor, GenerarTrazado + puertos.go
  internal/adapters/http/          # (nuevo) chi, DTO, errores {codigo,mensaje,detalle}, X-Cluster-Secret, CORS, /health
  internal/adapters/rutascrud/     # (nuevo) cliente del CRUD + traducción JSON -> domain (anticorrupción)
  internal/adapters/reputacion/    # (nuevo) cliente de GET /perfiles/{id}/puntaje
  internal/adapters/ors/           # (nuevo) cliente de openrouteservice con plazo, reintento y caché
  internal/adapters/gateway/       # (nuevo) cliente HTTP base y token client credentials (compartido por los dos clientes)
  internal/config/                 # (nuevo) struct Config desde variables de entorno
  internal/arquitectura_test.go    # (nuevo) falla si se rompe la regla de dependencia
  api/rutas-mid.openapi.yaml       # ya existe
  test/integration/                # mid_busqueda_test.go y mid_panel_test.go ya existen
```

`internal/adapters/gateway` es la única excepción a "un paquete por adaptador": los clientes de rutas y de reputación comparten el cliente base y el proveedor de token. Es una propuesta; si Kevin prefiere copiarlo en cada adaptador, se copia.

### El punto de diseño que más se pregunta: el MID no importa nada del CRUD

Hoy el MID usa `rutas.LineString` (30 usos) del paquete `internal/rutas`, que es dominio del CRUD. Si eso sobrevive, un cambio en el CRUD rompe el MID y los dos repos dejan de ser independientes.

En el repo nuevo el dominio del MID tiene su propio `Ruta` y `Trazado`, pequeños y de solo lectura. Cuando el CRUD responde JSON, el adaptador `adapters/rutascrud` lo decodifica en su DTO privado y lo traduce a `domain.Ruta`. Eso es una capa anticorrupción: el formato del CRUD termina en el adaptador y el dominio nunca lo ve. Duplicar estos tipos pequeños es deliberado, no descuido; el README del repo lo dice y `arquitectura_test.go` lo protege. La misma lógica aplica a la respuesta: `adapters/http` arma su propio DTO de salida, el dominio no lleva etiquetas JSON.

### Primer paso

El repo `Subete-UD/trip-forge-mid` ya existe y está subido: Kevin ya dividió el historial (script `docs/guias/scripts/dividir-repos.sh` del repo viejo; el hook de Kevin bloquea `filter-repo` en sus sesiones de agente, por eso lo corre él en su terminal) y subió el resultado desde `origin/main` de `trip-forge`, así que `docs/guias` no está en tu repo. Tú no corres `filter-repo` ni reescribes nada. El repo contiene los commits originales de Jhojan del historial compartido. En `main` ya están, como primeros commits de Kevin, el `README.md` breve, `docs/arquitectura.svg`, `.github/workflows/validar-tarea.yml` y `PULL_REQUEST_TEMPLATE.md`. `main` está protegida (PR + 1 aprobación, admins incluidos).

Tu primera acción:

```bash
git clone git@github.com:Subete-UD/trip-forge-mid.git
cd trip-forge-mid
git config user.email          # debe ser el tuyo, no el de Kevin ni el de Jhojan
git shortlog -sn               # debe mostrar a Jhojan con sus commits originales
gh issue list -R Subete-UD/trip-forge-mid --assignee @me --label tarea   # tus tareas; nunca por números viejos
```

Las issues del repo viejo se transfirieron a los repos nuevos y sus números cambiaron. Luego empieza la tarea Y-01 (sección 4). El repo hereda un `.github/workflows/go.yml` que valida los dos YAML y corre `docker compose config`; tras la división eso falla (no existen `api/rutas-crud.openapi.yaml` ni `compose.yaml`), así que todo PR sale en rojo hasta que el primer commit de Y-01 lo recorta. Si algo de lo que trae el repo no coincide con lo que dice esta guía (por ejemplo `internal/rutas` no vino), pregúntale a Kevin qué rutas conservó el filtro antes de improvisar.

## 2. Reglas de oro

- Dependencia `domain <- app <- adapters`. `domain` no importa `adapters`, `net/http`, `chi` ni nada del CRUD. `app` no importa `adapters`.
- Los puertos (interfaces) los declara `internal/app` en `puertos.go`, no los adaptadores. Los adaptadores los implementan.
- `domain` no lee entorno, no hace HTTP, no registra logs.
- Código corto y plano: funciones pequeñas, sin generics, sin capas ni "managers" extra, sin patrones que el enunciado no pide.
- Identificadores de dominio en español, como el código actual (`Buscar`, `Puntaje`, `DistanciaOrigenM`).
- Sin comentarios que repitan el código. Comenta solo el porqué no obvio (por ejemplo el orden `[longitud, latitud]`).
- Coordenadas siempre `[longitud, latitud]` en GeoJSON; metros como unidad en el dominio; fechas en UTC.
- No toques un contrato (`api/rutas-mid.openapi.yaml`) sin tocar sus pruebas en el mismo cambio, y viceversa.
- Nunca imprimas tokens, secretos ni datos de pasajeros en logs. Las claves viven en el entorno.
- `internal/arquitectura_test.go` (lo creas en Y-09) debe estar siempre en verde. Si falla, el cambio está mal ubicado.
- Un agente por archivo compartido: `go.mod`, `go.sum` y el contrato OpenAPI los edita una sola persona a la vez. Eres tú, pero no los dejes a medias entre dos ramas.

## 3. Regla de commits

Esta regla la pidió Kevin y la revisan en la defensa.

- **Un commit por paso verificable.** Cambias algo, corres los tests del paquete que tocaste, commiteas. El siguiente cambio es el siguiente commit.
- **Prohibido acumular commits.** No quiero ver veinte commits con la misma fecha y hora. Los commits salen a medida que avanza el trabajo, con tiempo real entre uno y otro.
- **Nunca reescribas ni falsees fechas.** No uses `GIT_AUTHOR_DATE`, `GIT_COMMITTER_DATE`, `--date`, ni `git rebase` para repartir commits en el tiempo. Tampoco los crees todos juntos al final de la sesión.
- **Identidad antes de empezar.** Corre `git config user.email`. Tiene que ser el correo de tu cuenta de GitHub. Si no lo es: `git config user.email "<tu correo>"` y `git config user.name "<tu usuario>"` solo en este repo.
- **Sin atribución de herramientas.** Ningún `Co-Authored-By`, ninguna línea "Generated with Claude Code" ni similar, ni en commits ni en la descripción del PR (regla de repos universitarios). Si tu agente las agrega por defecto, díselo en el prompt y revisa con `git log -3 --format=%B` antes de subir.
- **Mensajes en inglés** con prefijo convencional: `feat`, `fix`, `refactor`, `docs`, `ci`, `test`. Ejemplos: `refactor(domain): move matching package into internal/domain`, `feat(rutascrud): translate CRUD route JSON into domain types`, `test(ors): cover expired cache and 422 without retry`.
- **Un PR por tarea, de 3 a 8 commits**, con `Closes #N` en la descripción. Si te salen más de 8, la tarea es demasiado grande: avísale a Kevin para partir la issue.

Cada tarea de la sección 4 trae pasos numerados. Cada paso es, como mucho, un commit.

## 4. Tus tareas (Y-01 a Y-10)

Orden: Y-01 primero. Después Y-02 -> Y-03 -> Y-04/Y-05/Y-06 (independientes entre sí, pero todas después de Y-03) -> Y-07 -> Y-08 -> Y-09 -> Y-10. Los textos entre «comillas» son del enunciado del clúster (`X1.cluster-subete.md`). Lo que hace falta de los otros grupos (gateway, reputación) está en `PROPUESTA-GRUPO-A.md`. Tanto `X1.cluster-subete.md` como `PROPUESTA-GRUPO-A.md` viven ahora en `trip-forge-infra`, carpeta `docs/`. Y-04 e Y-08 son las issues transferidas (token del PR #1 con reintento, y enrutar por el gateway); las demás las crea Kevin en este repo. Y-10 queda bloqueada por K-06: Kevin publica la plantilla de CI en `trip-forge-infra`, `docs/plantilla-ci/`, y hasta que exista no abras ese PR.

Contexto de los 10 PR: cada uno debe dejar el repo compilando y con `go test ./...` en verde. Por eso las migraciones dejan puentes provisionales que la tarea siguiente retira; cada tarea dice cuáles.

### Y-01 Repo nuevo desde el historial

- **Requisito** (sección 2): «Cada grupo entrega un CRUD y un MID (con al menos dos endpoints), contrato OpenAPI de cada API y consumo de un API de tercero (sección 7).» El MID debe compilar y desplegarse solo.
- **Objetivo:** módulo renombrado, solo código del MID, sin `mongo-driver`, build y tests en verde.
- **Archivos:**
  - `.github/workflows/go.yml` (heredado): valida solo `api/rutas-mid.openapi.yaml`, quita `docker compose config` y conserva `go vet`, `go test` y `go build`. Es el primer commit: sin él todo PR sale en rojo.
  - `.env.example` (heredado, no es nuevo): ajústalo; quita las variables del CRUD (`MONGODB_*`, `MID_URL`, `MID_TIMEOUT_MS` y similares) y deja las del MID.
  - `go.mod`: `module github.com/git-init-ud/trip-forge` -> `module github.com/Subete-UD/trip-forge-mid`; actualiza los imports en todos los `.go`.
  - Se quedan: `cmd/rutas-mid`, `internal/clients`, `internal/matching`, `internal/mid`, `api/rutas-mid.openapi.yaml`, `test/integration/mid_*`, y de `internal/httpapi` solo `mid.go`, `mid_solicitudes.go`, `server_mid.go`, `trazados.go`, `identidad.go`, `cors.go`, `middleware.go`, `errores.go`, `server.go`.
  - `internal/rutas` se queda **de forma provisional**: el MID aún la usa (`LineString`, `ErrorValidacion`, `ValidarPunto`). Se borra al final de Y-07.
  - Salen: `cmd/rutas-crud`, `cmd/seed`, `internal/mongorutas`, `internal/httpapi/rutas.go`, `internal/httpapi/solicitudes.go`, `api/rutas-crud.openapi.yaml`, `test/integration/crud_*` y `cupos_test.go`, y `ClienteGeneradorMID` de `internal/clients/vial.go` (es del CRUD: lo hace Jhojan en J-06; no lo copies).
  - `internal/httpapi/solicitudes.go -> internal/httpapi/cuerpo.go`: antes de borrar `solicitudes.go`, rescata `maxCuerpo`, `decodificar` y `errorDeDecodificacion`, que usa `trazados.go`.
  - `internal/httpapi/errores.go`: borra `responderError` y `mapearError` (son del CRUD); conserva `errorRespuesta`, `responderJSON`, los códigos y `mensajeDeValidacion`.
  - `internal/httpapi/server.go`: se queda, pero quita `ServirRutas(ctx, almacen AlmacenRutas, ...)` (usa `AlmacenRutas` y `RouterRutas`, que viven en `rutas.go`, el archivo que borras); conserva `direccion`, `salud` y `router`.
  - `internal/httpapi/cors_router_test.go`: borra `TestRouterRutasPermiteSwagger` (usa `RouterRutas` y `almacenFalso` de `rutas_test.go`). Si otro test que se queda necesita `almacenFalso`, cópialo a `ayudas_test.go`; si no, déjalo ir.
  - `internal/httpapi/trazados_test.go`: salen los tres primeros tests (usan `RouterRutas`); se queda `TestMIDGeneracionValidaEntradaYMapeaProveedor`. Los helpers de `rutas_test.go` que usan los tests del MID (`decodificarError`, `solicitar*`, `rutaEjemplo`) se copian a un `ayudas_test.go`.
  - `test/integration/mid_*_test.go` usan `nuevoAmbiente` (un CRUD real). Aparca esos dos archivos con `//go:build integracion_pendiente` en la primera línea; Y-07 los reescribe.
- **Pasos:** (1) `ci: trim the inherited workflow`; (2) renombrar módulo; (3) borrar lo del CRUD; (4) rescatar `cuerpo.go` y recortar `errores.go` y `server.go`; (5) recortar tests y aparcar integración; (6) `go mod tidy`; (7) ajustar `.env.example`.
- **Hecho:** `go build ./...`, `go vet ./...` y `go test ./...` en verde; `go list -m all` no menciona `mongo`; el PR muestra el workflow en verde.
- **Verificación:** `go build ./... && go test ./... && test -z "$(go list -m all | grep mongo)"`

### Y-02 `internal/domain`: geometría, proyección, ranking

- **Requisito R-HU4:** «Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor.» Con el criterio: «Una ruta que pasa cerca del destino pero lejos del origen no aparece. Una ruta en sentido contrario tampoco.» Y de la sección 4.2: «El trazado debe pasar a menos de 800 m del origen del pasajero **y** a menos de 800 m de su destino (variable `RADIO_M`).» «El orden importa: el punto del trazado más cercano al origen debe aparecer **antes** que el cercano al destino (si no, el carro va en sentido contrario).»
- **Objetivo:** todo lo puro en `internal/domain`, sin importar nada fuera de la biblioteca estándar, más los tipos propios `Ruta`, `Trazado` y `Reputacion`.
- **Archivos:**
  - `internal/matching/matching.go -> internal/domain/geometria.go` (`Punto`, `Proyeccion`, `Evaluacion`, `Evaluar`, `Compatible`, `ProyectarSobreTrazado`, `DistanciaMetros`).
  - `internal/matching/ranking.go -> internal/domain/ranking.go` (`Insignia`, `Candidato`, `Puntaje`, `OrdenarCandidatos`).
  - `internal/matching/matching_test.go -> internal/domain/geometria_test.go` y `ranking_test.go -> internal/domain/ranking_test.go` (16 tests que ya pasan).
  - `internal/domain/ruta.go` (nuevo): `Ruta`, `Lugar`, `Estado`, `Trazado` y `NuevoTrazado`.
  - `internal/domain/reputacion.go` (nuevo): `Reputacion`, que sustituye a `clients.Reputacion` (la que incrusta `matching.Insignia`).
  - Borra `internal/matching`. Cambia `matching.` por `domain.` en `internal/mid`, `internal/clients` y `internal/httpapi`.
- **Forma sugerida de `ruta.go`:**
  ```go
  type Trazado []Punto // orden de GeoJSON ya separado en Punto{Latitud, Longitud}

  func NuevoTrazado(puntos []Punto) (Trazado, error) // >= 2 puntos válidos, si no ErrTrazadoInvalido

  type Ruta struct {
      ID, ConductorID                 string
      Origen, Destino                 Lugar
      Trazado                         Trazado
      Salida                          time.Time
      CuposTotales, CuposDisponibles  int
      PrecioTotal                     int64
      Estado                          Estado
  }
  func (r Ruta) Ocupados() int { return r.CuposTotales - r.CuposDisponibles }
  ```
- **Pasos:** (1) `git mv` de matching y sus tests, ajustar imports; (2) `ruta.go` con prueba de `NuevoTrazado`; (3) `reputacion.go`; (4) puente: `internal/clients` y `internal/mid` ya compilan contra `domain` (la conversión `rutas.Ruta -> domain.Ruta` queda provisional en `internal/clients/rutas.go`; Y-04 la mueve).
- **Hecho:** los 16 tests siguen pasando sin cambiar su lógica; `domain` no importa nada que no sea stdlib.
- **Verificación:** `go test ./internal/domain/... && test -z "$(go list -deps ./internal/domain | grep '\.' | grep -v trip-forge-mid)"`

### Y-03 `internal/app`: casos de uso y puertos

- **Requisito R-HU6:** «Como conductor, quiero ver cómo va la ocupación de mis rutas y mi reputación.» Y del endpoint 2: «Devuelve las rutas del conductor con su ocupación (`cupos ocupados / cupos totales`) y, junto con ellas, su puntaje e insignia actuales (consulta a Pasajeros y reputación). Si el conductor no tiene rutas, 200 con lista vacía. Si el perfil no existe, 404.» R-HU4 y R-HU5 siguen cubiertos por `BuscarCompatibles`.
- **Objetivo:** casos de uso sin HTTP, sin `clients` y sin `rutas`; los puertos los declara `app`.
- **Archivos:**
  - `internal/mid/busqueda.go -> internal/app/buscar.go` (`Buscar`, `consultarReputaciones`, `conductoresDistintos`).
  - `internal/mid/panel.go -> internal/app/panel.go` (`Panel`). `puntosDelTrazado` no viene: es traducción de GeoJSON y se va a `adapters/rutascrud` en Y-04.
  - `internal/app/puertos.go` (nuevo): `BuscadorRutas`, `ConsultorReputacion`, `ProveedorVial` y el tipo `FiltroRutas` (sustituye a `clients.FiltrosRutas`).
  - `internal/app/errores.go` (nuevo): `ErrorDependencia`, `ServicioRutas`, `ServicioReputacion`, `ErrConductorNoEncontrado` (de `internal/mid`) y los nuevos `ErrPerfilNoEncontrado` y `ErrSinRutaVial`, que los adaptadores envuelven (hoy están en `internal/clients/clientes.go` y `vial.go`).
  - `internal/app/contexto.go` (nuevo): `ConRequestID` y `RequestIDDe` (hoy en `internal/clients/clientes.go`).
  - `internal/app/trazado.go` (nuevo): `GenerarTrazado`, que llama al puerto `ProveedorVial` (la interfaz `GeneradorVial` de `internal/clients/vial.go` pasa a ser el puerto).
  - `internal/mid/mid_test.go -> internal/app/*_test.go`. Borra `internal/mid`.
  - Los tipos `Coincidencia`, `ResultadoBusqueda`, `Panel` pierden las etiquetas JSON y usan `domain.Ruta`.
- **Pasos:** (1) `puertos.go` y `errores.go`; (2) mover `Buscar` y sus tests; (3) mover `Panel` y sus tests; (4) `GenerarTrazado` con prueba; (5) ajustar `httpapi` y `cmd/rutas-mid` para que compilen contra `app`.
- **Hecho:** `app` solo importa `domain` y stdlib; los 20 tests de `internal/mid` pasan desde su nuevo lugar con dobles que implementan los puertos.
- **Verificación:** `go test ./internal/app/... && test -z "$(go list -deps ./internal/app | grep adapters)"`

### Y-04 `adapters/rutascrud` con el cliente de tokens (PR #1) y reintento acotado

- **Requisito R-HU4:** «Busca rutas `abiertas` con cupos, con salida entre `desde` y `hasta`.» Y de la sección 3: alcance `rutas:leer`, «Consultar rutas».
- **Objetivo:** cliente del CRUD que implementa `app.BuscadorRutas`, traduce el JSON del CRUD a `domain` (capa anticorrupción), trae el cliente de tokens del PR #1 y reintenta con límite, nunca ante 403 (es la issue transferida de esta tarea).
- **Archivos:**
  - `internal/clients/rutas.go -> internal/adapters/rutascrud/cliente.go` (`ListarRutas`, `ListarTodas`, `interpretarPagina`, `consultaRutas`); su test pasa a `cliente_test.go`.
  - `internal/adapters/rutascrud/traduccion.go` (nuevo): `rutaJSON` (DTO privado con las etiquetas del CRUD) y `aDominio`, que reemplaza a `puntosDelTrazado` de `internal/mid/panel.go` y a la conversión provisional de Y-02. `[lng, lat]` entra como `NuevoPunto(posicion[1], posicion[0])`.
  - `internal/clients/clientes.go -> internal/adapters/gateway/cliente.go` (`clienteBase`, `obtener`, `errorDeEstado`).
  - Tu PR #1: `internal/clients/token.go -> internal/adapters/gateway/token.go` y `token_test.go`. Los archivos están en la rama `yader` del repo viejo:
    ```bash
    git clone git@github.com:Subete-UD/trip-forge.git ../trip-forge
    git -C ../trip-forge show origin/yader:internal/clients/token.go > internal/adapters/gateway/token.go
    git -C ../trip-forge show origin/yader:internal/clients/token_test.go > internal/adapters/gateway/token_test.go
    ```
    Trae también lo que ese PR cambió en `clientes.go` (renovar una vez ante 401, `ErrCredenciales`, `ErrPermisoDenegado` sin reintento ante 403), en `cmd/rutas-mid/main.go` y en `.env.example`. El PR #1 se cierra como reemplazado cuando este PR se fusione; eso lo hace Kevin.
  - `internal/clients/` queda vacío para rutas; borra lo migrado.
- **Reintento acotado** (en `gateway/cliente.go`, así también lo recibe reputación): un reintento solo para GET, solo ante error de red, 502, 503 o 504, con 100 ms de pausa y dentro del mismo plazo del contexto. Nunca ante 4xx: un 403 es una respuesta, no una falla; un 404 es un dato.
- **Pasos:** (1) copiar `token.go` y su test; (2) mover `clienteBase` a `adapters/gateway`; (3) mover el cliente de rutas y su test; (4) DTO + `aDominio` con test de orden lng/lat y trazado inválido; (5) reintento con tests (`503` luego `200` = 2 llamadas; `403` = 1 llamada; `404` = 1 llamada); (6) cablear en `cmd/rutas-mid/main.go`.
- **Hecho:** aserción `var _ app.BuscadorRutas = (*Cliente)(nil)` compila; los tests de arriba pasan; nada del paquete importa `internal/rutas`.
- **Verificación:** `go test -race ./internal/adapters/rutascrud/... ./internal/adapters/gateway/...`

### Y-05 `adapters/reputacion`: 503 si falla, 404 descarta solo al conductor

- **Requisito R-HU5:** «Como pasajero, quiero ver primero a los conductores confiables.» Con el criterio: «Con dos rutas igual de cercanas, la del conductor con mejor puntaje va primera.» Y: «Para cada ruta consulta el puntaje del conductor a Pasajeros y reputación.» «Excluye conductores con insignia `en_observacion`.» En el panel: «Si el perfil no existe, 404.»
- **Objetivo:** cliente de `GET /perfiles/{id}/puntaje` que devuelve `domain.Reputacion`, valida la respuesta del proveedor y distingue 404 (perfil inexistente) de cualquier otro fallo.
- **Archivos:**
  - `internal/clients/reputacion.go -> internal/adapters/reputacion/cliente.go` (`Puntaje`, `validarPuntaje`, `enRango`); test a `cliente_test.go`.
  - `clients.Reputacion` desaparece: el adaptador devuelve `domain.Reputacion`.
  - 404 -> error que envuelve `app.ErrPerfilNoEncontrado`. Cualquier otro (red, plazo, 5xx, JSON inválido, puntaje fuera de 0..5, insignia inválida) -> error que `app` trata como dependencia no disponible.
  - `IDConductorValido` (regexp `^[A-Za-z0-9_-]{1,128}$`) **no se copia aquí**: la usa el handler del panel (`internal/httpapi/mid.go:43`), así que es de la capa HTTP. Mientras Y-07 no exista, déjala en un archivo pequeño `internal/clients/id.go` (puente) para que el handler compile; Y-07 la mueve a `adapters/http`. El adaptador arma la URL con `url.PathEscape`.
- **Pasos:** (1) mover cliente y tests (sin `IDConductorValido`, que queda en `clients/id.go`); (2) devolver `domain.Reputacion`; (3) envolver `app.ErrPerfilNoEncontrado`; (4) prueba de que 403 y 5xx no se confunden con 404; (5) aserción de interfaz con `app.ConsultorReputacion`.
- **Hecho:** `errors.Is(err, app.ErrPerfilNoEncontrado)` solo es cierto con 404; un `puntaje` de 7 o una insignia desconocida dan error.
- **Verificación:** `go test -race ./internal/adapters/reputacion/... ./internal/app/...`

### Y-06 `adapters/ors`: API de tercero con plazo, un reintento, caché y degradación declarada

- **Requisito** (sección 7): «Recuerden: tiempo máximo de espera, reintentos limitados, caché, plan de degradación declarado en el OpenAPI y simulación en las pruebas.»
- **Objetivo:** el cliente de openrouteservice vive detrás del puerto `app.ProveedorVial`, devuelve `domain.Trazado` y cumple los cuatro puntos de la cita.
- **Archivos:**
  - `internal/clients/vial.go -> internal/adapters/ors/cliente.go` (`ClienteORS`, `Generar`, `consultar`, caché, `copiarTrazado`); test `vial_test.go -> cliente_test.go`.
  - Valida el trazado con `domain.NuevoTrazado` en vez de `rutas.ValidarTrazado`.
  - `ErrSinRutaVial` pasa a `app.ErrSinRutaVial`.
  - `ClienteGeneradorMID` (en el mismo `vial.go`) es del CRUD: no se migra.
- **Qué ya hay** (verifícalo antes de escribir nada): plazo `ORS_TIMEOUT_MS` (4000), un reintento ante 429/500/502/503/504 con 100 ms, caché por 4 coordenadas con TTL `ORS_CACHE_TTL_S` (3600) y tope de 1024 entradas, `ORS_API_KEY` solo del entorno. Tres tests lo cubren: `TestORSReintentoCacheYCabeceras`, `TestORSSinTrayectoYDegradacion`, `TestORSRespetaContextoYClaveAusente`.
- **Qué completar:** tests que falten entre estos casos: caché con TTL vencido vuelve a pedir; 422 y 404 no reintentan; 429 reintenta una vez y a la segunda falla; sin `ORS_API_KEY` no se llama a ORS y no hay caché que servir. Documenta la degradación en la descripción de `/interno/trazados` del OpenAPI (sin caché y ORS caído: 503 `dependencia_no_disponible`; trayecto imposible: 422 `ruta_vial_no_encontrada`).
- **Pasos:** (1) mover cliente y tests; (2) tipos de `domain`/`app`; (3) tests faltantes; (4) texto del OpenAPI.
- **Hecho:** ningún test llama a internet (todo con `httptest`); el OpenAPI describe el plan de degradación.
- **Verificación:** `go test -race ./internal/adapters/ors/...`

### Y-07 `adapters/http`: los cuatro endpoints

- **Requisito** (sección 2): «Cada grupo entrega un CRUD y un MID (con al menos dos endpoints), contrato OpenAPI de cada API y consumo de un API de tercero (sección 7).» Búsqueda: «Si no hay resultados, 200 con lista vacía.» Sección 10: «`/health` que responde 200.» «Rechazo de peticiones sin la cabecera secreta del gateway.»
- **Objetivo:** `GET /rutas/compatibles`, `GET /conductores/{id}/panel`, `POST /interno/trazados`, `GET /health` sobre los casos de uso, con DTO propios; `cmd/rutas-mid/main.go` queda en composición pura; `internal/rutas`, `internal/clients`, `internal/mid` e `internal/httpapi` desaparecen.
- **Archivos:**
  - `internal/httpapi/mid.go -> internal/adapters/http/buscar.go` y `panel.go` (handlers) y `errores.go` (`mapearErrorMID`: 400 validación, 503 `dependencia_no_disponible` con `detalle.servicio`, 404, 500).
  - `internal/httpapi/mid_solicitudes.go -> internal/adapters/http/parametros.go` (`leerBusqueda`, `numeroObligatorio`, `fechaObligatoria`). Aquí también aterriza `IDConductorValido` (puente en `internal/clients/id.go` desde Y-05), porque el handler del panel (`mid.go:43`) la usa.
  - `internal/httpapi/server_mid.go -> internal/adapters/http/router.go` (`RouterMID`, `ServirMID`; orden del middleware: request id, registro, CORS, secreto del gateway, recuperación).
  - `internal/httpapi/trazados.go -> internal/adapters/http/trazados.go` (handler de `/interno/trazados`; contiene `generarTrazado`, es del MID aunque lo llame el CRUD).
  - `identidad.go`, `cors.go`, `middleware.go`, `server.go`, `cuerpo.go` (de Y-01) -> `internal/adapters/http/` con el mismo nombre. Son los archivos transversales que se duplican a propósito en cada servicio.
  - `internal/adapters/http/dto.go` (nuevo): JSON de salida de `Coincidencia`, `Panel` y la ruta (con `trazado` como GeoJSON `LineString`). `rutas.ErrorValidacion` se reemplaza por un `errorValidacion` local con `campo` y `motivo`.
  - `cmd/rutas-mid/main.go` y `internal/config/config.go` (nuevo): `variable`, `milisegundos`, `numeroPositivo`, `enteroPositivo` pasan a `config`; `main` solo hace `Cargar()`, crea adaptadores, casos de uso y arranca.
  - Tests: `internal/httpapi/{mid_test,cors_test,cors_router_test,server_test,main_test,trazados_test}.go` -> `internal/adapters/http/`.
  - `test/integration/mid_busqueda_test.go` y `mid_panel_test.go`: quita la etiqueta `integracion_pendiente` de Y-01 y cambia `nuevoAmbiente` por un doble del CRUD (`httptest` que responde `GET /rutas` con `{"items":[...],"total":N,"limit":100,"offset":0}`). Conserva el doble de reputación que ya tienen.
  - Borra `internal/rutas`, `internal/clients`, `internal/mid`, `internal/httpapi`.
- **Pasos:** (1) mover handlers, parámetros y router con sus tests; (2) DTO y `errorValidacion`; (3) `internal/config` y `main`; (4) reescribir integración con doble de CRUD; (5) borrar los paquetes viejos.
- **Hecho:** `grep -rn "internal/rutas\|internal/clients\|internal/mid\|internal/httpapi" --include=*.go .` no devuelve nada; 503 de reputación caída y 404 de panel con perfil inexistente salen en los tests de integración.
- **Verificación:** `go test -race ./internal/adapters/http/... ./test/integration/...`

### Y-08 Toda llamada entre servicios por el gateway, con credencial propia

- **Requisito** (sección 3, alcances): `perfiles:leer`, «Consultar perfiles y puntajes», que usan «MID Rutas, MID Reservas». Y `rutas:leer`, «Consultar rutas». Sección 8: el líder del gateway debe «Garantizar el enrutamiento por prefijo (`/rutas`, `/perfiles`, `/reservas`) y que el endpoint de token funciona.» Es la issue transferida de esta tarea.
- **Objetivo:** el MID llama al CRUD y a reputación solo por la URL del gateway, cada una con su propio `client_id`/`client_secret` y su propio token, de modo que cada dependencia tenga su alcance.
- **Archivos:** `internal/config/config.go` (valida `GATEWAY_URL`, `RUTAS_CLIENT_ID`, `RUTAS_CLIENT_SECRET`, `REPUTACION_CLIENT_ID`, `REPUTACION_CLIENT_SECRET`, que ya usa tu PR #1), `internal/adapters/gateway/`, `internal/adapters/rutascrud/`, `internal/adapters/reputacion/`, `cmd/rutas-mid/main.go`, `.env.example` (nuevo en este repo) y la tabla de variables del README. `RUTAS_CRUD_URL` y `REPUTACION_URL` apuntan al gateway, no a los servicios. Retira `RUTAS_TOKEN` y `REPUTACION_TOKEN` estáticos solo cuando Kevin confirme que ya no se usan en la demo.
- **Pasos:** (1) un `ProveedorToken` por dependencia en `main`; (2) test con un gateway falso que verifica que rutas y reputación envían tokens distintos; (3) 401 renueva una vez, 403 no reintenta y llega como indisponibilidad (503 al usuario, nunca 500); (4) variables y README.
- **Pendiente con el clúster:** el alcance concreto de MID Rutas hacia su propio CRUD no está en la tabla del enunciado (es acuerdo pendiente, issue de acuerdos con B y C de Kevin, K-08) y falta confirmar con Jhojan si `/interno/trazados` pasa por el gateway. Implementa con lo que hay y deja el nombre del alcance en configuración, no en el código.
- **Hecho:** ningún secreto en logs (`grep -rn "client_secret" --include=*.go internal | grep -i "log\."` vacío); los tests de arriba pasan.
- **Verificación:** `go test -race ./internal/adapters/... ./internal/config/...`

### Y-09 OpenAPI del MID con alcances y 403, y `arquitectura_test.go`

- **Requisito** (sección 10): «CRUD y MID con contrato OpenAPI (alcances y errores declarados).» La parte del CRUD es de Jhojan (J-08); la del MID es tuya (parte MID de la issue de OAuth2 en contratos, que lleva Kevin).
- **Objetivo:** contrato con esquema OAuth2 `clientCredentials` y alcance por operación, respuestas 401 y 403 declaradas, y un test que haga cumplir la regla de dependencia en CI.
- **Archivos:**
  - `api/rutas-mid.openapi.yaml`: agrega en `components.securitySchemes` un esquema `oauth2` con flujo `clientCredentials` (token URL `{GATEWAY_URL}/token`, provisional) y los alcances que fije el acuerdo del clúster; conserva `clusterSecret`. Declara 401 (`NoAutorizado`, ya existe) y un 403 `PermisoDenegado` nuevo en las operaciones. Actualiza el texto que hoy dice `RUTAS_TOKEN`/`REPUTACION_TOKEN` por las variables de Y-08.
  - `internal/arquitectura_test.go` (nuevo): usa `go list -deps` y falla si:
    - `internal/domain` depende de `/adapters`, `net/http`, `go-chi/chi` o `mongo-driver`;
    - `internal/app` depende de `/adapters` o de `net/http`;
    - cualquier paquete del repo depende de `trip-forge-crud`.
  - Forma mínima:
    ```go
    func dependencias(t *testing.T, paquete string) string {
        salida, err := exec.Command("go", "list", "-deps", paquete).Output()
        if err != nil { t.Fatalf("go list %s: %v", paquete, err) }
        return string(salida)
    }
    func TestArquitectura(t *testing.T) {
        for _, malo := range []string{"/adapters", "net/http", "go-chi/chi", "mongo-driver"} {
            if strings.Contains(dependencias(t, "./domain"), malo) { t.Errorf("domain importa %s", malo) }
        }
        // app: /adapters y net/http. Repetir con el mismo patrón.
    }
    ```
    (Las rutas son relativas al directorio del test, `internal/`. Ajusta si lo pones en otro lugar.)
- **Pasos:** (1) esquema de seguridad y alcances; (2) 401/403 en cada operación con ejemplos; (3) el test; (4) romper a propósito un import en una rama local, comprobar que el test falla y descartar el cambio.
- **Hecho:** el YAML valida, el test pasa y falla si `domain` importa `net/http`.
- **Verificación:** `npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml && go test ./internal -run Arquitectura`

### Y-10 Dockerfile, CI por PR y README breve

- **Requisito** (sección 10): «Pipeline por pull request (pruebas al abrirlo, despliegue al fusionar).» «README con instalación, ejecución, pruebas, ficha del API de tercero, lenguaje y framework, y aportes de cada integrante.»
- **Objetivo:** imagen del MID, workflow que corre por PR y README de unas 60 líneas.
- **Archivos:**
  - **Bloqueada por K-06:** el Dockerfile y el workflow salen de la plantilla de CI que Kevin publica en `trip-forge-infra`, carpeta `docs/plantilla-ci/`. Hasta que exista, no abras el PR.
  - `Dockerfile` y `.dockerignore` (nuevos aquí): parte del `Dockerfile` de esa plantilla apuntando a `./cmd/rutas-mid`.
  - `.github/workflows/go.yml` (ya recortado en Y-01): adopta la plantilla de Kevin (K-06: `verify`, `image`, `publish`). El MID no usa Mongo: sin servicio `mongo` ni `MONGODB_TEST_URI`. `verify` valida `api/rutas-mid.openapi.yaml`, corre `gofmt`, `go vet` y `go test -race`.
  - `.env.example` (heredado, ajustado en Y-01 y Y-08): déjalo solo con nombres y valores de ejemplo, sin credenciales reales.
  - `README.md`: Kevin escribió el primero (K-03, ya en `main`). Tú completas variables de entorno, endpoints, ficha del API de tercero (openrouteservice) y tus aportes, sin pasar de unas 60 líneas.
- **Pasos:** (1) Dockerfile; (2) workflow; (3) `.env.example`; (4) README.
- **Hecho:** `docker build` termina sin error y el workflow corre en el PR.
- **Verificación:** `docker build -t trip-forge-mid . && go vet ./... && go test -race ./...`

## 5. Flujo Scrumban

Tablero: Project #2 de la organización (https://github.com/orgs/Subete-UD/projects/2). Columnas: Backlog, Ready, En curso, Revisión, Hecho. Sin sprints.

1. Toma tarjetas solo de **Ready**. WIP máximo **2 en curso** por persona, 3 en Revisión en total.
2. Una rama por tarea: `feat/<n>-slug`, donde `<n>` es el número de la issue (por ejemplo `feat/31-domain`).
3. Un PR por tarea con `Closes #N`. Sin ese enlace el chequeo `validar-tarea` falla: la issue debe estar abierta, con etiqueta `tarea` y con responsable.
4. Revisión cruzada. Ningún autor aprueba su PR. El revisor por defecto es el siguiente del ciclo Kevin -> Jhojan -> Yader -> Kevin: **Kevin revisa tus PR** y tú revisas los de Jhojan. Con la aprobación, haces squash.

Comandos:

```bash
# Tus issues abiertas en el repo del MID
gh issue list --repo Subete-UD/trip-forge-mid --assignee @me --state open --label tarea
gh issue view <N> --repo Subete-UD/trip-forge-mid

# Estado del tablero (necesita el permiso project: gh auth refresh -s project)
gh project item-list 2 --owner Subete-UD --limit 100
gh project field-list 2 --owner Subete-UD       # ids del campo Status y sus opciones
# Mover una tarjeta; es más rápido arrastrarla en el tablero, pero se puede:
gh project item-edit --id <ITEM_ID> --project-id <PROJECT_ID> \
  --field-id <STATUS_FIELD_ID> --single-select-option-id <OPCION_ID>

# Empezar
git switch main && git pull --ff-only
git switch -c feat/<n>-slug

# Abrir el PR (Kevin como revisor)
git push -u origin feat/<n>-slug
gh pr create --repo Subete-UD/trip-forge-mid --base main \
  --title "refactor(domain): move matching into internal/domain" \
  --body "Closes #<N>" --reviewer kevintovar01

# Revisar los PR de Jhojan
gh pr list --repo Subete-UD/trip-forge-crud --search "review-requested:@me"
gh pr checkout <PR> --repo Subete-UD/trip-forge-crud
gh pr review <PR> --repo Subete-UD/trip-forge-crud --comment --body "..."   # o --approve / --request-changes

# Fusionar el tuyo, con Kevin ya aprobado
gh pr merge <PR> --repo Subete-UD/trip-forge-mid --squash
```

En la descripción del PR añade debajo de `Closes #N`: qué cambió, el comando de verificación de la tarea y su salida resumida. Nada de líneas de atribución de herramientas.

## 6. Prompts de arranque para tu agente

Pega primero el **bloque común** una vez por sesión. Luego pega el prompt de la tarea. Cada prompt se entiende solo.

**Bloque común**

```text
Trabajas en el repo Subete-UD/trip-forge-mid (Go, chi), MID del grupo A: búsqueda de rutas y panel del conductor.
Arquitectura: domain <- app <- adapters. domain no importa adapters, net/http ni chi. app no importa adapters.
Los puertos (interfaces) los declara internal/app/puertos.go. El MID NO importa nada del CRUD: el adaptador
rutascrud traduce el JSON del CRUD a domain.Ruta y domain.Trazado. Duplicar esos tipos pequeños es deliberado.
Código corto y plano, funciones pequeñas, sin generics ni capas extra, identificadores de dominio en español,
sin comentarios que repitan el código. Coordenadas [longitud, latitud], metros, fechas UTC.
Commits: uno por paso verificable (cambia, corre los tests del paquete, commitea) y a medida que avanzas, con tiempo
real entre ellos. Nunca GIT_AUTHOR_DATE, --date ni rebase para repartir fechas; nunca commits en lote al final.
Mensajes en inglés con prefijo feat|fix|refactor|docs|ci|test. Sin Co-Authored-By ni "Generated with Claude Code".
Antes de empezar corre `git config user.email` y confirma que es el mío. No ejecutes git push --force ni comandos
que reescriban historial. Al final de cada paso corre el comando de verificación y muéstrame la salida.
```

**Y-01**

```text
Tarea Y-01. Primer commit, `ci: trim the inherited workflow`: en .github/workflows/go.yml valida solo
api/rutas-mid.openapi.yaml, quita `docker compose config` y conserva go vet, go test y go build. Después renombra el
módulo a github.com/Subete-UD/trip-forge-mid y actualiza imports. Borra lo del CRUD
(cmd/rutas-crud, cmd/seed, internal/mongorutas, httpapi/rutas.go y solicitudes.go, api/rutas-crud.openapi.yaml,
test/integration/crud_* y cupos_test.go, ClienteGeneradorMID de clients/vial.go). Antes de borrar solicitudes.go
rescata maxCuerpo, decodificar y errorDeDecodificacion a httpapi/cuerpo.go. En httpapi/server.go quita ServirRutas
(usa AlmacenRutas y RouterRutas, que vivían en rutas.go) y conserva direccion, salud y router. En cors_router_test.go
borra TestRouterRutasPermiteSwagger; si algún test que se queda necesita almacenFalso, cópialo a ayudas_test.go, si no
descártalo. Deja internal/rutas (provisional). Recorta errores.go y trazados_test.go, aparca test/integration/mid_* con
//go:build integracion_pendiente, go mod tidy. Ajusta .env.example (heredado): quita las variables del CRUD.
Verifica: go build ./... && go test ./... && test -z "$(go list -m all | grep mongo)"
```

**Y-02**

```text
Tarea Y-02. Crea internal/domain: git mv de internal/matching/matching.go a domain/geometria.go y de ranking.go a
domain/ranking.go, con sus tests; borra internal/matching y cambia matching. por domain. en el resto. Crea
domain/ruta.go (Trazado []Punto, NuevoTrazado con >=2 puntos válidos, Ruta, Lugar, Estado, Ruta.Ocupados) y
domain/reputacion.go (Reputacion, punteros en los opcionales). domain solo importa stdlib. La conversión provisional
rutas.Ruta -> domain.Ruta va en clients/rutas.go.
Verifica: go test ./internal/domain/... && test -z "$(go list -deps ./internal/domain | grep '\.' | grep -v trip-forge-mid)"
```

**Y-03**

```text
Tarea Y-03. Crea internal/app: mueve mid/busqueda.go a app/buscar.go y mid/panel.go a app/panel.go con sus tests y
borra internal/mid. Crea app/puertos.go (BuscadorRutas, ConsultorReputacion, ProveedorVial, FiltroRutas),
app/errores.go (ErrorDependencia, ErrConductorNoEncontrado, ErrPerfilNoEncontrado, ErrSinRutaVial), app/contexto.go
(ConRequestID, RequestIDDe) y app/trazado.go (GenerarTrazado). Sin etiquetas JSON en los tipos de app; usan
domain.Ruta. puntosDelTrazado no va a app: es traducción y se va a rutascrud en Y-04. Ajusta httpapi y main.
Verifica: go test ./internal/app/... && test -z "$(go list -deps ./internal/app | grep adapters)"
```

**Y-04**

```text
Tarea Y-04. Crea internal/adapters/rutascrud y internal/adapters/gateway: mueve clients/rutas.go a rutascrud/cliente.go
y clientes.go a gateway/cliente.go con sus tests; trae token.go y token_test.go de la rama yader del repo viejo
(git -C ../trip-forge show origin/yader:internal/clients/token.go) a gateway/. Crea rutascrud/traduccion.go con un DTO
privado rutaJSON y aDominio ([lng,lat] -> NuevoPunto(posicion[1], posicion[0])). En gateway agrega un reintento: solo
GET, solo ante error de red/502/503/504, una vez, 100 ms, dentro del plazo; nunca ante 4xx. Tests httptest: 503 y luego
200 = 2 llamadas, 403 = 1, 404 = 1. Cablea en main.
Verifica: go test -race ./internal/adapters/rutascrud/... ./internal/adapters/gateway/...
```

**Y-05**

```text
Tarea Y-05. Crea internal/adapters/reputacion: mueve clients/reputacion.go a reputacion/cliente.go con su test y
devuelve domain.Reputacion. 404 -> error que envuelve app.ErrPerfilNoEncontrado; todo otro fallo (red, plazo, 5xx, JSON
inválido, puntaje fuera de 0..5, insignia inválida) es un error simple. NO copies IDConductorValido: la usa el handler
del panel (mid.go:43); déjala en internal/clients/id.go como puente hasta Y-07 y arma la URL con url.PathEscape. Test de
que 403 y 5xx no se confunden con 404 y aserciones var _ app.ConsultorReputacion = (*Cliente)(nil).
Verifica: go test -race ./internal/adapters/reputacion/... ./internal/app/...
```

**Y-06**

```text
Tarea Y-06. Crea internal/adapters/ors: mueve ClienteORS de clients/vial.go a ors/cliente.go con su test; devuelve
domain.Trazado (domain.NuevoTrazado) y usa app.ErrSinRutaVial. No migres ClienteGeneradorMID. Lista qué cubren
TestORSReintentoCacheYCabeceras, TestORSSinTrayectoYDegradacion y TestORSRespetaContextoYClaveAusente y agrega solo
lo que falte: TTL vencido pide de nuevo, 422/404 no reintentan, 429 reintenta una vez, sin ORS_API_KEY no se llama a
ORS. Sin internet en tests. Documenta la degradación en /interno/trazados del OpenAPI.
Verifica: go test -race ./internal/adapters/ors/...
```

**Y-07**

```text
Tarea Y-07. Crea internal/adapters/http e internal/config. Mueve de internal/httpapi: mid.go a buscar.go y panel.go,
mid_solicitudes.go a parametros.go, server_mid.go a router.go, y trazados.go, identidad.go, cors.go, middleware.go,
errores.go, server.go, cuerpo.go, con sus tests. Mueve IDConductorValido (puente en internal/clients/id.go desde Y-05)
a adapters/http/parametros.go: el handler del panel la usa. Crea dto.go (salida de Coincidencia, Panel y ruta con
trazado GeoJSON) y un errorValidacion local que reemplaza a rutas.ErrorValidacion. Pasa la lectura de variables de main
a config.Cargar. Reescribe test/integration/mid_* con un doble httptest del CRUD (GET /rutas con items,total,limit,offset),
sin la etiqueta integracion_pendiente. Borra internal/rutas, clients, mid y httpapi.
Verifica: go test -race ./internal/adapters/http/... ./test/integration/...
```

**Y-08**

```text
Tarea Y-08. En internal/config valida GATEWAY_URL, RUTAS_CLIENT_ID/SECRET y REPUTACION_CLIENT_ID/SECRET; en main crea un
ProveedorToken por dependencia; RUTAS_CRUD_URL y REPUTACION_URL apuntan al gateway. Test con gateway falso: rutas y
reputación envían tokens distintos, 401 renueva una vez, 403 no reintenta y llega al usuario como 503, nunca 500. No
registres tokens ni secretos. El nombre del alcance va en configuración (pendiente con el clúster). Actualiza
.env.example y la tabla de variables del README.
Verifica: go test -race ./internal/adapters/... ./internal/config/...
```

**Y-09**

```text
Tarea Y-09. En api/rutas-mid.openapi.yaml agrega un securityScheme oauth2 clientCredentials (tokenUrl {GATEWAY_URL}/token),
conserva clusterSecret, declara 401 y un 403 PermisoDenegado en las operaciones y actualiza el texto de
RUTAS_TOKEN/REPUTACION_TOKEN. Crea internal/arquitectura_test.go con go list -deps: falla si domain depende de
/adapters, net/http, go-chi/chi o mongo-driver; si app depende de /adapters o net/http; o si algo depende de trip-forge-crud.
Demuestra que falla con un import malo en una rama local y descarta el cambio.
Verifica: npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-mid.openapi.yaml && go test ./internal -run Arquitectura
```

**Y-10**

```text
Tarea Y-10. Esta tarea está bloqueada por K-06: el Dockerfile y el workflow salen de la plantilla que Kevin publica en
trip-forge-infra (docs/plantilla-ci/); si no existe todavía, avísame y no sigas. Crea Dockerfile y .dockerignore desde la
plantilla apuntando a ./cmd/rutas-mid. Adopta la plantilla de CI (verify, image, publish) en .github/workflows/go.yml sin
servicio mongo: OpenAPI, gofmt, go vet, go test -race. Deja .env.example solo con nombres y ejemplos. Completa el README
de Kevin (variables, endpoints, ficha de openrouteservice, mis aportes), unas 60 líneas.
Verifica: docker build -t trip-forge-mid . && go vet ./... && go test -race ./...
```

## 7. Lista de defensa

Debes poder explicar esto en vivo, con el archivo abierto. Cada punto cita el path de hoy; entre paréntesis, dónde queda tras tus tareas.

**Geometría y ranking (R-HU4, R-HU5)**

- **Cómo sabe el MID que un carro va en sentido contrario.** `internal/matching/matching.go`, `Compatible()`: exige `Origen.AvanceM < Destino.AvanceM`. `AvanceM` lo calcula `ProyectarSobreTrazado`: es la distancia acumulada a lo largo del trazado hasta el punto proyectado. Si el origen del pasajero se proyecta más adelante que su destino, el carro va al revés. La comparación es estricta. (Nuevo: `internal/domain/geometria.go`.)
- **Por qué proyecta sobre segmentos y no sobre vértices.** `ProyectarSobreTrazado` y `fraccionProyeccion` acotan la fracción a [0, 1] y miden con haversine sobre el punto interpolado. Un trazado de dos vértices muy lejanos pasa cerca de un punto intermedio aunque ningún vértice lo esté. Test: `TestProyectarPuntoEntreVertices`.
- **Por qué el radio es estricto.** «A menos de 800 m» es `<`, no `<=`. Test: `TestEvaluarRadioExactoEsIncompatible`. El radio sale de `RADIO_M`.
- **Fórmula del ranking.** `internal/matching/ranking.go`, `Puntaje`: `(distanciaOrigenM + distanciaDestinoM) / 100 - puntajeConductor * 2`, menor es mejor. `OrdenarCandidatos` desempata por `RutaID` ascendente para que el orden sea estable. `Elegible()` descarta `en_observacion`. (Nuevo: `internal/domain/ranking.go`.)

**Reputación y errores (R-HU5, R-HU6)**

- **Por qué reputación caída da 503 pero un 404 de un conductor solo descarta a ese conductor.** `internal/mid/busqueda.go`, `Buscar` y `consultarReputaciones`: un `ErrPerfilNoEncontrado` se registra y omite al conductor (inconsistencia de datos del otro grupo, no es culpa del pasajero). Cualquier otro fallo aborta con `ErrorDependencia` -> 503 `dependencia_no_disponible`, porque devolver un ranking sin algunos conductores sería una respuesta incorrecta presentada como correcta. (Nuevo: `internal/app/buscar.go`; el mapeo a 503 está en `internal/adapters/http/errores.go`.)
- **Por qué sin candidatos no se consulta reputación.** Si ninguna ruta pasa el filtro geográfico, `Buscar` devuelve lista vacía antes de llamar a reputación: 200 aunque reputación esté caída. Tests: `TestBuscarSinCandidatosNoConsultaReputacion`, `TestBuscarReputacionNoDisponibleSinCandidatosNoFalla`.
- **Una consulta por conductor, con concurrencia acotada.** `conductoresDistintos` deduplica y un semáforo limita a `REPUTACION_CONCURRENCIA` (4). Test: `TestBuscarLimitaLaConcurrenciaDeReputacion`.
- **Panel.** `internal/mid/panel.go`: primero reputación (404 -> `ErrConductorNoEncontrado`), luego las rutas del conductor, `ocupados = cuposTotales - cuposDisponibles`. Nunca devuelve un panel parcial. Sin rutas: 200 con lista vacía.
- **El MID no confía en el CRUD.** `Buscar` y `Panel` revalidan estado, cupos, ventana y conductor, y deduplican por id. Un trazado inválido descarta esa ruta, no tumba la búsqueda.

**Arquitectura**

- **Por qué el MID no importa el CRUD.** `internal/adapters/rutascrud/traduccion.go`: anticorrupción. Qué se duplica (`Ruta`, `Trazado`, middlewares) y qué se gana (despliegue y dependencias independientes). `internal/arquitectura_test.go` lo hace cumplir.
- **Dónde viven los puertos y quién los une.** `internal/app/puertos.go` y `cmd/rutas-mid/main.go`.
- **Cómo se ve la separación de dependencias.** `go list -m all | grep mongo` vacío.

**API de tercero y gateway**

- **Qué pasa si openrouteservice falla.** `internal/clients/vial.go` (nuevo: `internal/adapters/ors/cliente.go`): plazo total, un reintento solo ante transitorios, caché por TTL, 503 sin caché y 422 si no hay trayecto. Está declarado en `api/rutas-mid.openapi.yaml`.
- **Tokens.** Renovar una vez ante 401, nunca reintentar ante 403 (tu PR #1, nuevo: `internal/adapters/gateway/token.go`). Por qué un 403 no se reintenta: el permiso no cambia con otro intento.
- **Cabecera secreta.** `internal/httpapi/identidad.go`, `secretoGateway`: comparación de tiempo constante; `/health` y el preflight CORS quedan fuera. (Nuevo: `internal/adapters/http/identidad.go`.)
- **Formato de error común.** `{codigo, mensaje, detalle}` en `internal/httpapi/errores.go`.

Si no puedes explicar un punto sin abrir el archivo, vuelve a leerlo antes de la defensa. Si el código y esta guía se contradicen, manda el código; avísale a Kevin para corregir la guía.
