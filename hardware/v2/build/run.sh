#!/bin/bash
# rebuild from spec.py + place.json: schematic, placement, routing, ground ties. (place.mjs N searches for a new layout.)
cd "$(dirname "$0")/.."; KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KP build/make_lib.py; python3 build/make_sch.py && $KP build/make_pcb.py && $KP build/route.py 14 && $KP build/finish.py "$PWD/dresscheck-v3.kicad_pcb" && $KP build/check.py
