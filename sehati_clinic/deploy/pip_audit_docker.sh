#!/usr/bin/env bash
# Scan kerentanan dependensi Python di dalam container sehati-app (ASVS V14.5.2, S2).
# Dijalankan di host Mini PC (cron mingguan atau manual).
# Tidak mengubah image container; hanya membaca `pip freeze` dari sehati-app.
#
# Manual (di Mini PC):
#   cd /srv/sehati && bash deploy/pip_audit_docker.sh
#
# Output: logs/pip_audit/cron.log + JSON bertanggal + latest.json.
# Exit: 0 = aman, 2 = ADA kerentanan, 1 = error.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

CONTAINER="${SEHATI_CONTAINER:-sehati-app}"
UVX_BIN="${UVX_BIN:-$HOME/.local/bin/uvx}"
OUTDIR="logs/pip_audit"
mkdir -p "$OUTDIR"

STAMP="$(date +%Y%m%dT%H%M)"
TMPREQ="$(mktemp /tmp/sehati_pip_freeze_XXXXXX.txt)"
JSON="$OUTDIR/pip_audit_${STAMP}.json"
LOG="$OUTDIR/cron.log"
RETENTION="${PIP_AUDIT_RETENTION:-12}"

trap 'rm -f "$TMPREQ"' EXIT

log() { echo "[$(date -Is)] $*" | tee -a "$LOG"; }

if [ ! -x "$UVX_BIN" ]; then
  UVX_BIN="$(command -v uvx || true)"
fi
if [ -z "$UVX_BIN" ]; then
  log "ERROR: uvx tidak ditemukan."
  exit 1
fi

if ! docker exec "$CONTAINER" pip freeze > "$TMPREQ" 2>>"$LOG"; then
  log "ERROR: gagal membaca pip freeze dari container $CONTAINER."
  exit 1
fi

log "pip-audit Docker scan mulai (container=$CONTAINER, paket=$(wc -l < "$TMPREQ"))"
"$UVX_BIN" pip-audit --no-deps --disable-pip -r "$TMPREQ" -f json -o "$JSON" --desc off 2>>"$LOG" || true
"$UVX_BIN" pip-audit --no-deps --disable-pip -r "$TMPREQ" --desc off >> "$LOG" 2>&1 || true

COUNT="$(python3 - "$JSON" <<'PYEOF'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    print("-1")
    sys.exit(0)
deps = d.get("dependencies", []) if isinstance(d, dict) else d
n = 0
if isinstance(deps, list):
    for p in deps:
        if isinstance(p, dict):
            n += len(p.get("vulns", []) or [])
print(n)
PYEOF
)"

cp -f "$JSON" "$OUTDIR/latest.json" 2>/dev/null || true

FINAL_RC=0
if [ "${COUNT:-0}" -gt 0 ] 2>/dev/null; then
  log "TEMUAN: $COUNT kerentanan pada container $CONTAINER — lihat $JSON"
  echo "$COUNT vuln @ $STAMP" > "$OUTDIR/VULN_FOUND"
  FINAL_RC=2
elif [ "${COUNT:-0}" -lt 0 ] 2>/dev/null; then
  log "ERROR: gagal mem-parse hasil JSON $JSON"
  FINAL_RC=1
else
  log "Aman: 0 kerentanan pada snapshot ini."
  rm -f "$OUTDIR/VULN_FOUND" 2>/dev/null || true
fi

ls -1t "$OUTDIR"/pip_audit_*.json 2>/dev/null | tail -n +"$((RETENTION+1))" | xargs -r rm -f || true
log "selesai (rc=$FINAL_RC)"
exit "$FINAL_RC"
