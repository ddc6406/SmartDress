import os,sys,uuid,math,pcbnew
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); D=os.path.dirname(H)
from spec import P,DNP
NS=uuid.UUID("6f1d2c1e-0000-4000-8000-000000000003"); U=lambda s:str(uuid.uuid5(NS,s))
R="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"; mm=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x),mm(y))
F=D+"/dresscheck-v3.kicad_pcb"
pro=open(D+"/dresscheck-v3.kicad_pro").read()
if os.path.exists(F): os.remove(F)
b=pcbnew.NewBoard(F); b.SetCopperLayerCount(4); b.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER)
nets={}
for n in sorted({n for p in P.values() for n in p["pins"].values()}): nets[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(nets[n])
import xml.etree.ElementTree as ET,subprocess
nc={}
subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli","sch","export","netlist","--format","kicadxml","-o",H+"/net.xml",D+"/dresscheck-v3.kicad_sch"],capture_output=True)
for n in ET.parse(H+"/net.xml").iter("net"):
    if n.get("name").startswith("unconnected"):
        for q in n.iter("node"): nc[(q.get("ref"),q.get("pin"))]=n.get("name").replace("/","{slash}")
ds={c.get("ref"):(c.findtext("datasheet") or "") for c in ET.parse(H+"/net.xml").iter("comp")}
for ref,p in P.items():
    l,n=p["fp"].split(":"); path=(D+"/" if l=="dresscheck_v3" else R)+l+".pretty"
    f=pcbnew.FootprintLoad(path,n); assert f,p["fp"]
    f.SetFPID(pcbnew.LIB_ID(l,n)); f.SetReference(ref); f.SetExcludedFromBOM(ref[:2]=="TP"); f.SetDNP(ref in DNP); f.SetValue(p["val"]); f.SetPath(pcbnew.KIID_PATH("/"+U(ref)))
    b.Add(f); x,y,r,s=p["pcb"]; f.SetPosition(V(x,y))
    if s=="B": f.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(r); f.Value().SetVisible(False); f.SetField("Datasheet",ds.get(ref,"")); f.GetField("Datasheet").SetVisible(False); f.GetField("Datasheet").SetLayer(pcbnew.F_Fab if s=="F" else pcbnew.B_Fab)
    t=f.Reference(); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12)); t.SetVisible(False)
    for pad in f.Pads():
        k=pad.GetNumber()
        if k in p["pins"]: pad.SetNet(nets[p["pins"][k]])
        elif (ref,k) in nc:
            z=nc[(ref,k)]
            if z not in nets: nets[z]=pcbnew.NETINFO_ITEM(b,z); b.Add(nets[z])
            pad.SetNet(nets[z])
def seg(x1,y1,x2,y2,layer=pcbnew.Edge_Cuts,w=.1):
    g=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); g.SetStart(V(x1,y1)); g.SetEnd(V(x2,y2)); g.SetLayer(layer); g.SetWidth(mm(w)); b.Add(g)
pts=[(100,100),(135,100),(135,135),(100,135)]
n=len(pts); cut=[]
for i in range(n):
    (ax,ay),(x,y),(cx,cy)=pts[i-1],pts[i],pts[(i+1)%n]; r=3
    u=lambda px,py:((px-x)/math.hypot(px-x,py-y),(py-y)/math.hypot(px-x,py-y)); a=u(ax,ay); c=u(cx,cy)
    s=(x+a[0]*r,y+a[1]*r); e=(x+c[0]*r,y+c[1]*r); o=(x+(a[0]+c[0])*r,y+(a[1]+c[1])*r); k=r/math.sqrt(2)
    m=(o[0]-(a[0]+c[0])*k,o[1]-(a[1]+c[1])*k); cut.append((s,m,e))
for i in range(n):
    s,m,e=cut[i]; g=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_ARC); g.SetArcGeometry(V(*s),V(*m),V(*e)); g.SetLayer(pcbnew.Edge_Cuts); g.SetWidth(mm(.1)); b.Add(g)
    q=cut[(i+1)%n][0]; seg(*e,*q)
def rule(poly,layers,name,vias=True,tracks=False,pour=True):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName(name); z.SetDoNotAllowVias(vias); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowZoneFills(pour); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls=pcbnew.LSET(); [ls.AddLayer(l) for l in layers]; z.SetLayerSet(ls); o=z.Outline(); o.NewOutline(); [o.Append(mm(x),mm(y)) for x,y in poly]; b.Add(z)
AL=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
rule([(108.9,99.5),(126.1,99.5),(126.1,105.5),(108.9,105.5)],AL,"ANTENNA no copper",True,True,True)
def text(t,x,y,layer,s=1.,mir=False):
    q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x,y)); q.SetLayer(layer); q.SetTextSize(pcbnew.VECTOR2I(mm(s),mm(s))); q.SetTextThickness(mm(s*.15)); q.SetMirrored(mir); b.Add(q)
text("+",105.3,102.6,pcbnew.F_SilkS,1.2); text("-",132.4,122.4,pcbnew.F_SilkS,1.2)
pcbnew.SaveBoard(F,b); open(D+"/dresscheck-v3.kicad_pro","w").write(pro); print("placed",len(P))
