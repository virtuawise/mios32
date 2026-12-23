#!/bin/sh
# Slices the synth stand front part (test pieces, 2 cheeks, 2 rails) for the P2S (0.4 nozzle) with Bambu Studio's CLI.
cd "$(dirname "$0")" || exit 1
python3 make_assemble.py || exit 1
mkdir -p gcode
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer.json;proces.json" \
  --load-filaments "filament_zwart.json" \
  --load-assemble-list assemble.json \
  --arrange 1 \
  --slice 0 --export-3mf "synthstand_voor_pla.3mf" --outputdir "$(pwd)" > cli.log 2>&1
RC=$?
mv -f plate_*.gcode gcode/ 2>/dev/null
echo "rc=$RC"
