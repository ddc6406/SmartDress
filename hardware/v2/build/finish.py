"""Tie every stranded ground pad to the ground layer: a short track plus a via, placed only where it clears all other copper."""
import sys,os,math,pcbnew
F=sys.argv[1]; b=pcbnew.LoadBoard(F); mm=pcbnew.FromMM; V=pcbnew.VECTOR2I; g=b.FindNet("GND").GetNetCode(); CU=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
def comps():
    b.BuildConnectivity(); c=b.GetConnectivity(); it=[x for x in list(b.GetPads())+list(b.Tracks())+[z for z in b.Zones() if not z.GetIsRuleArea()] if x.GetNetCode()==g]
    return c
def reach(pad):
    """does this pad reach a plated hole or via, by its tracks, or by the piece of pour it touches?"""
    todo=[pad]; seen={pad.m_Uuid.AsString()}
    while todo:
        x=todo.pop(); pos=[]
        if x.Type()==pcbnew.PCB_VIA_T or (x.Type()==pcbnew.PCB_PAD_T and x.GetDrillSizeX()): return True
        sh=x.GetEffectiveShape(pcbnew.F_Cu) if x.IsOnLayer(pcbnew.F_Cu) else None
        L=pcbnew.F_Cu if sh else x.GetLayer(); sh=sh or x.GetEffectiveShape(L)
        for y in G:
            u=y.m_Uuid.AsString()
            if u not in seen and y.IsOnLayer(L) and sh.Collide(y.GetEffectiveShape(L),0): seen.add(u); todo.append(y)
        for k,o in enumerate(isl.get(L,[])):
            if (L,k) not in seen and sh.Collide(o,0) :
                seen.add((L,k))
                for y in G:
                    u=y.m_Uuid.AsString()
                    if u not in seen and y.IsOnLayer(L) and y.GetEffectiveShape(L).Collide(o,0): seen.add(u); todo.append(y)
    return False
for rnd in range(3):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    G=[x for x in list(b.GetPads())+list(b.Tracks()) if x.GetNetCode()==g]; O=[x for x in list(b.GetPads())+list(b.Tracks()) if x.GetNetCode()!=g]
    isl={}
    for z in b.Zones():
        if not z.GetIsRuleArea():
            s=z.GetFilledPolysList(z.GetLayer()); r=[]
            for k in range(s.OutlineCount()):
                q=pcbnew.SHAPE_POLY_SET(); q.AddOutline(s.Outline(k)); r.append(q)
            isl[z.GetLayer()]=r
    stuck=[p for p in b.GetPads() if p.GetNetCode()==g and not p.GetDrillSizeX() and not reach(p)]
    print("stranded ground pads:",[p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in stuck])
    if not stuck: break
    holes=[(p.GetPosition(),p.GetDrillSizeX()/2) for p in b.GetPads() if p.GetDrillSizeX()]+[(t.GetPosition(),t.GetDrillValue()/2) for t in b.Tracks() if t.Type()==pcbnew.PCB_VIA_T]
    pads=[p for p in b.GetPads() if p.IsOnLayer(pcbnew.F_Cu)]
    for p in stuck:
        c=p.GetPosition(); best=None
        for r10 in range(4,32):
            for a in range(0,360,7):
                v=V(int(c.x+mm(r10/10)*math.cos(math.radians(a))),int(c.y+mm(r10/10)*math.sin(math.radians(a))))
                if not(mm(100.65)<v.x<mm(134.35) and mm(100.65)<v.y<mm(134.35)) or (mm(108.6)<v.x<mm(126.4) and v.y<mm(105.8)): continue
                if any(math.hypot(v.x-h.x,v.y-h.y)<r+mm(.4) for h,r in holes): continue
                disc=pcbnew.SHAPE_CIRCLE(v,mm(.25)); tr=pcbnew.SHAPE_SEGMENT(c,v,mm(.15))
                if any(q.GetEffectiveShape(pcbnew.F_Cu).Collide(disc,mm(.05)) for q in pads): continue
                if any(x.GetEffectiveShape(l).Collide(disc,mm(.13)) for x in O for l in CU if x.IsOnLayer(l)): continue
                if any(x.GetEffectiveShape(pcbnew.F_Cu).Collide(tr,mm(.13)) for x in O if x.IsOnLayer(pcbnew.F_Cu)): continue
                best=v; break
            if best: break
        print(p.GetParentFootprint().GetReference(),"->",best and (round(pcbnew.ToMM(best.x),2),round(pcbnew.ToMM(best.y),2)))
        if best:
            w=pcbnew.PCB_VIA(b); w.SetPosition(best); w.SetDrill(mm(.25)); w.SetWidth(mm(.5)); w.SetNetCode(g); b.Add(w); holes.append((best,mm(.125)))
            t=pcbnew.PCB_TRACK(b); t.SetStart(c); t.SetEnd(best); t.SetWidth(mm(.15)); t.SetLayer(pcbnew.F_Cu); t.SetNetCode(g); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(F,b)
