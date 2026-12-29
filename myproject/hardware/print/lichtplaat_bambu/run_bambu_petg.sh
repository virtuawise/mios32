#!/bin/sh
# Builds and slices the PETG light frame project (3 plates) -> lichtplaat_v2_petg.3mf
cd "$(dirname "$0")" || exit 1
python3 make_bambu_petg.py || exit 1
mkdir -p gcode_petg
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces_petg.json" \
  --load-filaments "petg_zwart.json" \
  --load-assemble-list assemble_petg.json \
  --slice 0 --export-3mf "lichtplaat_v2_petg.3mf" --outputdir "$(pwd)" > cli_petg.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_petg/ 2>/dev/null
echo "rc=$RC"
