#!/bin/sh
# Pictures of a placement: render.sh board.kicad_pcb out_prefix
set -e
for s in top bottom;do kicad-cli pcb render --side $s --background opaque --quality basic -w 1500 --height 2200 --zoom 1.0 -o "$2_$s.png" "$1" >/dev/null;done
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Cu,F.Courtyard,F.Fab,Edge.Cuts -o "$2_top.svg" "$1" >/dev/null
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --mirror -l B.Cu,B.Courtyard,B.Fab,Edge.Cuts -o "$2_bottom.svg" "$1" >/dev/null
