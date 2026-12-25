#!/bin/bash
# re-export every file made from the board
cd "$(dirname "$0")/.."; K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli; B=dresscheck-v3.kicad_pcb; mkdir -p factory/gerbers pictures
( $K pcb export gerbers -o factory/gerbers/ -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $B; $K pcb export drill -o factory/gerbers/ --excellon-units mm --excellon-separate-th $B; cd factory/gerbers && zip -qFS ../dresscheck-v3-gerbers.zip * ) &
$K sch export bom -o factory/parts-list.csv --fields 'Reference,Value,Footprint,${QUANTITY}' --labels 'Ref,Value,Footprint,Qty' --group-by 'Value,Footprint' --exclude-dnp dresscheck-v3.kicad_sch &
$K pcb export pos -o factory/placement.csv --format csv --units mm --side both --exclude-dnp $B &
$K sch export pdf -o dresscheck-v3-schematic.pdf dresscheck-v3.kicad_sch &
$K pcb export step -f --subst-models -o dresscheck-v3-board-3d.step $B &
$K pcb render -o pictures/top.png --side top --zoom 1 --width 1400 --height 1400 --quality high --background opaque $B &
$K pcb render -o pictures/underside.png --side bottom --zoom 1 --width 1400 --height 1400 --quality high --background opaque $B &
$K pcb render -o pictures/angle.png --rotate "-35,0,20" --perspective --zoom 1 --width 1600 --height 1200 --quality high --background opaque $B &
wait
