#!/bin/sh
# Gerber + drill zip for JLCPCB:  ./make_gerbers.sh <name> <path/to/board.kicad_pcb>   -> fab/gerber_<name>/, fab/<name>.zip
# (same layer set as the earlier zips; Edge.Cuts chained into closed paths by chain_outline.py)
set -eu
[ $# -eq 2 ] || { echo "usage: $0 name board.kicad_pcb" >&2; exit 1; }
N=$1
case "$N" in *[!a-z0-9_]*|"") echo "bad name '$N'" >&2; exit 1;; esac
[ -f "$2" ] || { echo "no board file '$2'" >&2; exit 1; }
PCB="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
cd "$(dirname "$0")"
O="gerber_$N"
rm -rf "./$O"; mkdir "./$O"
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --no-netlist \
  -o "./$O" "$PCB" > /dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o "./$O/" "$PCB" > /dev/null
G="./$O/$(basename "$PCB" .kicad_pcb)-Edge_Cuts.gm1"
python3 chain_outline.py "$G" "$G.tmp"
mv "$G.tmp" "$G"
rm -f "./$N.zip"
(cd "./$O" && zip -q "../$N.zip" ./*)
unzip -l "./$N.zip" | tail -1
