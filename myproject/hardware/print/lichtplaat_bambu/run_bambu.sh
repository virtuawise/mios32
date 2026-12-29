#!/bin/sh
# Builds and slices light frame v3 (3 plates) -> lichtplaat_v3.3mf
cd "$(dirname "$0")" || exit 1
python3 make_bambu.py || exit 1
mkdir -p gcode_v3
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces_v3.json" \
  --load-filaments "pla_mat_zwart.json" \
  --load-assemble-list assemble_v3.json \
  --slice 0 --export-3mf "lichtplaat_v3.3mf" --outputdir "$(pwd)" > cli_v3.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_v3/ 2>/dev/null
echo "rc=$RC"
