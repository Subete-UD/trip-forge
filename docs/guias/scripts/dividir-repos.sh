#!/usr/bin/env bash
# Divide el historial de trip-forge en tres clones nuevos conservando autores y fechas.
# Nunca toca el repositorio original: clona de GitHub y reescribe solo las copias.
#
# Requisitos: git-filter-repo (sudo pacman -S git-filter-repo) y acceso SSH a Subete-UD.
# Uso:        ./dividir-repos.sh [directorio-destino]      (por defecto ~/Documents/universidad/grupo-a)
#
# Que queda en cada repo (las rutas no cambian; cada duenio hace la reorganizacion hexagonal despues):
#   trip-forge-crud   todo menos lo exclusivo del MID y de infra
#   trip-forge-mid    todo menos lo exclusivo del CRUD y de infra
#   trip-forge-infra  solo compose, .env.example, visor de documentacion y documentos del curso
# docs/guias se excluye de crud y mid: ahi viven las guias temporales con las tareas de los tres autores.
# Los paquetes compartidos (internal/httpapi, clients, matching, mid, rutas) quedan en CRUD y MID;
# las tareas J-01 y Y-01 los van quitando en commits propios hasta que cada repo compile solo con lo suyo.
set -euo pipefail

ORG=Subete-UD
ORIGEN="git@github.com:$ORG/trip-forge.git"
DESTINO="$(realpath -m "${1:-$HOME/Documents/universidad/grupo-a}")"
EMAIL=kevinetl01@gmail.com
NOMBRE="Kevin Emmanuel Tovar Lizarazo"

command -v git-filter-repo >/dev/null || { echo "falta git-filter-repo: sudo pacman -S git-filter-repo"; exit 1; }
mkdir -p "$DESTINO"

# dividir <repo> <modo: quitar|conservar> <ruta>...
dividir() {
  local repo=$1 modo=$2; shift 2
  local dir="$DESTINO/$repo"
  [ -e "$dir" ] && { echo "ya existe $dir, bórralo tú si quieres repetir"; exit 1; }

  git clone --quiet --single-branch --branch main "$ORIGEN" "$dir"
  cd "$dir"

  local banderas=()
  [ "$modo" = quitar ] && banderas+=(--invert-paths)
  for ruta in "$@"; do banderas+=(--path "$ruta"); done
  git filter-repo --quiet "${banderas[@]}"

  git remote add origin "git@github.com:$ORG/$repo.git"
  git config user.email "$EMAIL"
  git config user.name "$NOMBRE"
  echo "== $repo"; git shortlog -sn --no-merges main | head -5
  cd - >/dev/null
}

dividir trip-forge-crud quitar \
  cmd/rutas-mid cmd/docs api/rutas-mid.openapi.yaml \
  test/integration/mid_busqueda_test.go test/integration/mid_panel_test.go \
  compose.yaml docs/site docs/guias .run X1.cluster-subete.md PROPUESTA-GRUPO-A.md

dividir trip-forge-mid quitar \
  cmd/rutas-crud cmd/seed cmd/docs api/rutas-crud.openapi.yaml internal/mongorutas \
  test/integration/crud_edicion_test.go test/integration/crud_helpers_test.go \
  test/integration/crud_listado_test.go test/integration/cupos_test.go \
  compose.yaml docs/site docs/guias .run X1.cluster-subete.md PROPUESTA-GRUPO-A.md

dividir trip-forge-infra conservar \
  compose.yaml .env.example docs/site X1.cluster-subete.md PROPUESTA-GRUPO-A.md LICENSE .gitignore

cat <<EOF

Listo en $DESTINO. Revisa cada clon (git log --oneline | head) y sube cuando estes conforme:

  git -C $DESTINO/trip-forge-crud  push -u origin main
  git -C $DESTINO/trip-forge-mid   push -u origin main
  git -C $DESTINO/trip-forge-infra push -u origin main
EOF
