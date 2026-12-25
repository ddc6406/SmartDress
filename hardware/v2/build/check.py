"""Independent checks. Reads only the finished board file."""
import os,sys,math,collections,pcbnew
F=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"dresscheck-v3.kicad_pcb"); b=pcbnew.LoadBoard(F); mm=pcbnew.ToMM; ok=True
CU=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
def T(n,c,x=""):
    global ok; ok&=bool(c); print("PASS" if c else "FAIL",n,x)
fp=b.FindFootprintByReference
def net(r,p): return {q.GetNetname() for q in fp(r).Pads() if q.GetNumber()==str(p)}
def is_(*a): return all(net(r,p)=={n} for r,p,n in a)
bb=b.GetBoardEdgesBoundingBox(); T("35 x 35 mm",abs(mm(bb.GetWidth())-35)<.15 and abs(mm(bb.GetHeight())-35)<.15)
b.BuildConnectivity(); T("no open connections",b.GetConnectivity().GetUnconnectedCount(True)==0)
bad=[]
for code in {p.GetNetCode() for p in b.GetPads() if p.GetNetCode()>0}:
    n=[]; gnd=b.FindNet(code).GetNetname()=="GND"
    for i,x in enumerate(list(b.GetPads())+list(b.Tracks())):
        if x.GetNetCode()==code:
            thru=x.Type()==pcbnew.PCB_VIA_T or (x.Type()==pcbnew.PCB_PAD_T and x.GetDrillSizeX()>0)
            for l in CU:
                if x.IsOnLayer(l): n.append((l,x.GetEffectiveShape(l),i,thru,x.GetParentFootprint().GetReference()+"."+x.GetNumber() if x.Type()==pcbnew.PCB_PAD_T else None))
    if gnd:
        for z in b.Zones():
            if not z.GetIsRuleArea():
                s=z.GetFilledPolysList(z.GetLayer())
                for k in range(s.OutlineCount()): q=pcbnew.SHAPE_POLY_SET(); q.AddOutline(s.Outline(k)); [q.AddHole(s.Hole(k,h)) for h in range(s.HoleCount(k))]; n.append((z.GetLayer(),q,("z",z.GetLayer(),k),False,None))
    par=list(range(len(n)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for i in range(len(n)):
        for j in range(i):
            if f(i)!=f(j) and ((n[i][2]==n[j][2] and n[i][3]) or (n[i][0]==n[j][0] and n[i][1].Collide(n[j][1],0))): par[f(i)]=f(j)
    g=collections.defaultdict(set)
    for i,q in enumerate(n):
        if q[4]: g[f(i)].add(q[4])
    if len(g)>1: bad.append((b.FindNet(code).GetNetname(),[sorted(x)[:4] for x in g.values()]))
T("every net is one piece (own trace-through; only ground uses pour)",not bad,bad[:3])
T("processor power, enable, USB",is_(("U3",3,"+3V3"),("U3",8,"EN_MCU"),("U3",26,"USB_DM"),("U3",27,"USB_DP"),("U3",49,"GND")))
T("boot pins pulled up",is_(("R20",2,"RED_N"),("U3",5,"RED_N"),("R19",2,"GRN_N"),("U3",22,"GRN_N"),("R18",2,"BTN"),("U3",23,"BTN"),("R20",1,"+3V3"),("R19",1,"+3V3"),("R18",1,"+3V3")))
T("charger can only run when the processor turns Q5 on",is_(("U1",5,"PROG"),("R3",1,"PROG"),("R3",2,"PROG_SW"),("Q5",3,"PROG_SW"),("Q5",2,"GND"),("Q5",1,"CHG_EN"),("R29",1,"CHG_EN"),("R29",2,"GND"),("U3",30,"CHG_EN")) and sorted(p.GetParentFootprint().GetReference() for p in b.GetPads() if p.GetNetname()=="PROG")==["R3","U1"])
T("reversed-cell blocker in series with the cell",is_(("Q6",3,"CELL_P"),("Q6",2,"VBAT"),("Q6",1,"CELL_N"),("J2",1,"CELL_P")) and {p.GetParentFootprint().GetReference() for p in b.GetPads() if p.GetNetname()=="CELL_P"}=={"J2","Q6"})
T("cell protection switches back to back",is_(("Q7",2,"CELL_N"),("Q7",3,"FET_D"),("Q8",3,"FET_D"),("Q8",2,"GND"),("U8",6,"CELL_N"),("U8",1,"OD"),("Q7",1,"OD"),("U8",3,"OC"),("Q8",1,"OC")))
on=lambda n: sorted(p.GetParentFootprint().GetReference() for p in b.GetPads() if p.GetNetname()==n)
T("each moisture snap reaches the board only through its own series capacitor",all(net("J4",i)=={sn_} and set(on(sn_))=={c_,"J4"} and on(sn_).count(c_)==1 and net(c_,1)=={n_} and fp(c_).GetValue()=="1u" for i,sn_,c_,n_ in((2,"S_EXC","C24","EXC"),(3,"S_CENTER","C25","M_CENTER"),(4,"S_EDGE","C26","M_EDGE"))))
T("charger resistor R3 is marked not fitted, and nothing else is",[f_.GetReference() for f_ in b.GetFootprints() if f_.IsDNP()]==["R3"])
wet={"S_EXC","S_CENTER","S_EDGE","PH_WE","PH_REF"}; T("wet electrodes never tied straight to ground or power",all(net("J4",i)<=wet for i in(2,3,4,7,8)) and is_(("R10",2,"M_SINK"),("R11",2,"M_SINK"),("U3",31,"M_SINK")))
T("pH amplifier wiring",is_(("U7",3,"PH_IN"),("U7",1,"PH_BUF"),("U7",4,"PH_BUF"),("U5",3,"VMID"),("U5",1,"PH_BIAS"),("U5",4,"PH_BIAS"),("U4",6,"PH_OUT"),("U4",7,"PH_BIAS")))
an=[x.GetNetname() for x in b.Tracks() if 108.9<mm(x.GetPosition().x)<126.1 and mm(x.GetPosition().y)<105.4]; zz=[z for z in b.Zones() if not z.GetIsRuleArea() and any(z.GetFilledPolysList(z.GetLayer()).Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))) for x in range(110,126,2) for y in(101,103,105))]
sn=[1 for p in fp("J4").Pads() if 108.9-3.25<mm(p.GetPosition().x)<126.1+3.25 and mm(p.GetPosition().y)-3.25<105.4]; T("no copper under the antenna",not an and not zz and not sn,an)
j=fp("J1"); T("USB-C opens off the bottom edge",j.GetOrientationDegrees()%360==0 and mm(j.GetPosition().y)+3.7>135)
q=[(mm(p.GetPosition().x)-117.5,mm(p.GetPosition().y)-117.5) for p in fp("J4").Pads() if p.GetNumber() and p.GetDrillSizeX()]
r={"90":lambda x,y:(-y,x),"180":lambda x,y:(-x,-y),"270":lambda x,y:(y,-x)}; m={k:round(max(min(math.hypot(f_(*a)[0]-c,f_(*a)[1]-d) for c,d in q) for a in q),1) for k,f_ in r.items()}; T("snaps cannot all mate turned round (mm off)",min(m.values())>2,m)
d=min(math.hypot(a[0]-c[0],a[1]-c[1]) for i,a in enumerate(q) for c in q[:i]); T("room between 7 mm snaps",d>=9.4,round(d,1))
L=collections.Counter()
for t in b.Tracks():
    if t.Type()==pcbnew.PCB_TRACE_T: L[t.GetNetname()]+=mm(t.GetLength())
print("info pH input track lengths mm:",round(L["PH_WE"],1),round(L["PH_IN"],1)); print("ALL PASS" if ok else "FAILURES"); sys.exit(not ok)
