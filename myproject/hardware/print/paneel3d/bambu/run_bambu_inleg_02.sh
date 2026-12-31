#!/bin/sh
cd "$(dirname "$0")" || exit 1
python3 make_bambu_inleg_02.py || exit 1
for T in inleg_02 boven_02; do
  P=proces_inleg_02.json; [ $T = boven_02 ] && P=proces_boven_02.json
  mkdir -p gcode_$T
  /Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
    --load-settings "printer_inleg_02.json;$P" \
    --load-filaments "inleg_02_zwart.json;inleg_02_wit.json" \
    --load-assemble-list "assemble_$T.json" \
    --slice 0 --export-3mf "proef_$T.3mf" --outputdir "$(pwd)" > cli_$T.log 2>&1
  echo "$T rc=$?"; mv -f plate_*.gcode gcode_$T/ 2>/dev/null
  cp -f result.json result_$T.json
  python3 -c "import json; [print('  plate %d: %s' % (p['id'], p.get('warning_message') or 'OK')) for p in json.load(open('result_$T.json'))['sliced_plates']]"
done
