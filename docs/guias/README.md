# Guías para agentes: grupo A de Súbete

Tres guías, una por autor. Cada una es autónoma y se abre en la terminal del autor junto a su agente de código.

| Guía | Para quién | Qué cubre |
| --- | --- | --- |
| [GUIA-KEVIN.md](GUIA-KEVIN.md) | Kevin Tovar (`kevintovar01`) | Infra, e2e y gobernanza de los tres repos (la división del historial ya se hizo). Tareas K-01 a K-09. |
| [GUIA-JHOJAN.md](GUIA-JHOJAN.md) | Jhojan (`Jhojan98`) | CRUD de rutas y MongoDB. R-HU1, R-HU2, R-HU3. Tareas J-01 a J-10. |
| [GUIA-YADER.md](GUIA-YADER.md) | Yader (`YeyoDev99`) | MID de búsqueda y panel, openrouteservice. R-HU4, R-HU5, R-HU6. Tareas Y-01 a Y-10. |

## Los tres repos (organización Subete-UD)

- `trip-forge-crud`: API CRUD de rutas, dueña de MongoDB. Jhojan.
- `trip-forge-mid`: API MID de rutas compatibles y panel del conductor. Yader.
- `trip-forge-infra`: compose, pruebas e2e de la demo y README de entrada del grupo. Kevin.

`trip-forge` (el repo actual) solo conserva estas guías y el historial original; no se borra hasta que el profesor confirme que tres repos son aceptables.

**Estado:** los tres repos ya existen y están subidos; el historial ya se dividió (lo hizo Kevin desde `origin/main` de `trip-forge`). En `main` de cada uno ya están, como primeros commits de Kevin, el README breve y `docs/arquitectura.svg` (K-03 hecha: solo se actualizan si cambia la arquitectura), `.github/workflows/validar-tarea.yml` y `PULL_REQUEST_TEMPLATE.md`. `main` está protegida (PR + 1 aprobación, admins incluidos); por ahora solo el check `tarea` se exigirá, y `verify` se exige después de J-01 / Y-01. Las issues viejas se transfieren a los repos nuevos y los números cambian: encuentra tus tareas con `gh issue list -R Subete-UD/<repo> --assignee @me --label tarea`, nunca por números viejos. La plantilla de CI que J-09 e Y-10 adoptan la publica K-06 en `trip-forge-infra` (`docs/plantilla-ci/`); esas dos tareas esperan a K-06.

## Scrumban en cinco líneas

1. Tablero: [Project #2](https://github.com/orgs/Subete-UD/projects/2), columnas Backlog, Ready, En curso, Revision, Hecho.
2. Límite de WIP: 2 tarjetas en curso por persona y 3 en Revision en total.
3. Reposición semanal: cada lunes se repone Ready con un máximo de 6 tarjetas.
4. Revisión cruzada en ciclo Kevin, Jhojan, Yader, Kevin: nadie aprueba su propio PR; se fusiona con squash.
5. Un PR por tarea, con `Closes #N` en la descripción (el check `tarea` lo exige).

## Regla de commits en tres líneas

1. Un commit por paso verificable (cambiar, probar, commitear), con tiempo real entre commits; nunca fechas reescritas ni commits en lote al final.
2. `git config user.email` correcto antes de empezar; sin `Co-Authored-By` ni «Generated with Claude Code».
3. Mensajes en inglés con prefijo `feat`, `fix`, `refactor`, `docs`, `ci` o `test`; un PR por tarea, de 3 a 8 commits.

## Estas guías son temporales

Viven en este repo solo mientras dura la división del trabajo. Se borran junto con `trip-forge`.
