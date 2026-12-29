#!/bin/sh
# Builds and slices the labelled CV plate v2 project (2 plates) -> cvplaat_labels_v2.3mf
cd "$(dirname "$0")" || exit 1
python3 make_bambu.py || exit 1
mkdir -p gcode
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces.json" \
  --load-filaments "pla_zwart.json;pla_wit.json" \
  --load-assemble-list assemble.json \
  --slice 0 --export-3mf "cvplaat_labels_v2.3mf" --outputdir "$(pwd)" > cli.log 2>&1
RC=$?
mv -f plate_*.gcode gcode/ 2>/dev/null
echo "rc=$RC"
