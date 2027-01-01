#!/bin/sh
# Builds and slices the OLED window test piece -> oled_testpaneel.3mf (warnings per plate: result.json)
cd "$(dirname "$0")" || exit 1
python3 make_bambu_oledtest.py || exit 1
mkdir -p gcode_oledtest
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "printer_oledtest.json;proces_oledtest.json" \
  --load-filaments "pla_zwart_oledtest.json" \
  --load-assemble-list assemble_oledtest.json \
  --slice 0 --export-3mf "oled_testpaneel.3mf" --outputdir "$(pwd)" > cli_oledtest.log 2>&1
RC=$?
mv -f plate_*.gcode gcode_oledtest/ 2>/dev/null
cp -f result.json result_oledtest.json 2>/dev/null
python3 -c "
import json; d=json.load(open('result.json'))
for p in d.get('sliced_plates',[]): print('plaat', p.get('id'), 'waarschuwingen:', [w.get('msg') for w in p.get('warning_message',[])], 'tijd', p.get('sliced_time'), 'filament', [(f.get('used_g')) for f in p.get('filaments',[])])
print('rc', d.get('return_code'), d.get('error_string'))"
echo "rc=$RC"
