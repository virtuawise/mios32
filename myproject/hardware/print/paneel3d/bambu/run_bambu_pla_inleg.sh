#!/bin/sh
# Builds and slices the PLA panel project (face up, raised legends, flat back): sh run_bambu_pla.sh
cd "$(dirname "$0")" || exit 1
python3 make_bambu_pla_inleg.py || exit 1
mkdir -p gcode_pla_inleg
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer_pla_inleg.json;proces_pla_inleg.json" \
  --load-filaments "pla_inleg_zwart.json;pla_inleg_wit.json" \
  --load-assemble-list assemble_pla_inleg.json \
  --slice 0 --export-3mf "octopus_paneel_pla_inleg.3mf" --outputdir "$(pwd)" > cli_pla_inleg.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_pla_inleg/ 2>/dev/null
echo "rc=$RC"
