#!/bin/sh
# Builds and slices the PLA panel project (face up, raised legends, flat back): sh run_bambu_pla.sh
cd "$(dirname "$0")" || exit 1
python3 make_bambu_pla.py || exit 1
mkdir -p gcode_pla
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer_pla.json;proces_pla.json" \
  --load-filaments "pla_zwart.json;pla_wit.json" \
  --load-assemble-list assemble_pla.json \
  --slice 0 --export-3mf "octopus_paneel_pla_voorkant_boven.3mf" --outputdir "$(pwd)" > cli_pla.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_pla/ 2>/dev/null
echo "rc=$RC"
