#!/bin/sh
# build both LED boards, DRC, renders.  ./run.sh
cd "$(dirname "$0")"
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 build_ledboard.py 2>&1 | grep -v "wxApp\|stdpbase\|assert\|memory leak"
for b in ledcol ledleft; do
  kicad-cli pcb drc --severity-all --format json -o $b.drc.json $b.kicad_pcb > /dev/null 2>&1
  python3 -c "
import json; from collections import Counter; d=json.load(open('$b.drc.json'))
print('$b DRC', dict(Counter((v['severity'], v['type']) for v in d['violations'])), 'unconnected', len(d['unconnected_items']))
for v in d['violations']:
    if v['severity']=='error': print('  ',v['type'],[i['description'] for i in v['items']])
for v in d['unconnected_items']: print('  U',[(i['description'],i['pos']) for i in v['items']])"
  kicad-cli pcb render --side top -w 1600 -h 1300 -o ${b}_top.png $b.kicad_pcb > /dev/null 2>&1
  kicad-cli pcb render --side bottom -w 1600 -h 1300 -o ${b}_bottom.png $b.kicad_pcb > /dev/null 2>&1
done
