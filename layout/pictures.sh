#!/bin/sh
# placement.pdf (four pages, outlines and part names) and placement.png (3D view) from the two saved boards
set -e
cd "$(dirname "$0")"; T=$(mktemp -d)
for b in Daughterboard:daughterboard Mainboard:rev13_2;do n=${b%%:*};f=../${b##*:}/Rev13_$n.kicad_pcb
 ./render.sh "$f" "$T/$n";done
python3 - "$T" <<'P'
import re,sys
T=sys.argv[1];i=0
for n,l in (('Daughterboard','FPGA daughterboard'),('Mainboard','Mainboard')):
    for s,t in (('top','top, seen from above'),('bottom','underside, seen from below (mirrored)')):
        x=open(f'{T}/{n}_{s}.svg').read();vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',x)[1].split()];k=min(180/vb[2],255/vb[3]);body=x[x.index('>',x.index('<svg'))+1:x.rindex('</svg>')]
        i+=1;open(f'{T}/p{i}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="210mm" height="297mm" viewBox="0 0 210 297"><rect width="210" height="297" fill="white"/><text x="15" y="16" font-family="sans-serif" font-size="6">{l}: {t}</text><text x="15" y="23" font-family="sans-serif" font-size="3.6">First placement, not wired. Scale about {k:.1f} : 1. USB-C end at the top, module opening at the bottom.</text><svg x="{105-vb[2]*k/2:.2f}" y="30" width="{vb[2]*k:.2f}" height="{vb[3]*k:.2f}" viewBox="{" ".join(map(str,vb))}">{body}</svg></svg>')
P
for i in 1 2 3 4;do rsvg-convert -f pdf -o "$T/p$i.pdf" "$T/p$i.svg";done
pdfunite "$T"/p?.pdf placement.pdf
magick "$T"/Daughterboard_top.png "$T"/Daughterboard_bottom.png "$T"/Mainboard_top.png "$T"/Mainboard_bottom.png -resize x1100 +append placement.png
rm -r "$T"
