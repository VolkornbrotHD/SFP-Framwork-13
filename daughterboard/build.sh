#!/bin/sh
# Rebuilds the schematic, ERC report, netlist, parts list and PDF, then checks them.
set -e
cd "$(dirname "$0")"
P=Rev13_Daughterboard
python3 gen.py
kicad-cli sch erc --severity-all -o ERC.rpt $P.kicad_sch
kicad-cli sch export netlist -o $P.net $P.kicad_sch
kicad-cli sch export bom --fields 'Reference,Value,Footprint,LCSC,${QUANTITY},${DNP}' --labels 'Reference,Value,Footprint,LCSC,QUANTITY,DNP' --group-by 'Value,Footprint,LCSC,${DNP}' -o BOM.csv $P.kicad_sch
kicad-cli sch export pdf -o ${P}_schematic.pdf $P.kicad_sch
python3 check.py "$@"
