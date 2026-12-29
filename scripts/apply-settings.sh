#!/bin/bash
# Set System Artwork, System Logos and Color Scheme to Custom, then restart EmulationStation.
# Usage: scripts/apply-settings.sh [address]   (asks once for the handheld's password)
set -uo pipefail
cd "$(dirname "$0")/.."
HOST=${1:-$(cat .handheld 2>/dev/null || true)}
[ -n "$HOST" ] || { echo "Usage: $0 <handheld address>   (or put the address in a file called .handheld)"; exit 1; }
SSH=${SSH_CMD:-ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new}
OUT=${OUT:-preview/handheld.png}
T=$(mktemp); trap 'rm -f "$T"' EXIT
$SSH "root@$HOST" "sh -s" < scripts/apply-settings-remote.sh > "$T"; code=$?
[ -s "$T" ] && mkdir -p "$(dirname "$OUT")" && cp "$T" "$OUT" && echo "Screenshot saved to $OUT"
echo "FINISHED with code $code"
exit $code
