#!/bin/bash
# Back up the theme customisations on the handheld, then copy the Accent ZIP over.
# Usage: scripts/upload.sh [address]   (asks once for the handheld's password)
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=${1:-$(cat .handheld 2>/dev/null || true)}
[ -n "$HOST" ] || { echo "Usage: $0 <handheld address>   (or put the address in a file called .handheld)"; exit 1; }
SSH=${SSH_CMD:-ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new}
BASE=${REMOTE_BASE:-/userdata}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
unzip -q Art-Book-Next-Accents.zip -d "$T/zip"
cd "$T/zip/userdata"
find theme-customizations -type f | LC_ALL=C sort | while read -r f; do echo "$(md5 -q "$f")  $f"; done > "$T/want"
echo "Uploading $(wc -l < "$T/want" | tr -d ' ') files to $HOST"
COPYFILE_DISABLE=1 tar --format ustar -cf "$T/a.tar" theme-customizations
REMOTE="set -e; cd $BASE
D=theme-customizations/art-book-next
if [ -d \$D ]; then B=art-book-next-backup-\$(date +%Y%m%d-%H%M%S).tar.gz; tar -czf \$B \$D; tar -tzf \$B >/dev/null; echo \"Backup: $BASE/\$B\" >&2; else echo 'Nothing to back up' >&2; fi
tar -xof -
find \$D/logos -name '*.svg' 2>/dev/null | sed 's/^/Custom SVG that overrides a PNG: /' >&2 || true
sync
md5sum \$D/artwork/*.png \$D/logos/*.png \$D/icons/* \$D/colors.xml"
$SSH "root@$HOST" "$REMOTE" < "$T/a.tar" > "$T/got"
sed 's/  \*/  /' "$T/got" | LC_ALL=C sort > "$T/g"; LC_ALL=C sort "$T/want" > "$T/w"
if [ -z "$(LC_ALL=C comm -23 "$T/w" "$T/g")" ]; then
 echo "UPLOAD OK: every file matches. Restart EmulationStation to see them."
else
 echo "UPLOAD PROBLEM: these files did not match"; LC_ALL=C comm -23 "$T/w" "$T/g"; exit 1
fi
