#!/usr/bin/env bash
# Etiquetas del tablero y proteccion de main para un repo del grupo A.
# Uso: ./proteger-repo.sh trip-forge-crud [check-requerido ...]
# Corre esto DESPUES del primer push a main: la proteccion exige PR y bloquea el push directo.
# Con ADMIN_BYPASS=1 los admins pueden fusionar sin esperar la aprobacion (enforce_admins=false).
# Los checks requeridos se pasan como argumentos cuando sus workflows ya corrieron una vez
# (por ejemplo: tarea verify image). Sin argumentos no se exige ninguno.
set -euo pipefail

ORG=Subete-UD
REPO="${1:?uso: $0 <repo> [check ...]}"; shift || true
export GH_TOKEN="${GH_TOKEN:-$(gh auth token -u kevintovar01)}"

etiqueta() { gh label create "$1" -R "$ORG/$REPO" --color "$2" --description "$3" --force >/dev/null; }
etiqueta tarea      1d76db "Unidad de trabajo del equipo; todo PR debe enlazar una"
etiqueta P0         b60205 "Bloquea la entrega o un criterio de la rúbrica"
etiqueta P1         d93f0b "Debe estar antes de la demostración"
etiqueta P2         fbca04 "Mejora de cierre"
etiqueta hecho      5319e7 "Trabajo ya entregado en main, registrado para el historial"
etiqueta ci         0e8a16 "Pipeline y automatización"
etiqueta contratos  006b75 "Contratos OpenAPI"
etiqueta gateway    c5def5 "Integración con el gateway y los demás servicios"
etiqueta despliegue bfd4f2 "Plataforma, secretos y Mongo administrado"
etiqueta docs       0075ca "README y documentación"
etiqueta gobernanza d4c5f9 "Ramas, revisiones y reglas del repositorio"
etiqueta core       ededed "Lógica del servicio"
etiqueta arquitectura 7057ff "Reorganización hexagonal"

ENFORCE=true; [ "${ADMIN_BYPASS:-0}" = 1 ] && ENFORCE=false

if [ "$#" -gt 0 ]; then
  checks=$(printf '"%s",' "$@"); checks="[${checks%,}]"
  estado="{\"strict\": false, \"contexts\": $checks}"
else
  estado=null
fi

gh api -X PUT "repos/$ORG/$REPO/branches/main/protection" --input - >/dev/null <<EOF
{
  "required_status_checks": $estado,
  "enforce_admins": $ENFORCE,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true,
    "require_code_owner_reviews": false
  },
  "restrictions": null,
  "required_conversation_resolution": true,
  "allow_force_pushes": false,
  "allow_deletions": false
}
EOF
echo "$REPO: etiquetas listas y main protegida (PR + 1 aprobación, admins enforced=$ENFORCE)"
