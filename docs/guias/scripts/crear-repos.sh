#!/usr/bin/env bash
# Crea los tres repositorios vacios del grupo A en Subete-UD y da permiso de escritura
# a Jhojan y Yader (escribir y aprobar PR; no pueden cambiar la proteccion de main).
# Lo ejecuta Kevin con su cuenta kevintovar01. Es seguro repetirlo: si el repo existe, lo salta.
set -euo pipefail

ORG=Subete-UD
REPOS=(
  "trip-forge-crud|Súbete grupo A: API CRUD de rutas (Go, MongoDB, arquitectura hexagonal)"
  "trip-forge-mid|Súbete grupo A: API MID de rutas compatibles y panel del conductor (Go)"
  "trip-forge-infra|Súbete grupo A: entorno local, pruebas e2e y documentación de entrada"
)
COLABORADORES=(Jhojan98 YeyoDev99)

export GH_TOKEN="${GH_TOKEN:-$(gh auth token -u kevintovar01)}"

for entrada in "${REPOS[@]}"; do
  nombre="${entrada%%|*}"
  descripcion="${entrada#*|}"
  if gh repo view "$ORG/$nombre" >/dev/null 2>&1; then
    echo "ya existe: $nombre"
  else
    gh repo create "$ORG/$nombre" --public --description "$descripcion" >/dev/null
    echo "creado: $nombre"
  fi
  for usuario in "${COLABORADORES[@]}"; do
    gh api -X PUT "repos/$ORG/$nombre/collaborators/$usuario" -f permission=push --silent
    echo "  $usuario: escritura"
  done
done
