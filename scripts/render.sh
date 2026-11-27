#!/usr/bin/env bash
# Render a .pptx to PDF + PNG pages inside the slide-render container (LibreOffice + Noto CJK).
# Usage: render.sh <deck.pptx> [first_page] [last_page]
# Output: /tmp/ppt_inspect/<stem>.pdf and /tmp/ppt_inspect/<stem>-NN.png
set -euo pipefail
deck=$(readlink -f "$1"); first=${2:-}; last=${3:-}
dir=$(dirname "$deck"); stem=$(basename "${deck%.pptx}")
out=/tmp/ppt_inspect
mkdir -p "$out"
rm -f "$out/$stem"-*.png
if ! docker image inspect slide-render:24.04 >/dev/null 2>&1; then
  docker build --network host -t slide-render:24.04 -f "$(dirname "$0")/../assets/slide-render.Dockerfile" "$(dirname "$0")/../assets"
fi
range=""
[[ -n "$first" ]] && range="-f $first -l ${last:-$first}"
docker run --rm --network host --user "$(id -u):$(id -g)" -v "$dir":/in:ro -v "$out":/w slide-render:24.04 sh -c \
  "soffice --headless -env:UserInstallation=file:///w/.lo --convert-to pdf --outdir /w '/in/$stem.pptx' >/dev/null 2>&1 \
   && pdftoppm -png -r 110 $range '/w/$stem.pdf' '/w/$stem'"
ls "$out/$stem".pdf "$out/$stem"-*.png
