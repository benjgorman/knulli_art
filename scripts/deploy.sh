#!/bin/bash
# Upload the artwork, then restart EmulationStation, over one connection.
# Usage: scripts/deploy.sh [address]   (asks once for the handheld's password)
set -uo pipefail
cd "$(dirname "$0")/.."
HOST=${1:-$(cat .handheld 2>/dev/null || true)}
[ -n "$HOST" ] || { echo "Usage: $0 <handheld address>   (or put the address in a file called .handheld)"; exit 1; }
D=$(mktemp -d /tmp/abn.XXXXXX); K="$D/s"
# The shared connection exists only while this script runs.
trap 'ssh -S "$K" -O exit "root@$HOST" 2>/dev/null; rm -rf "$D"' EXIT
# The handheld drops off Wi-Fi when it sleeps, so wait up to ten minutes for it.
if ! nc -z -G 3 "$HOST" 22 2>/dev/null; then
 echo "Waiting for the handheld. Wake it up and keep the controller connected."
 end=$((SECONDS+600)); until nc -z -G 3 "$HOST" 22 2>/dev/null; do [ $SECONDS -gt $end ] && { echo "FAILED: the handheld did not wake up"; exit 1; }; sleep 2; done
 echo "The handheld is awake."
fi
ssh -M -S "$K" -fN -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new "root@$HOST" || { echo "DEPLOY FAILED: could not connect"; exit 1; }
export SSH_CMD="ssh -S $K"
scripts/upload.sh "$HOST" || { echo "DEPLOY FAILED: upload"; exit 1; }
scripts/apply-settings.sh "$HOST" || { echo "DEPLOY INCOMPLETE: uploaded, but not restarted"; exit 1; }
if [ -x .venv/bin/python ]; then
 .venv/bin/python scripts/icon_seen.py preview/handheld.png && echo "The controller icon is showing" || echo "The controller icon is not in the picture (is an extra controller connected?)"
fi
echo "DEPLOY OK"
