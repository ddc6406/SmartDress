"""Local symbol + footprints. Pin table: ESP32-C3-MINI-1 datasheet v2.3 table 3-1. Pads: figure 11-1 (same as C6-MINI-1)."""
import os,pcbnew
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=D+"/dresscheck_v3.pretty"
e='(effects (font (size 1.27 1.27)))'; o=[]
def pin(n,name,x,y,a,t,hide=False): o.append(f'(pin {t} line (at {x} {y} {a}) (length 2.54){" (hide yes)" if hide else ""} (name "{name}" {e}) (number "{n}" {e}))')
pin(3,"3V3",0,17.78,270,"power_in")
for i,(n,k) in enumerate([(8,"EN"),(12,"IO0"),(13,"IO1"),(5,"IO2"),(6,"IO3"),(18,"IO4"),(19,"IO5"),(20,"IO6"),(21,"IO7")]): pin(n,k,-15.24,12.7-i*2.54,0,"input" if k=="EN" else "bidirectional")
for i,(n,k) in enumerate([(22,"IO8"),(23,"IO9"),(16,"IO10"),(26,"IO18/D-"),(27,"IO19/D+"),(30,"RXD0/IO20"),(31,"TXD0/IO21")]): pin(n,k,15.24,12.7-i*2.54,180,"bidirectional")
for i,n in enumerate([1,2,11,14]+list(range(36,54))): pin(n,"GND",0,-15.24,90,"power_in" if i==0 else "passive",i>0)
for i,n in enumerate([4,7,9,10,15,17,24,25,28,29,32,33,34,35]): pin(n,"NC",-7.62+i*1.27,-10.16,90,"no_connect",True)
P=lambda k,v,y,h=False: f'(property "{k}" "{v}" (at 0 {y} 0){" (hide yes)" if h else ""} {e})'
open(D+"/dresscheck_v3.kicad_sym","w").write('(kicad_symbol_lib (version 20251024) (generator "dresscheck")\n(symbol "ESP32-C3-MINI-1" (exclude_from_sim no) (in_bom yes) (on_board yes)\n'+"\n".join([P("Reference","U",20),P("Value","ESP32-C3-MINI-1",-20),P("Footprint","dresscheck_v3:ESP32-C3-MINI-1",0,True),P("Datasheet","https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf",0,True),P("Description","ESP32-C3 Bluetooth LE module",0,True)])+'\n(symbol "ESP32-C3-MINI-1_0_1" (rectangle (start -12.7 15.24) (end 12.7 -12.7) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "ESP32-C3-MINI-1_1_1"\n'+"\n".join(o)+'\n)\n)\n)\n')
f=pcbnew.FootprintLoad("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/RF_Module.pretty","ESP32-C6-MINI-1")
for z in list(f.Zones()): f.Delete(z)
for g in list(f.GraphicalItems()):
    if g.GetLayer() in(pcbnew.F_CrtYd,pcbnew.Dwgs_User,pcbnew.Cmts_User): f.Delete(g)
r=pcbnew.PCB_SHAPE(f,pcbnew.SHAPE_T_RECT); m=pcbnew.FromMM; r.SetStart(pcbnew.VECTOR2I(m(-6.85),m(-11.35))); r.SetEnd(pcbnew.VECTOR2I(m(6.85),m(5.85))); r.SetLayer(pcbnew.F_CrtYd); r.SetWidth(m(.05)); f.Add(r)
f.SetFPID(pcbnew.LIB_ID("","ESP32-C3-MINI-1")); f.SetValue("ESP32-C3-MINI-1"); f.SetLibDescription("ESP32-C3-MINI-1, 13.2 x 16.6 mm. Land pattern per datasheet fig 11-1. Antenna keep-out is drawn on the board."); pcbnew.FootprintSave(L,f)
from spec import SNAPS,SC
t=['(footprint "GauzeSnaps_8_keyed" (version 20241229) (generator "dresscheck") (layer "F.Cu") (descr "Eight 7 mm snap sockets on the underside, soldered through a centre hole") (attr through_hole)',' (property "Reference" "REF**" (at 0 -12 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',' (property "Value" "GauzeSnaps_8_keyed" (at 0 12 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
for n,(X,Y,_) in SNAPS.items():
    x,y=round(X-SC[0],3),round(Y-SC[1],3)
    t+=[f' (pad "{n}" thru_hole circle (at {x} {y}) (size 2.6 2.6) (drill 1.6) (layers "*.Cu" "*.Mask"))',f' (pad "{n}" smd circle (at {x} {y}) (size 6.5 6.5) (layers "B.Cu" "B.Mask"))']
    for r,l,w in((3.6,"B.SilkS",.12),(3.7,"B.CrtYd",.05),(1.35,"F.CrtYd",.05)): t.append(f' (fp_circle (center {x} {y}) (end {round(x+r,3)} {y}) (stroke (width {w}) (type solid)) (fill none) (layer "{l}"))')
open(L+"/GauzeSnaps_8_keyed.kicad_mod","w").write("\n".join(t)+"\n)\n")
