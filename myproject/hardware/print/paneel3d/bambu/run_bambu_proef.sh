#!/bin/sh
# Test piece for the tentacle sheen motif (66 x 64 mm cut from Paneel_M, proef_tentakel.json), Galaxy black, same
# presets as the PLA panel (run run_bambu_pla.sh first, it writes them): sh run_bambu_proef.sh
cd "$(dirname "$0")" || exit 1
P="$(cd .. && pwd)/out_pla/proef_tentakel.stl"
printf '{"plates": [{"plate_name": "Proef tentakel-glans", "need_arrange": true, "objects": [{"path": "%s", "count": 1, "filaments": [1], "object_name": "Proef tentakel"}]}]}\n' "$P" > assemble_proef.json
mkdir -p gcode_proef
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer_pla.json;proces_pla.json" \
  --load-filaments "pla_zwart.json" \
  --load-assemble-list assemble_proef.json \
  --slice 0 --export-3mf "octopus_proef_tentakel.3mf" --outputdir "$(pwd)" > cli_proef.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_proef/ 2>/dev/null
echo "rc=$RC"
