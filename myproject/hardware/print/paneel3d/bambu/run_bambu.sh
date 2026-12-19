#!/bin/sh
# Builds and slices the Bambu project with Bambu Studio's CLI (3 plates: L, M, R).
#   sh run_bambu.sh 0.4   -> octopus_paneel_petg_04.3mf
#   sh run_bambu.sh 0.2   -> octopus_paneel_petg_02.3mf
cd "$(dirname "$0")" || exit 1
N="${1:-0.4}"
TAG=$(echo "$N" | tr -d .)
python3 make_bambu.py "$N" || exit 1
mkdir -p "gcode_$TAG"
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces.json" \
  --load-filaments "petg_zwart.json;petg_wit.json" \
  --load-assemble-list assemble.json \
  --slice 0 --export-3mf "octopus_paneel_petg_$TAG.3mf" --outputdir "$(pwd)" > "cli_$TAG.log" 2>&1
RC=$?
mv -f plate_*.gcode "gcode_$TAG/" 2>/dev/null
echo "rc=$RC"
