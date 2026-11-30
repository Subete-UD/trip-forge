#!/usr/bin/env python3
"""Genera las tres guias y su indice a partir de tareas.py. Uso: python3 -I generar_guias.py"""
import pathlib
import re

import tareas as t

SALIDA = pathlib.Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ piezas comunes
ESTADO = f"""> Guía temporal. **No borren el repo viejo `trip-forge` hasta que salgan las notas finales**: ahí vive
> todo el historial anterior (Jhojan y Yader) y el profesor puede revisarlo.

## Estado actual

- Los tres repos nuevos (`trip-forge-crud`, `trip-forge-mid`, `trip-forge-infra`) arrancaron con **un solo
  commit y solo el `README.md`**. El código no está en ellos: se **porta** desde el repo viejo.
- El repo de referencia es `{t.ORG}/trip-forge` en el commit **`{t.REF_COMMIT}`** (congelado). Los números de
  línea que verás en las tareas son de ese commit. No lo edites ni lo borres.
- Portar significa leer el código de referencia, entender qué hace y reescribirlo en la estructura
  hexagonal del repo nuevo, con tus propios commits. No es copiar y pegar carpetas."""

METODO = """## 2. Cómo se porta una tarea

1. **Lee** las fuentes que indica la tarea (archivo y líneas) y sus pruebas, en el repo de referencia.
2. **Explica con tus palabras**, en la descripción del PR, qué hace ese código y por qué. Si no puedes
   explicarlo, no lo has entendido todavía y lo vas a tener que defender.
3. **Porta primero las pruebas** y luego el código que las hace pasar.
4. **Reescribe** en la estructura destino. Copiar una función corta está bien; copiar un archivo entero sin
   entenderlo, no. Simplifica donde puedas.
5. Un commit por paso verificable (ver la regla de commits) y un PR por tarea.
6. Si el código de referencia tiene un defecto, no lo copies: arréglalo y anótalo en el PR."""

COMMITS = """## 3. Regla de commits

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
- Un PR por tarea, con 3 a 8 commits, y `Closes #N` en la descripción."""

ORO_COMUN = """- Dependencias hacia adentro: `adapters` usa `app`, `app` usa `domain`. Los puertos (interfaces) los
  declara `app`, no los adaptadores. `domain` no importa `net/http`, `chi`, `mongo-driver` ni `os.Getenv`.
- Código corto y plano: funciones pequeñas, sin generics ni capas extra, sin interfaces sin consumidor.
- Identificadores en español como el dominio (`Ruta`, `CuposDisponibles`, `AjustarCupos`).
- Comenta solo el porqué (una carrera, un límite del enunciado), no lo que el código ya dice.
- Contrato, handler y prueba van en el mismo cambio.
- `go fmt ./...`, `go vet ./...` y `go test -race ./...` en verde antes de cada commit.
- Secretos y tokens solo por entorno; nunca en logs, contratos ni commits.
- Coordenadas GeoJSON `[longitud, latitud]`; fechas de salida en UTC."""

SCRUMBAN = """## 6. Flujo Scrumban

- Tablero: https://github.com/orgs/Subete-UD/projects/2 (Backlog, Ready, En curso, Revisión, Hecho).
- Máximo **2 tareas en curso** por persona. Toma la siguiente de Ready cuando termines una.
- Rama `feat/<n>-<slug>`, PR con `Closes #N`, revisión de otra persona (ciclo Kevin → Jhojan → Yader → Kevin) y squash.
- Nadie aprueba su propio PR. Aprobar es el botón **Approve**; un comentario no cuenta.

```bash
gh issue list -R Subete-UD/{repo} --assignee @me --label tarea
gh pr create --fill --body "Closes #N"
```"""


def fuentes_md(tarea):
    return "\n".join(f"  - {f}" for f in tarea["fuente"])


def tarea_guia(tarea):
    out = [f"### {tarea['id']}. {tarea['titulo']}", ""]
    if tarea["req"]:
        out.append(f"- **Requisito** ({tarea['req']}): \"{t.HU[tarea['req']]}\"")
    out.append(f"- **Qué es:** {tarea['ctx']}")
    out.append(f"- **Fuente en el repo de referencia (commit {t.REF_COMMIT}):**")
    out.append(fuentes_md(tarea))
    out.append("- **Destino (nuevo):** " + "; ".join(tarea["destino"]))
    out.append("- **Pasos:**")
    out += [f"  {i}. {p}" for i, p in enumerate(tarea["pasos"], 1)]
    out.append("- **Hecho cuando:** " + " ".join(tarea["hecho"]))
    out.append(f"- **Verifica con:** `{tarea['verif']}`")
    if tarea.get("nota"):
        out.append(f"- **Ojo:** {tarea['nota']}")
    return "\n".join(out)


def rutas_cortas(tarea):
    rutas = []
    for f in tarea["fuente"]:
        rutas += re.findall(r"`([^`]+)`", f)[:2]
    return ", ".join(dict.fromkeys(rutas))


def prompt(tarea, autor):
    pasos = " ".join(f"({i}) {p}" for i, p in enumerate(tarea["pasos"], 1))
    return (f"Tarea {tarea['id']} de {autor['repo']}: {tarea['titulo']}. Lee en el repo de referencia "
            f"({t.REF_DIR}, commit {t.REF_COMMIT}) lo que indica la tarea: {rutas_cortas(tarea)}. "
            f"Reescríbelo en {'; '.join(tarea['destino'])} respetando domain <- app <- adapters (los puertos los "
            f"declara app). No copies archivos enteros: antes de escribir cada función explícame qué hace, y escribe "
            f"primero las pruebas. {pasos} Haz un commit por paso verificable, con tiempo real entre commits, mensajes "
            f"en inglés con prefijo (feat, fix, refactor, docs, ci, test) y SIN Co-Authored-By ni 'Generated with'. "
            f"Verifica con: {tarea['verif']}.")


def bloque_prompts(tareas, autor):
    out = ["## 7. Prompts de arranque para tu agente", "",
           "Pega primero el **prompt base** y luego el de la tarea que vas a hacer.", "",
           "**Prompt base**", "```text",
           f"Trabajo en {autor['repo']} (Go, hexagonal: domain <- app <- adapters). El repo solo tiene README; el código de "
           f"referencia está en {t.REF_DIR} (commit {t.REF_COMMIT}). Reglas: portar entendiendo, no copiar carpetas; un commit "
           "por paso verificable con tiempo real entre commits; nunca fechas falsas; mensajes en inglés; sin Co-Authored-By "
           "ni 'Generated with'; identidad de git = la mía; go vet y go test -race en verde antes de cada commit.", "```", ""]
    for tarea in tareas:
        out += [f"**{tarea['id']}**", "```text", prompt(tarea, autor), "```", ""]
    return "\n".join(out)


def tareas_seccion(tareas, autor, extra=""):
    ids = f"{tareas[0]['id']} a {tareas[-1]['id']}"
    out = [f"## 5. Tus tareas {ids}", "",
           f"Cada tarea es una issue en `{t.ORG}/{autor['repo']}` y un PR. Las citas son del enunciado "
           "(`X1.cluster-subete.md`, en el repo viejo). Los números de línea son del commit "
           f"`{t.REF_COMMIT}`.", extra, ""]
    out += [tarea_guia(x) + "\n" for x in tareas]
    return "\n".join(out)


def primer_paso(autor, extra_clon=""):
    return f"""## Primer paso

```bash
git clone git@github.com:{t.ORG}/{autor['repo']}.git
git clone https://github.com/{t.ORG}/trip-forge.git trip-forge-referencia
git -C trip-forge-referencia checkout {t.REF_COMMIT}
{extra_clon}git -C {autor['repo']} config user.email "{autor['email']}"
gh issue list -R {t.ORG}/{autor['repo']} --assignee @me --label tarea
```

Los dos clones quedan hermanos: desde `{autor['repo']}` el código de referencia está en `{t.REF_DIR}`."""


def defensa(items):
    out = ["## 8. Lista de defensa", "", "Responde en voz alta antes de mirar el archivo. Si te falta el mecanismo, abre la fuente.", ""]
    out += [f"- **{q}**\n  {a}" for q, a in items]
    return "\n".join(out)


# ------------------------------------------------------------------ Jhojan
J = t.AUTORES["jhojan"]
MAPA_CRUD = """```text
cmd/rutas-crud/main.go        composición: lee config, crea adaptadores, arranca
cmd/seed/                     15 rutas de demostración
internal/config/              variables de entorno
internal/domain/              Ruta, Trazado, reglas de R-HU1 y R-HU3 (puro)
internal/app/                 casos de uso y puertos (AlmacenRutas, GeneradorTrazado)
internal/adapters/http/       chi, errores, X-Cluster-Secret, CORS, /health
internal/adapters/mongo/      MongoDB: índices y ajuste atómico de cupos
internal/adapters/mid/        cliente de POST /interno/trazados
api/rutas-crud.openapi.yaml
```"""
DEF_J = [
    ("¿Por qué dos peticiones por el último cupo dan exactamente un 200 y un 409?",
     "`internal/mongorutas/repositorio.go` `ajuste()` :398 (referencia). El descuento es un `FindOneAndUpdate` cuyo filtro exige estado abierta y cupos suficientes; Mongo aplica la escritura de un documento de forma atómica, así que la segunda ya no coincide. Después se relee la ruta para elegir el error correcto."),
    ("¿Cómo se valida publicar una ruta (R-HU1) y en qué orden?", "`internal/rutas/creacion.go:26` `Validar` (referencia) y su versión en `internal/domain`."),
    ("¿Para qué sirve el índice 2dsphere si ninguna consulta del CRUD lo usa hoy?", "Se declara en `AsegurarIndices` :62; es honesto decir que hoy no lo usa ninguna consulta y que sirve a una preselección geográfica futura."),
    ("¿Cómo se cierra una ruta sin dejar pasajeros colgados (R-HU3)?", "`cierreDeRuta` :357: el filtro exige disponibles igual a totales; si hay reservas, `ErrReservasActivas` (409)."),
    ("¿Por qué `domain` no puede importar Mongo ni `net/http`?", "`internal/arquitectura_test.go`: la regla hexagonal en CI."),
    ("¿Cómo se protege el CRUD frente a llamadas que no vienen del gateway?", "`identidad.go:43` `secretoGateway`: comparación en tiempo constante de `X-Cluster-Secret`."),
]

# ------------------------------------------------------------------ Yader
Y = t.AUTORES["yader"]
MAPA_MID = """```text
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
```"""
DEF_Y = [
    ("¿Cómo sabe el MID que un carro va en sentido contrario?",
     "`matching.go:94` `Compatible()` (referencia): origen y destino a menos del radio y el avance del origen estrictamente menor que el del destino. El avance (`AvanceM`) es la distancia recorrida sobre el trazado hasta la proyección del punto."),
    ("¿Cuál es la fórmula del ranking y por qué menor es mejor?", "`ranking.go:55` `Puntaje`: `(distO + distD)/100 - puntajeConductor*2`."),
    ("¿Por qué reputación caída da 503 pero un 404 de un solo conductor solo lo descarta?", "`internal/mid/busqueda.go:168` `Buscar` y `consultarReputaciones` :263."),
    ("¿Qué hace el cliente de ORS ante un fallo y por qué se declara la degradación?", "`vial.go:64-108`: dos intentos solo ante fallos transitorios, 404 o 422 es sin ruta, sin clave es 503."),
    ("¿Cómo se renueva un token y por qué un 403 no se reintenta?", "`adapters/gateway/token.go`: renueva una vez ante 401; 403 es un permiso que otro intento no arregla."),
    ("¿Por qué el MID tiene sus propios tipos `Ruta` y `Trazado` en vez de importar los del CRUD?", "Capa anticorrupción: cada servicio se despliega y cambia por separado."),
]

# ------------------------------------------------------------------ Kevin
K = t.AUTORES["kevin"]
MAPA_INFRA = """```text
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
```"""
DEF_K = [
    ("¿Por qué el job `publish` corre solo con `merged == true` y hace checkout de `merge_commit_sha`?", "Para publicar exactamente lo que quedó en `main` al fusionar, no lo que había en la rama del PR."),
    ("¿Qué exige la protección de `main` y por qué tú puedes saltarla?", "PR con una aprobación y checks; `enforce_admins` está apagado a propósito para el admin."),
    ("¿Dónde vive el historial anterior y por qué no se borra el repo viejo?", "`Subete-UD/trip-forge`: los commits de Jhojan y Yader; el profesor puede ajustar la nota con ese historial."),
    ("¿Cómo se prueba la demostración sin el gateway ni los otros grupos?", "`e2e/demo.sh` con el stub de reputación y `PATCH` directo al CRUD."),
    ("¿Qué falla en un PR sin `Closes #N`?", "El check `tarea` (`validar-tarea.yml`)."),
]

PROFESOR = """## Antes de empezar: pregunta para el profesor

El enunciado (secciones 1 y 10) habla del **repositorio de cada grupo**. Nosotros tenemos tres repos más el viejo.
Pregúntale por escrito: *¿se aceptan tres repositorios (crud, mid, infra) y el repo viejo con el historial anterior,
o prefiere uno solo?* Mientras responde, `trip-forge-infra` es el repo de entrada y su README mapea la lista de
verificación de la sección 10. **El repo viejo no se borra** hasta tener la respuesta y las notas."""

SCRIPTS = """## Scripts y herramientas

En `docs/guias/scripts/` del repo viejo:

- `crear-repos.sh`, `proteger-repo.sh` (con `ADMIN_BYPASS=1`) y `restaurar-issues.py`: se usaron para crear los repos.
- `tareas.py`, `generar_guias.py` y `aplicar_tareas.py`: generan estas guías y las issues desde una sola fuente.
- La división del historial por rutas se descartó: los repos nuevos arrancan con un solo commit y el script se quitó.

Usa el token de `kevintovar01` solo dentro de cada comando (`GH_TOKEN=$(gh auth token -u kevintovar01) gh ...`),
nunca exportado en la sesión del agente."""

OLAS = """## Orden de trabajo (olas)

1. **Ola 0:** K-01 y K-05 (gobernanza y plantilla de CI); J-01 y Y-01 (esqueletos).
2. **Ola 1:** J-02 a J-04 y Y-02 a Y-04 (contrato, dominio y casos de uso); K-02 y K-03.
3. **Ola 2:** adaptadores y HTTP de cada servicio (J-05 a J-07, Y-05 a Y-09); K-04.
4. **Ola 3:** contratos con alcances, semilla, CI, README, e2e y despliegue (J-08 a J-10, Y-10 a Y-12, K-06 a K-10)."""


def guia_jhojan():
    return "\n".join([
        f"# Guía de {J['nombre']}: trip-forge-crud", "", ESTADO, "", primer_paso(J), "",
        "## 1. Rol y repo a cargo", "",
        "Eres dueño de `trip-forge-crud`: el CRUD de rutas, **único dueño de MongoDB**. Historias: R-HU1 publicar, "
        "R-HU2 descontar cupo de forma atómica y R-HU3 editar o cerrar. Tu código de referencia es la parte CRUD del repo "
        "viejo (`internal/rutas`, `internal/mongorutas`, handlers de `internal/httpapi`, `cmd/seed`).", "", MAPA_CRUD, "",
        METODO, "", COMMITS, "", "## 4. Reglas de oro", "", ORO_COMUN,
        "- No toques el contrato sin tocar sus pruebas ni al revés.", "",
        tareas_seccion(t.CRUD, J, "Orden: J-01 a J-04 en secuencia; J-05 a J-07 en cualquier orden después de J-04; J-08 después de J-05; J-09 y J-10 al final. J-10 espera a K-05 para la parte de CI."), "",
        SCRUMBAN.replace("{repo}", J["repo"]), "", bloque_prompts(t.CRUD, J), defensa(DEF_J), ""])


def guia_yader():
    return "\n".join([
        f"# Guía de {Y['nombre']}: trip-forge-mid", "", ESTADO, "",
        primer_paso(Y, f"git -C trip-forge-referencia fetch origin yader   # tu rama con el cliente de tokens (commit 9293f57)\n"), "",
        "## 1. Rol y repo a cargo", "",
        "Eres dueño de `trip-forge-mid`: el MID de búsqueda y panel. Historias: R-HU4 rutas que sirven, R-HU5 conductores "
        "confiables primero y R-HU6 panel del conductor, más la API de tercero (openrouteservice). No tiene base de datos: pide las "
        "rutas al CRUD por HTTP. Tu código de referencia es `internal/matching`, `internal/mid`, `internal/clients` y los handlers MID "
        "de `internal/httpapi`, más tu rama `yader`.", "", MAPA_MID, "",
        "**El MID no importa nada del CRUD.** Hoy usa `rutas.LineString` y `rutas.ValidarTrazado`; en el repo nuevo `domain` tiene sus "
        "propios tipos `Ruta` y `Trazado`, y el adaptador `rutascrud` traduce el JSON del CRUD a ellos. Duplicar esos tipos pequeños es "
        "deliberado.", "", METODO, "", COMMITS, "", "## 4. Reglas de oro", "", ORO_COMUN,
        "- `internal/adapters/http/trazados` es código del MID aunque el CRUD sea quien lo llama.", "",
        tareas_seccion(t.MID, Y, "Orden: Y-01 a Y-04 en secuencia; Y-05 antes de Y-06 y Y-07; Y-08 y Y-09 después de Y-04; Y-10 y Y-11 después de Y-05; Y-12 al final (espera a K-05)."), "",
        SCRUMBAN.replace("{repo}", Y["repo"]), "", bloque_prompts(t.MID, Y), defensa(DEF_Y), ""])


def guia_kevin():
    return "\n".join([
        f"# Guía de {K['nombre']}: trip-forge-infra y gobernanza", "", ESTADO, "", PROFESOR, "", primer_paso(K), "",
        "## 1. Rol y repo a cargo", "",
        "Eres dueño de `trip-forge-infra` (compose, pruebas e2e de la demostración, README de entrada del grupo) y de la gobernanza de "
        "los tres repos: workflows de PR, protección de `main`, tablero. Revisas los PRs de Yader. Historias que pruebas de punta a "
        "punta: R-HU1 a R-HU6.", "", MAPA_INFRA, "",
        "Reglas de esta parte: bash y curl a propósito (código que cualquiera lee en un minuto), nada en el repo con secretos y "
        "nada que corra contra una nube real (credenciales de prueba y emuladores locales).", "",
        METODO.replace("el repo nuevo", "infra"), "", COMMITS.replace("tu", "tu"), "", "## 4. Reglas de oro", "", ORO_COMUN, "",
        SCRIPTS, "", OLAS, "", tareas_seccion([x for x in t.INFRA + t.MID if x["owner"] == "kevin"], K), "",
        SCRUMBAN.replace("{repo}", K["repo"]), "", bloque_prompts([x for x in t.INFRA + t.MID if x["owner"] == "kevin"], K),
        defensa(DEF_K), ""])


def indice():
    return f"""# Guías para trabajar la reescritura (temporal)

Tres repos nuevos arrancaron con solo un README y el código se **porta** desde el repo viejo (`{t.ORG}/trip-forge`,
commit `{t.REF_COMMIT}`). **No borren el repo viejo hasta que salgan las notas finales.**

| Guía | Para | Repo | Tareas |
| --- | --- | --- | --- |
| [GUIA-JHOJAN.md](GUIA-JHOJAN.md) | Jhojan Aragón | `trip-forge-crud` | J-01 a J-10 |
| [GUIA-YADER.md](GUIA-YADER.md) | Yader Quiroga | `trip-forge-mid` | Y-01 a Y-12 |
| [GUIA-KEVIN.md](GUIA-KEVIN.md) | Kevin Tovar | `trip-forge-infra` | K-01 a K-11 |

## Reglas comunes

- **Arquitectura:** `domain` ← `app` ← `adapters`; los puertos los declara `app`.
- **Scrumban:** tablero del [Project #2](https://github.com/orgs/Subete-UD/projects/2), máximo 2 tareas en curso por persona,
  revisión cruzada (Kevin → Jhojan → Yader → Kevin), un PR por tarea con `Closes #N`.
- **Commits:** progresivos, con tiempo real entre ellos; sin fechas falsas, sin lotes; mensajes en inglés; sin
  `Co-Authored-By` ni "Generated with".
- **Portar:** leer, entender y reescribir; no copiar carpetas.

Estas guías y las issues salen de una sola fuente (`scripts/tareas.py`) para que no se contradigan.
"""


def main():
    for nombre, texto in (("GUIA-JHOJAN.md", guia_jhojan()), ("GUIA-YADER.md", guia_yader()),
                          ("GUIA-KEVIN.md", guia_kevin()), ("README.md", indice())):
        (SALIDA / nombre).write_text(texto, encoding="utf-8")
        print(nombre, len(texto.splitlines()), "líneas")


if __name__ == "__main__":
    main()
