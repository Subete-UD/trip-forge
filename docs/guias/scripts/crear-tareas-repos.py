#!/usr/bin/env python3
"""Crea las issues de tareas de los tres repos nuevos. Uso: GH_TOKEN=... crear-tareas-repos.py [--dry]

No toca las issues #4-#23 de trip-forge: esas se transfieren aparte (ver transferir-issues.sh).
Cada tarea cita la historia de usuario con su texto del enunciado y apunta a su guia.
"""
import subprocess, sys

ORG = "Subete-UD"
DRY = "--dry" in sys.argv
KEVIN, YADER, JHOJAN = "kevintovar01", "YeyoDev99", "Jhojan98"
GUIA = {JHOJAN: "GUIA-JHOJAN.md", YADER: "GUIA-YADER.md", KEVIN: "GUIA-KEVIN.md"}
URL_GUIAS = f"https://github.com/{ORG}/trip-forge/blob/main/docs/guias"

HU = {
    "R-HU1": "R-HU1. Como conductor, quiero publicar mi ruta con horario, cupos y precio para ofrecer mi viaje.",
    "R-HU2": "R-HU2. Como sistema de reservas, quiero descontar un cupo de forma atómica para no vender de más.",
    "R-HU3": "R-HU3. Como conductor, quiero editar o cerrar mi ruta, pero sin dejar a pasajeros colgados.",
    "R-HU4": "R-HU4. Como pasajero, quiero ver solo las rutas que realmente me sirven, de la mejor a la peor.",
    "R-HU5": "R-HU5. Como pasajero, quiero ver primero a los conductores confiables.",
    "R-HU6": "R-HU6. Como conductor, quiero ver cómo va la ocupación de mis rutas y mi reputación.",
}
REGLA = ("Regla de dependencias: `domain` <- `app` <- `adapters`. Los puertos los declara `app`. "
         "Commits progresivos y un PR por tarea con `Closes #N`.")


def t(id_, titulo, req, ctx, hacer, hecho, labels, prio):
    return dict(id=id_, titulo=titulo, req=req, ctx=ctx, hacer=hacer, hecho=hecho, labels=labels, prio=prio)


CRUD = [
    t("J-01", "Repo nuevo desde el historial: quitar lo del MID y dejar el módulo propio", None,
      "El repo nació de un clon filtrado por rutas y todavía trae paquetes y dependencias que solo usa el MID.",
      ["Renombrar el módulo a `github.com/Subete-UD/trip-forge-crud` y reescribir imports.",
       "Borrar lo exclusivo del MID (`internal/mid`, `internal/matching`, clientes de reputación y ORS, handlers del MID).",
       "`go mod tidy` y confirmar que compila y pasa las pruebas."],
      ["`go build ./...` y `go test -race ./...` pasan sin código del MID.",
       "`go list -deps ./cmd/...` no menciona `matching` ni `internal/mid`."],
      ["arquitectura", "core"], "P0"),
    t("J-02", "internal/domain: tipos y validaciones de rutas", "R-HU1",
      "El dominio hoy vive en `internal/rutas` y debe quedar puro: sin `net/http`, sin Mongo, sin variables de entorno.",
      ["Mover `internal/rutas` a `internal/domain` (`Ruta`, `Trazado`, `Punto`, `Estado`, errores).",
       "Validaciones de publicación: salida futura, precio no negativo, 1 a 6 cupos, trazado válido de al menos dos puntos.",
       "Regla de cierre: cerrar con reservas confirmadas da conflicto (R-HU3)."],
      ["Pruebas del dominio pasan sin Mongo.", "`domain` no importa `adapters`, `net/http` ni `mongo-driver`."],
      ["arquitectura", "core"], "P0"),
    t("J-03", "internal/app: casos de uso y puertos", "R-HU1",
      "Hoy el puerto `AlmacenRutas` vive en `httpapi` y `GeneradorVial` en `clients`; deben declararse en `app`.",
      ["Casos de uso: `PublicarRuta`, `ObtenerRuta`, `ListarRutas`, `EditarRuta`, `CerrarRuta`, `AjustarCupos`.",
       "`internal/app/puertos.go` con `AlmacenRutas` y `GeneradorTrazado`.",
       "Pruebas de cada caso de uso con dobles en memoria."],
      ["`app` solo importa `domain`.", "Cada caso de uso tiene prueba con doble en memoria."],
      ["arquitectura", "core"], "P0"),
    t("J-04", "adapters/mongo: índice 2dsphere y ajuste atómico de cupos", "R-HU2",
      "El CRUD es el único dueño de MongoDB. El descuento de cupos debe ser una sola escritura condicional.",
      ["Mover `internal/mongorutas` a `internal/adapters/mongo` implementando `AlmacenRutas`.",
       "Conservar el índice `2dsphere` y `FindOneAndUpdate` condicional para `AjustarCupos`.",
       "Prueba con Mongo real: dos peticiones por el último cupo dan un 200 y un 409."],
      ["Prueba de concurrencia pasa con `MONGODB_TEST_URI`.", "Solo este adaptador importa `mongo-driver`."],
      ["arquitectura", "core"], "P1"),
    t("J-05", "adapters/http: handlers, errores, cabecera del gateway y /health", "R-HU3",
      "Los handlers del CRUD deben traducir HTTP a casos de uso y nada más.",
      ["Mover los handlers del CRUD a `internal/adapters/http` (paquete `httpapi`).",
       "Error común `{codigo, mensaje, detalle}`, rechazo sin `X-Cluster-Secret`, CORS y `/health`.",
       "`internal/config/config.go` con las variables de entorno y `cmd/rutas-crud/main.go` como composición."],
      ["Todas las pruebas HTTP pasan.", "`main.go` solo lee configuración, crea adaptadores y arranca."],
      ["arquitectura", "core"], "P1"),
    t("J-06", "adapters/mid: cliente de /interno/trazados detrás del puerto GeneradorTrazado", "R-HU1",
      "Al publicar sin trazado, el CRUD pide la geometría al MID.",
      ["Mover el cliente a `internal/adapters/mid` implementando `GeneradorTrazado`.",
       "Timeout y degradación declarada (503) cuando el MID no responde."],
      ["Prueba con servidor HTTP simulado: éxito, timeout y 5xx."],
      ["arquitectura", "gateway"], "P1"),
    t("J-07", "cmd/seed: 15 rutas con ids acordados", None,
      "La demostración necesita datos semilla coherentes con los otros grupos.",
      ["Mantener `cmd/seed` con las 15 rutas y adaptarlo a los puertos nuevos.",
       "Ids de la semilla acordados con B y C (ver tarea de acuerdos del clúster)."],
      ["`go run ./cmd/seed` carga 15 rutas y respeta `SEED_FORCE`."], ["core"], "P2"),
    t("J-08", "OpenAPI del CRUD: OAuth2 clientCredentials y alcances por operación", None,
      "El contrato solo declara el esquema `clusterSecret`; faltan los alcances y los errores 401 y 403.",
      ["Esquema `clientCredentials` con `rutas:leer` (GET) y `rutas:escribir` (POST, PUT, DELETE y PATCH de cupos).",
       "Declarar 401 y 403 con el formato `{codigo, mensaje, detalle}`.",
       "No inventar otros alcances."],
      ["`npx --yes @apidevtools/swagger-cli@4.0.4 validate api/rutas-crud.openapi.yaml` pasa."],
      ["contratos"], "P1"),
    t("J-09", "Test de arquitectura, Dockerfile y CI por PR", None,
      "La regla hexagonal debe defenderse sola en CI.",
      ["`internal/arquitectura_test.go`: falla si `domain` importa adaptadores, `net/http`, chi o `mongo-driver`, o si `app` importa adaptadores.",
       "Dockerfile multi-stage (distroless, nonroot) y workflow por pull request adoptando la plantilla de Kevin."],
      ["El test falla si se rompe la regla (probarlo una vez).", "El PR corre verify e image; la publicación solo al fusionar."],
      ["arquitectura", "ci"], "P2"),
    t("J-10", "README breve del repo", None,
      "El README inicial ya existe; falta ajustarlo a lo que quede tras la reorganización.",
      ["Actualizar endpoints, variables y comandos con lo real.", "Mantenerlo corto."],
      ["Un compañero siguió el README y levantó el servicio."], ["docs"], "P2"),
]

MID = [
    t("Y-01", "Repo nuevo desde el historial: quitar lo del CRUD y dejar el módulo propio", None,
      "El repo nació de un clon filtrado por rutas y todavía trae paquetes y dependencias del CRUD.",
      ["Renombrar el módulo a `github.com/Subete-UD/trip-forge-mid` y reescribir imports.",
       "Quitar lo exclusivo del CRUD y `mongo-driver` del `go.mod` (`go mod tidy`).",
       "Aparcar las pruebas de integración que dependen del CRUD con una etiqueta de compilación."],
      ["`go build ./...` y `go test -race ./...` pasan.", "`go list -m all | grep mongo` no devuelve nada."],
      ["arquitectura", "core"], "P0"),
    t("Y-02", "internal/domain: geometría, proyección, ranking e Insignia", "R-HU4",
      "El MID no debe importar nada del CRUD. Hoy usa `rutas.LineString`; debe tener sus propios tipos de solo lectura.",
      ["Mover `internal/matching` a `internal/domain`.",
       "Definir `Ruta` y `Trazado` propios, pequeños, con su validación.",
       "Conservar `Compatible()` (radio y sentido) y el ranking."],
      ["Pruebas del dominio pasan sin HTTP.", "`domain` no importa nada de `rutas` ni de adaptadores."],
      ["arquitectura", "core"], "P0"),
    t("Y-03", "internal/app: BuscarCompatibles, PanelConductor y puertos", "R-HU5",
      "`internal/mid` importa hoy el paquete de adaptadores `clients`; los puertos deben declararse en `app`.",
      ["`BuscarCompatibles` (R-HU4 y R-HU5) y `PanelConductor` (R-HU6).",
       "Puertos `BuscadorRutas`, `ConsultorReputacion` y `ProveedorVial` en `internal/app/puertos.go`.",
       "Reputación caída da 503; un 404 de un conductor solo descarta a ese conductor."],
      ["`app` solo importa `domain`.", "Pruebas con dobles cubren el 503 y el 404."],
      ["arquitectura", "core"], "P0"),
    t("Y-05", "adapters/reputacion: 503 si falla, 404 descarta solo al conductor", "R-HU5",
      "La insignia viene del servicio de reputación del grupo B.",
      ["Cliente HTTP de reputación implementando `ConsultorReputacion`.",
       "Timeout, tope de concurrencia y traducción a los tipos de `domain`."],
      ["Pruebas con servidor simulado: éxito, 404, timeout y 5xx."], ["arquitectura", "core"], "P1"),
    t("Y-06", "adapters/ors: timeout, un reintento, caché y degradación declarada", None,
      "El enunciado pide para la API de tercero: tiempo máximo de espera, reintentos limitados, caché y plan de degradación.",
      ["Mover el cliente de openrouteservice a `internal/adapters/ors` implementando `ProveedorVial`.",
       "Sin `ORS_API_KEY` la búsqueda y el panel siguen y la generación devuelve 503."],
      ["Pruebas con servidor simulado cubren timeout, reintento, caché y 503."], ["arquitectura", "core"], "P1"),
    t("Y-07", "adapters/http: /rutas/compatibles, /conductores/{id}/panel, /interno/trazados y /health", "R-HU6",
      "Los handlers del MID deben traducir HTTP a casos de uso y nada más.",
      ["Mover los handlers del MID a `internal/adapters/http` (incluye `trazados.go`).",
       "Adaptador `rutascrud` que traduce el JSON del CRUD a los tipos de `domain`.",
       "`internal/config/config.go` y `cmd/rutas-mid/main.go` como composición."],
      ["Pruebas HTTP pasan.", "Las pruebas de integración aparcadas en Y-01 se reescriben con un doble HTTP del CRUD."],
      ["arquitectura", "core"], "P1"),
    t("Y-09", "OpenAPI del MID: alcances, 403 y test de arquitectura", None,
      "El contrato del MID no declara 403 ni esquema OAuth2.",
      ["Esquema `clientCredentials` con alcances por operación y respuestas 401 y 403.",
       "`internal/arquitectura_test.go`: falla si `domain` importa adaptadores, `net/http` o chi, o si `app` importa adaptadores."],
      ["`swagger-cli validate` pasa.", "El test de arquitectura falla si se rompe la regla (probarlo una vez)."],
      ["contratos", "arquitectura"], "P1"),
    t("Y-10", "Dockerfile, CI por PR y README breve", None,
      "Pipeline por pull request: pruebas al abrirlo, imagen y publicación al fusionar.",
      ["Dockerfile multi-stage (distroless, nonroot).", "Workflow adoptando la plantilla de Kevin.",
       "Ajustar el README a lo real."],
      ["El PR corre verify e image; la publicación solo al fusionar."], ["ci", "docs"], "P2"),
]

INFRA = [
    dict(t=t("K-02", "Dividir el historial por rutas en tres repos", None,
             "El repo único se separa en crud, mid e infra conservando autores y fechas.",
             ["Script `dividir-repos.sh` sobre clones nuevos, sin tocar el original.",
              "Verificar `git shortlog -sn` en cada repo y subir."],
             ["Los tres repos tienen el historial de Jhojan.", "El repo original quedó intacto."],
             ["arquitectura", "gobernanza"], "P0"), closed=True),
    dict(t=t("K-03", "README breve y diagrama de arquitectura de los tres repos", None,
             "Cada repo necesita un README corto con su arquitectura hexagonal.",
             ["README y `docs/arquitectura.svg` por repo (diagram-design)."],
             ["Los tres repos muestran README y diagrama en main."], ["docs"], "P1"), closed=True),
    dict(t=t("K-04", "Compose del grupo, .env.example y stub de reputación", None,
             "infra levanta todos los servicios en local para las pruebas.",
             ["`compose.yaml` con mongo, rutas-crud, rutas-mid, seed (perfil) y `reputacion-stub`.",
              "`compose.local.yaml` para construir desde `../trip-forge-crud` y `../trip-forge-mid`.",
              "`.env.example` y `scripts/clonar.sh`."],
             ["`docker compose up -d` deja los servicios sanos."], ["core"], "P1"), closed=False),
    dict(t=t("K-05", "Pruebas e2e: smoke y demostración", "R-HU4",
             "La demostración del enunciado se repite con scripts de bash y curl.",
             ["`e2e/smoke.sh`: `/health` de ambos servicios.",
              "`e2e/demo.sh`: pasos de la demostración que tocan este grupo (R-HU1 a R-HU6)."],
             ["Los scripts pasan contra el compose local."], ["core"], "P1"), closed=False),
]


def cuerpo(tarea, dueno, guia):
    out = ["## Contexto"]
    if tarea["req"]:
        out += [f"Historia: {HU[tarea['req']]}", ""]
    out += [tarea["ctx"], "", "## Qué hacer"] + [f"- {h}" for h in tarea["hacer"]]
    out += ["", "## Criterio de hecho"] + [f"- [ ] {h}" for h in tarea["hecho"]]
    out += ["", "## Referencias", f"- Tarea {tarea['id']} en la [guía]({URL_GUIAS}/{guia})", f"- {REGLA}"]
    return "\n".join(out) + "\n"


def gh(*a):
    r = subprocess.run(["gh", *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(a[:3])} falló: {r.stderr.strip()}")
    return r.stdout.strip()


def crear(repo, tarea, dueno, cerrada=False):
    labels = ["tarea", tarea["prio"], *tarea["labels"]]
    if cerrada:
        labels.append("hecho")
    titulo = f"{tarea['id']} {tarea['titulo']}"
    if DRY:
        print(repo, titulo, dueno, labels, "(cerrada)" if cerrada else "")
        return
    url = gh("issue", "create", "-R", f"{ORG}/{repo}", "-t", titulo, "-b", cuerpo(tarea, dueno, GUIA[dueno]),
             "-a", dueno, *sum((["-l", l] for l in labels), []))
    if cerrada:
        gh("issue", "close", url, "-R", f"{ORG}/{repo}", "--reason", "completed")
    print(url, dueno, "(cerrada)" if cerrada else "")


for tarea in CRUD:
    crear("trip-forge-crud", tarea, JHOJAN)
for tarea in MID:
    crear("trip-forge-mid", tarea, YADER)
for item in INFRA:
    crear("trip-forge-infra", item["t"], KEVIN, item["closed"])
