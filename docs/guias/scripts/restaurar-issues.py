#!/usr/bin/env python3
"""Recrea las issues de un repo desde su respaldo JSON, en el mismo orden (los numeros se conservan).
Uso: GH_TOKEN=... restaurar-issues.py <repo> <respaldo.json>
Conserva titulo, cuerpo, etiquetas, responsables y estado cerrado. Se pierden fechas y comentarios.
"""
import json, subprocess, sys

ORG = "Subete-UD"
repo, ruta = sys.argv[1], sys.argv[2]
issues = sorted(json.load(open(ruta)), key=lambda i: i["number"])


def gh(*a):
    r = subprocess.run(["gh", *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(a[:3])} fallo: {r.stderr.strip()}")
    return r.stdout.strip()


existentes = {int(x["number"]): x["title"] for x in json.loads(
    gh("issue", "list", "-R", f"{ORG}/{repo}", "--state", "all", "--limit", "200", "--json", "number,title"))}

for i in issues:
    if i["number"] in existentes:
        print(f"#{i['number']} ya existe, se salta")
        continue
    args = ["issue", "create", "-R", f"{ORG}/{repo}", "-t", i["title"], "-b", i["body"] or "(sin descripcion)"]
    for l in i["labels"]:
        args += ["-l", l["name"]]
    for a in i["assignees"]:
        args += ["-a", a["login"]]
    url = gh(*args)
    numero = int(url.rsplit("/", 1)[1])
    if numero != i["number"]:
        sys.exit(f"el numero cambio: era #{i['number']} y quedo #{numero}; detengo para revisar")
    if i["state"] == "CLOSED":
        razon = "not planned" if i.get("stateReason") == "NOT_PLANNED" else "completed"
        gh("issue", "close", url, "-R", f"{ORG}/{repo}", "--reason", razon)
    print(url, "(cerrada)" if i["state"] == "CLOSED" else "")
