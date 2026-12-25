import os,sys,subprocess,math,pcbnew
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(H); F=sys.argv[2] if len(sys.argv)>2 else D+"/dresscheck-v3.kicad_pcb"; W=os.path.dirname(F); mm=pcbnew.FromMM; tm=pcbnew.ToMM
b=pcbnew.LoadBoard(F)
for p in b.FindFootprintByReference('J1').Pads():
    if p.GetNumber()!='SH': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for t in list(b.Tracks()): b.Delete(t)
for z in list(b.Zones()):
    if not z.GetIsRuleArea(): b.Delete(z)
def pour(l,cl=.2):
    z=pcbnew.ZONE(b); z.SetLayer(l); z.SetNetCode(b.FindNet("GND").GetNetCode()); o=z.Outline(); o.NewOutline(); [o.Append(mm(x),mm(y)) for x,y in [(100.4,100.4),(134.6,100.4),(134.6,134.6),(100.4,134.6)]]
    z.SetLocalClearance(mm(cl)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
pour(pcbnew.In1_Cu)
pcbnew.SaveBoard(F,b); b=pcbnew.LoadBoard(F)
assert pcbnew.ExportSpecctraDSN(b,W+"/r.dsn")
t=open(W+"/r.dsn").read().replace("(clearance 120)","(clearance 150)").replace("(clearance 120 ","(clearance 150 "); open(W+"/r.dsn","w").write(t)  # aim for 0.15, check at 0.12
if not os.environ.get("REUSE"):  # REUSE=1 keeps the last autorouter result
    if os.path.exists(W+"/r.ses"): os.remove(W+"/r.ses")
    r=subprocess.run(["/opt/homebrew/bin/java","-jar",os.path.expanduser("~/.kicad-mcp/freerouting.jar"),"-de",W+"/r.dsn","-do",W+"/r.ses","-mp",sys.argv[1] if len(sys.argv)>1 else "60","--gui.enabled=false"],capture_output=True,text=True,timeout=75)
    print([l for l in r.stdout.splitlines() if "unrouted" in l or "completed" in l][-2:])
assert pcbnew.ImportSpecctraSES(b,W+"/r.ses"); pcbnew.SaveBoard(F,b); b=pcbnew.LoadBoard(F)
b.BuildConnectivity(); print("open connections with tracks only:",b.GetConnectivity().GetUnconnectedCount(True))
g=b.FindNet("GND")
for t in b.Tracks():
    if t.Type()==pcbnew.PCB_TRACE_T and t.GetWidth()<mm(.15): t.SetWidth(mm(.15))
sys.path.insert(0,H); from patch import patch; print("signals still open:",patch(b))
for l in (pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.B_Cu): pour(l)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# ground vias: a loose grid everywhere, plus at least one on every patch of pour that has room
def solid(z,p,r):
    s=z.GetFilledPolysList(z.GetLayer())
    return s.Contains(p) and all(s.Contains(pcbnew.VECTOR2I(int(p.x+r*math.cos(a*math.pi/6)),int(p.y+r*math.sin(a*math.pi/6)))) for a in range(12))
Z=[z for z in b.Zones() if not z.GetIsRuleArea()]; n=0
holes=[(p.GetPosition(),p.GetDrillSizeX()/2,0) for p in b.GetPads() if p.GetDrillSizeX()]+[(t.GetPosition(),t.GetDrillValue()/2,t.GetNetCode()==g.GetNetCode()) for t in b.Tracks() if t.Type()==pcbnew.PCB_VIA_T]
smd=[p.GetBoundingBox() for p in b.GetPads() if not p.GetDrillSizeX() and p.IsOnLayer(pcbnew.F_Cu)]
def put(p):
    global n
    v=pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetDrill(mm(.25)); v.SetWidth(mm(.5)); v.SetNetCode(g.GetNetCode()); b.Add(v); holes.append((p,mm(.125),1)); n+=1
c=[]
for i in range(int(34.4/.1)):
    for j in range(int(34.4/.1)):
        p=pcbnew.VECTOR2I(mm(100.3+i*.1),mm(100.3+j*.1))
        if any(abs(p.x-h.x)<r+mm(.4) and math.hypot(p.x-h.x,p.y-h.y)<r+mm(.4) for h,r,_ in holes) or any(q.GetLeft()-mm(.25)<p.x<q.GetRight()+mm(.25) and q.GetTop()-mm(.25)<p.y<q.GetBottom()+mm(.25) for q in smd): continue
        if all(z.GetFilledPolysList(z.GetLayer()).Contains(p) for z in Z) and all(solid(z,p,mm(.26)) for z in Z): c.append(p)
for z in Z:
    if z.GetLayer()==pcbnew.In1_Cu: continue
    s=z.GetFilledPolysList(z.GetLayer())
    for k in range(s.OutlineCount()):
        o=s.Outline(k); q=[p for p in c if o.PointInside(p)]
        if q and not any(o.PointInside(h) for h,r,gnd in holes if gnd):
            free=[p for p in q if all(math.hypot(p.x-h.x,p.y-h.y)>=r+mm(.4) for h,r,_ in holes)]
            if free: put(free[len(free)//2])
for p in c:
    if all(math.hypot(p.x-h.x,p.y-h.y)>mm(2.2) for h,r,gnd in holes if gnd) and all(math.hypot(p.x-h.x,p.y-h.y)>=r+mm(.4) for h,r,_ in holes): put(p)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(F,b); b=pcbnew.LoadBoard(F); b.BuildConnectivity()
print("ground vias",n,"tracks",len(b.Tracks()),"open:",b.GetConnectivity().GetUnconnectedCount(True))
