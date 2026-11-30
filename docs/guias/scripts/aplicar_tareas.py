#!/usr/bin/env python3
"""Reescribe las issues de tareas en GitHub desde tareas.py.
Uso: GH_TOKEN=... python3 aplicar_tareas.py [--dry]

- Edita titulo, cuerpo y etiquetas de cada tarea en su numero de issue (reabre las cerradas).
- Crea la issue que no exista (Y-12).
- En las issues de trabajo ya hecho, enlaza los hashes de commit al repo viejo.
"""
import json
import re
import subprocess
import sys

import tareas as t

DRY = "--dry" in sys.argv
HECHAS = {"trip-forge-crud": [11, 12, 13, 14, 15], "trip-forge-mid": [13, 14, 15], "trip-forge-infra": [11]}


def gh(*a, entrada=None):
    r = subprocess.run(["gh", *a], capture_output=True, text=True, input=entrada)
    if r.returncode:
        sys.exit(f"gh {' '.join(a[:4])} falló: {r.stderr.strip()}")
    return r.stdout.strip()


def cuerpo(x):
    autor = t.AUTORES[x["owner"]]
    out = ["## Contexto"]
    if x["req"]:
        out += [f"Historia: {x['req']}. {t.HU[x['req']]}", ""]
    out += [x["ctx"], ""]
    if x.get("nota"):
        out += [f"**Ojo:** {x['nota']}", ""]
    out += [f"## Fuente en el repo de referencia (`{t.ORG}/trip-forge`, commit `{t.REF_COMMIT}`)"]
    out += [f"- {f}" for f in x["fuente"]]
    out += ["", "## Destino (nuevo)"] + [f"- {d}" for d in x["destino"]]
    out += ["", "## Qué hacer"] + [f"{i}. {p}" for i, p in enumerate(x["pasos"], 1)]
    out += ["", "## Criterio de hecho"] + [f"- [ ] {h}" for h in x["hecho"]]
    out += ["", f"Verifica con: `{x['verif']}`", "", "## Referencias",
            f"- Tarea {x['id']} en la [guía de {autor['nombre'].split()[0]}]({t.GUIAS_URL}/{autor['guia']}) (método de portado, regla de commits y prompt de arranque).",
            "- Portar es leer, entender y reescribir en `domain` ← `app` ← `adapters`; no copiar carpetas. Commits progresivos y un PR con `Closes #N`."]
    return "\n".join(out) + "\n"


def etiquetas(x):
    return ["tarea", x["prio"], *x["labels"]]


def aplicar(x):
    repo = f"{t.ORG}/{x['repo']}"
    titulo = f"{x['id']} {x['titulo']}"
    deseadas = etiquetas(x)
    if DRY:
        print(x["repo"], x["slot"], titulo, deseadas)
        return
    try:
        actual = json.loads(gh("issue", "view", str(x["slot"]), "-R", repo, "--json", "state,labels,assignees"))
    except SystemExit:
        actual = None
    if actual is None:
        url = gh("issue", "create", "-R", repo, "-t", titulo, "-b", cuerpo(x), "-a", t.AUTORES[x["owner"]]["gh"],
                 *sum((["-l", l] for l in deseadas), []))
        print("creada", url)
        return
    quitar = [l["name"] for l in actual["labels"] if l["name"] not in deseadas]
    args = ["issue", "edit", str(x["slot"]), "-R", repo, "-t", titulo, "-b", cuerpo(x), "--add-label", ",".join(deseadas)]
    if quitar:
        args += ["--remove-label", ",".join(quitar)]
    gh(*args)
    if actual["state"] == "CLOSED":
        gh("issue", "reopen", str(x["slot"]), "-R", repo)
    print("editada", x["repo"], x["slot"], titulo)


def enlazar_commits(repo, n):
    r = f"{t.ORG}/{repo}"
    cuerpo_actual = json.loads(gh("issue", "view", str(n), "-R", r, "--json", "body"))["body"]
    if "github.com/Subete-UD/trip-forge/commit/" in cuerpo_actual:
        return
    nuevo = re.sub(r"^- ([0-9a-f]{7}) ", lambda m: f"- [{m.group(1)}](https://github.com/{t.ORG}/trip-forge/commit/{m.group(1)}) ",
                   cuerpo_actual, flags=re.M)
    nuevo = nuevo.replace("## Commits en main", "## Commits (repo de referencia `Subete-UD/trip-forge`)")
    if nuevo != cuerpo_actual:
        if not DRY:
            gh("issue", "edit", str(n), "-R", r, "-b", nuevo)
        print("commits enlazados", repo, n)


for x in t.TODAS:
    aplicar(x)
for repo, numeros in HECHAS.items():
    for n in numeros:
        enlazar_commits(repo, n)
