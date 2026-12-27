#!/bin/sh
# Step 2 of the renderings: boards from KiCad, pictures from Blender (made with 5.3). First run export_parts.py in FreeCAD.
set -e
cd "$(dirname "$0")"
for b in "../../rev13_2/Rev13_Mainboard mb" "../../daughterboard/Rev13_Daughterboard db"; do
    set -- $b
    kicad-cli pcb export glb -f --no-dnp --subst-models --include-pads --include-tracks --include-zones --include-silkscreen \
        --include-soldermask --user-origin 100x100mm -o "parts/$2.glb" "$1.kicad_pcb"
done
blender -b --factory-startup -P render.py -- 1800 1100 160 front back open
blender -b --factory-startup -P render.py -- 1300 1500 160 exploded
magick exploded.jpg -crop 900x1200+200+160 +repage -quality 90 exploded.jpg
