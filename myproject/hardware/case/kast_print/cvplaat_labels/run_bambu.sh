#!/bin/sh
# Builds and slices the labelled CV plate project (2 plates).
#   sh run_bambu.sh       -> cvplaat_labels.3mf     (0.4 nozzle, 0.20 mm layers)
#   sh run_bambu.sh 0.2   -> cvplaat_labels_02.3mf  (0.2 nozzle, 0.10 mm layers, sharper letters)
cd "$(dirname "$0")" || exit 1
N="${1:-0.4}"; SUF=""; [ "$N" = "0.2" ] && SUF="_02"
python3 make_bambu.py "$N" || exit 1
mkdir -p "gcode$SUF"
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer$SUF.json;proces$SUF.json" \
  --load-filaments "pla_zwart$SUF.json;pla_wit$SUF.json" \
  --load-assemble-list "assemble$SUF.json" \
  --slice 0 --export-3mf "cvplaat_labels$SUF.3mf" --outputdir "$(pwd)" > "cli$SUF.log" 2>&1
RC=$?
mv -f plate_*.gcode "gcode$SUF/" 2>/dev/null
echo "rc=$RC"
