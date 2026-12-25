"""Join signal connections the autorouter left open: a small maze router on a 0.05 mm grid that only uses free space."""
import math,heapq,collections,pcbnew
mm=pcbnew.FromMM; V=pcbnew.VECTOR2I; LY=[pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; ST=.05
def patch(b,clr=.13,w=.15):
    g=b.FindNet("GND").GetNetCode(); left=[]
    for code in sorted({p.GetNetCode() for p in b.GetPads() if p.GetNetCode()>0 and p.GetNetCode()!=g}):
        for _ in range(6):
            it=[x for x in list(b.GetPads())+list(b.Tracks()) if x.GetNetCode()==code]
            par=list(range(len(it)))
            def f(i):
                while par[i]!=i: i=par[i]
                return i
            for i in range(len(it)):
                for j in range(i):
                    if f(i)!=f(j) and any(it[i].IsOnLayer(l) and it[j].IsOnLayer(l) and it[i].GetEffectiveShape(l).Collide(it[j].GetEffectiveShape(l),0) for l in LY): par[f(i)]=f(j)
            gr=collections.defaultdict(list); [gr[f(i)].append(x) for i,x in enumerate(it)]; gr={k:v for k,v in gr.items() if any(x.Type()==pcbnew.PCB_PAD_T for x in v)}
            if len(gr)<2: break
            src=min(gr.values(),key=len); dst=[x for v in gr.values() if v is not src for x in v]
            if not join(b,code,src,dst,clr,w): left.append(b.FindNet(code).GetNetname()); break
            print("patched",b.FindNet(code).GetNetname())
    return left
def join(b,code,src,dst,clr,w):
    H=collections.defaultdict(list)
    def add(l,x,sh,ho=None):
        q=x.GetBoundingBox(); 
        for i in range(int((pcbnew.ToMM(q.GetLeft())-1)),int(pcbnew.ToMM(q.GetRight())+1)+1):
            for j in range(int((pcbnew.ToMM(q.GetTop())-1)),int(pcbnew.ToMM(q.GetBottom())+1)+1): H[(l,i,j)].append(sh)
    holes=[(p.GetPosition(),p.GetDrillSizeX()/2,p.GetDrillSizeY()/2) for p in b.GetPads() if p.GetDrillSizeX()]+[(t.GetPosition(),t.GetDrillValue()/2,t.GetDrillValue()/2) for t in b.Tracks() if t.Type()==pcbnew.PCB_VIA_T]
    for x in list(b.GetPads())+list(b.Tracks()):
        if x.GetNetCode()!=code:
            for l in LY:
                if x.IsOnLayer(l): add(l,x,x.GetEffectiveShape(l))
    cache={}
    def P(n): return V(mm(100+n[1]*ST),mm(100+n[2]*ST))
    def ok(n,r,l):
        k=(n[1],n[2],l,r)
        if k in cache: return cache[k]
        x,y=100+n[1]*ST,100+n[2]*ST; e=.3+r
        v=100+e<x<135-e and 100+e<y<135-e and not (108.9-r<x<126.1+r and y<105.5+r)
        if v:
            c=pcbnew.SHAPE_CIRCLE(V(mm(x),mm(y)),mm(r)); v=not any(s.Collide(c,mm(clr)) for s in H[(LY[l],int(x),int(y))])
        if v: # stay off plated and bare holes
            v=all(math.hypot(pcbnew.ToMM(h.x)-x,pcbnew.ToMM(h.y)-y)>pcbnew.ToMM(max(a,q))+r+.2 for h,a,q in holes if abs(h.x-mm(x))<mm(2.5) and abs(h.y-mm(y))<mm(2.5)) or any(t.HitTest(V(mm(x),mm(y))) for t in src+dst if t.Type()==pcbnew.PCB_PAD_T and t.GetDrillSizeX())
        cache[k]=v; return v
    def nodes(items):
        o=set()
        for x in items:
            q=x.GetBoundingBox()
            for li,l in enumerate(LY):
                if not x.IsOnLayer(l): continue
                s=x.GetEffectiveShape(l)
                for i in range(int((pcbnew.ToMM(q.GetLeft())-100)/ST),int((pcbnew.ToMM(q.GetRight())-100)/ST)+2):
                    for j in range(int((pcbnew.ToMM(q.GetTop())-100)/ST),int((pcbnew.ToMM(q.GetBottom())-100)/ST)+2):
                        if s.Collide(V(mm(100+i*ST),mm(100+j*ST)),0): o.add((li,i,j))
        return o
    A,B=nodes(src),nodes(dst); bx=[min(n[1] for n in B),max(n[1] for n in B),min(n[2] for n in B),max(n[2] for n in B)]
    h=lambda n: math.hypot(max(bx[0]-n[1],0,n[1]-bx[1]),max(bx[2]-n[2],0,n[2]-bx[3]))
    G={n:0 for n in A}; pr={}; Q=[(h(n),n) for n in A]; heapq.heapify(Q); done=set(); end=None
    while Q and len(done)<400000:
        _,n=heapq.heappop(Q)
        if n in done: continue
        done.add(n)
        if n in B: end=n; break
        nb=[((n[0],n[1]+i,n[2]+j),math.hypot(i,j)) for i in(-1,0,1) for j in(-1,0,1) if i or j]
        if all(ok(n,.25,l) for l in range(3)): nb+=[((l,n[1],n[2]),14) for l in range(3) if l!=n[0]]
        for m,c in nb:
            if m in done or not (ok(m,w/2,m[0]) or m in B): continue
            d=G[n]+c
            if d<G.get(m,1e9): G[m]=d; pr[m]=n; heapq.heappush(Q,(d+h(m),m))
    if not end: return False
    path=[end]
    while path[-1] in pr: path.append(pr[path[-1]])
    path.reverse(); i=0
    while i<len(path)-1:
        a=path[i]; j=i+1
        if path[j][0]!=a[0]:
            v=pcbnew.PCB_VIA(b); v.SetPosition(P(a)); v.SetDrill(mm(.25)); v.SetWidth(mm(.5)); v.SetNetCode(code); b.Add(v); i=j; continue
        d=(path[j][1]-a[1],path[j][2]-a[2])
        while j+1<len(path) and path[j+1][0]==a[0] and (path[j+1][1]-path[j][1],path[j+1][2]-path[j][2])==d: j+=1
        t=pcbnew.PCB_TRACK(b); t.SetStart(P(a)); t.SetEnd(P(path[j])); t.SetWidth(mm(w)); t.SetLayer(LY[a[0]]); t.SetNetCode(code); b.Add(t); i=j
    return True
