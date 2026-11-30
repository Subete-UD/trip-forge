# Guías para trabajar la reescritura (temporal)

Tres repos nuevos arrancaron con solo un README y el código se **porta** desde el repo viejo (`Subete-UD/trip-forge`,
commit `2cbae04`). **No borren el repo viejo hasta que salgan las notas finales.**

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
