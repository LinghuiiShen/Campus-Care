#!/usr/bin/env bash
# Owner-only deployment helper. Does not grant Docker access to teammates.
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
compose=(docker compose --env-file "$project_root/deploy/team/host.env" -f "$project_root/deploy/team/compose.yaml")
case "${1:-}" in
  validate) "${compose[@]}" config --quiet ;;
  build) "${compose[@]}" build gateway; "${compose[@]}" pull tailscale model ;;
  network) "${compose[@]}" up -d tailscale ;;
  login) "${compose[@]}" exec tailscale tailscale up --hostname=campus-care-project --accept-dns=false --accept-routes=false --ssh=false ;;
  gpu-check) "${compose[@]}" run --rm --no-deps --entrypoint nvidia-smi model --query-gpu=name,memory.total --format=csv ;;
  start) "${compose[@]}" up -d ;;
  apply-hostname) "${compose[@]}" up -d --force-recreate gateway ;;
  node-status) "${compose[@]}" exec -T tailscale tailscale status --json | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps({"state":d.get("BackendState"),"project_node":d.get("Self",{}).get("HostName"),"dns":d.get("Self",{}).get("DNSName")},indent=2))' ;;
  verify-loopback) "${compose[@]}" exec -T gateway python3 -c 'import json,urllib.request; print(json.loads(urllib.request.urlopen("http://127.0.0.1:8770/healthz").read())); print(json.loads(urllib.request.urlopen("http://project-model:11434/api/ps").read()))' ;;
  stop) "${compose[@]}" down ;;
  *) echo 'Usage: manage.sh {validate|build|network|login|gpu-check|start|apply-hostname|node-status|verify-loopback|stop}' >&2; exit 2 ;;
esac
