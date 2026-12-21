#!/bin/sh
# Builds and slices the knob project with Bambu Studio's CLI (P2S, 0.2 mm nozzle):
#   sh run_bambu.sh        -> octopus_knoppen_pla_02.3mf  (black PLA, default)
#   sh run_bambu.sh petg   -> octopus_knoppen_petg_02.3mf
cd "$(dirname "$0")" || exit 1
MAT="${1:-pla}"
python3 make_bambu.py "$MAT" || exit 1
mkdir -p "gcode_${MAT}_02"
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces.json" \
  --load-filaments "filament_zwart.json" \
  --load-assemble-list assemble.json \
  --arrange 1 \
  --slice 0 --export-3mf "octopus_knoppen_${MAT}_02.3mf" --outputdir "$(pwd)" > "cli_${MAT}_02.log" 2>&1
RC=$?
mv -f plate_*.gcode "gcode_${MAT}_02/" 2>/dev/null
cp -f result.json "result_${MAT}.json" 2>/dev/null
echo "rc=$RC"
