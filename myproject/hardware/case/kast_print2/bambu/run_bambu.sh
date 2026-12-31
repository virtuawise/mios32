#!/bin/sh
# Slices the printed hybrid case: two projects because the body halves need supports and the rest does not.
#   kast_romp.3mf  (plates: body left, body right)
#   kast_rest.3mf  (plates: cheek left, cheek right, 6 bowtie keys)
cd "$(dirname "$0")" || exit 1
python3 make_bambu.py || exit 1
for T in romp rest voorkap; do
  mkdir -p "gcode_$T"
  /Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
    --load-settings "printer.json;proces_$T.json" \
    --load-filaments "pla_mat_zwart.json" \
    --load-assemble-list "assemble_$T.json" \
    --arrange 1 \
    --slice 0 --export-3mf "kast_$T.3mf" --outputdir "$(pwd)" > "cli_$T.log" 2>&1
  echo "$T rc=$?"
  mv -f plate_*.gcode "gcode_$T/" 2>/dev/null
  # Bambu's own warnings (floating regions / cantilever / empty layers) are only in result.json, not in the log
  cp -f result.json "result_$T.json"
  python3 -c "import json; [print('  plate %d %s: %s' % (p['id'], ','.join(o['name'] for o in p['objects']), p.get('warning_message') or 'OK')) for p in json.load(open('result_$T.json'))['sliced_plates']]"
done
