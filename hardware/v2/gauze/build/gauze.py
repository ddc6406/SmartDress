"""DressCheck v3 gauze. mm, seen from the outside (away from skin), x right, y down, origin = pad centre = board centre.
Snap positions are read from the v3 board, so the two cannot drift apart."""
import os,sys,math,json,pcbnew
sys.path.insert(0,__import__("os").path.expanduser("~/Library/Python/3.9/lib/python/site-packages")); import fitz
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.dirname(H); mm=pcbnew.ToMM
b=pcbnew.LoadBoard(os.path.join(os.path.dirname(G),"dresscheck-v3.kicad_pcb")); bb=b.GetBoardEdgesBoundingBox(); OX,OY=mm(bb.GetCenter().x),mm(bb.GetCenter().y)
SN={}
for p in b.FindFootprintByReference("J4").Pads():
    if p.GetDrillSizeX(): SN[int(p.GetNumber())]=((round(mm(p.GetPosition().x)-OX,2),round(mm(p.GetPosition().y)-OY,2)),{"S_EXC":"EXC","S_CENTER":"M_CENTER","S_EDGE":"M_EDGE"}.get(p.GetNetname(),p.GetNetname()))  # S_ = the snap side of a series capacitor
sp={n:xy for xy,n in SN.values()}
def rr(x0,y0,x1,y1,r,n=8):
    o=[]
    for cx,cy,a in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)): o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return o+[o[0]]
def circ(c,r,n=24): return [(c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n)) for i in range(n+1)]
sq=lambda r:[(-r,-r),(r,-r),(r,r),(-r,r),(-r,-r)]
# moisture thread on the electrode sheet
T=[("EXC",[(-5,-10),(18.5,-10)]),("M_CENTER",[(-2.5,9),(7.5,9)])]
for i in range(7): x=-5+2.5*i; T.append(("EXC",[(x,-10),(x,7)]) if i%2==0 else ("M_CENTER",[(x,-8),(x,9)]))
T+=[("EXC",sq(18.5)),("M_EDGE",sq(21.5))]
# pH strips: x0,y0,x1,y1 of the strip, and of the part left bare
PH={"PH_WE":((-12,-14.5,-8,-5.5),(-12,-11.5,-8,-5.5)),"PH_REF":((-12,-2.5,-8,6.5),(-12,-2.5,-8,3.5))}
RI={"EXC":(17,-10),"M_CENTER":(7.5,9),"M_EDGE":(15,21.5),"PH_WE":(-10,-13.2),"PH_REF":(-10,5.2),"THERM":(-9,14),"SKIN":(-33,33)}; SK=(-34,34)
DK=[(n,[sp[n],RI[n]]) for n in("EXC","M_CENTER","M_EDGE")]
WR=[("PH_WE",[sp["PH_WE"],RI["PH_WE"]]),("PH_REF",[sp["PH_REF"],RI["PH_REF"]]),("T_WOUND",[sp["T_WOUND"],(-8.3,13.4)]),("GND",[sp["GND"],(-9.6,14.2)]),
    ("GND",[sp["GND"],(-17.5,18.5),(-33.5,32.1)]),("T_SKIN",[sp["T_SKIN"],(-7,20),(-16,22),(-32.3,33.9)])]
TWO=("THERM","SKIN")  # two wires share these holes
COV=(-38.5,24.5,-14.5,38.5)  # film strip over the skin-sensor wires, against the patch edge
sheet=[rr(-24,-24,24,24,2),circ(RI["THERM"],1.5)]
L=[("Dock patch","1-dock-patch",1,(.95,.75,.45),"1 mm TPU sheet or firm iron-on fabric",[rr(-24,-24,24,24,3)]+[circ(c,1) for c,_ in SN.values()],"Holds the eight snap studs, wires underneath."),
 ("Clear film","2-clear-film",.1,(.55,.8,.95),"Transparent film dressing, adhesive side down",[rr(-40,-40,40,40,6)]+[circ(c,1 if n in TWO else .75) for n,c in RI.items()],"Seals everything. Seven small holes (two are bigger), all sealed."),
 ("Electrode sheet","3-electrode-sheet",.3,(.93,.93,.88),"Thin nonwoven or one ply of gauze",sheet,"Moisture thread and the two pH strips."),
 ("pH strips","4-pH-strips",.2,(.3,.3,.33),"Sensing strip + Ag/AgCl strip",[rr(*v[0],.4) for v in PH.values()],"4 x 9 mm each. See the build guide."),
 ("Absorbent pad","5-absorbent-pad",4,(1,1,1),"Gauze or foam, about 4 mm",[rr(-25,-25,25,25,3),rr(-10,13,-8,15,.6)],"The slot carries the wound sensor wires."),
 ("Contact layer","6-contact-layer",.1,(.85,.93,.98),"Non-stick perforated film",[rr(-25,-25,25,25,3)],"Touches the wound. Wound sensor sits on top, at the centre.")]
CV=("Cover strip","7-cover-strip",.1,(.55,.8,.95),"Same film as layer 2, adhesive side down",[rr(*COV,3)],"Covers the two skin sensor wires.")
# ---------- checks
ok=True
def chk(n,c,x=""):
    global ok; ok&=bool(c); print("PASS" if c else "FAIL",n,x)
def sd(a,b2,c,d):
    def pt(p,u,v):
        dx,dy=v[0]-u[0],v[1]-u[1]; l=dx*dx+dy*dy; t=0 if l==0 else max(0,min(1,((p[0]-u[0])*dx+(p[1]-u[1])*dy)/l)); return math.hypot(p[0]-u[0]-t*dx,p[1]-u[1]-t*dy)
    cr=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if cr(a,b2,c)*cr(a,b2,d)<0 and cr(c,d,a)*cr(c,d,b2)<0: return 0
    return min(pt(a,c,d),pt(b2,c,d),pt(c,a,b2),pt(d,a,b2))
segs=lambda pl:list(zip(pl,pl[1:])); box=lambda r:[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3]),(r[0],r[1])]
def gap(A,B): return min((round(sd(*s,*t),2),n,m) for n,p in A for m,q in B if n!=m for s in segs(p) for t in segs(q))
PS=[(n,box(v[0])) for n,v in PH.items()]
g=gap(T,T); chk("moisture threads at least 2 mm apart",g[0]>=1.99,g)
g=gap(T,PS); chk("moisture threads at least 2 mm from the pH strips",g[0]>=2,g)
g=gap(PS,PS); chk("pH strips at least 2 mm apart",g[0]>=2,g)
g=gap(DK+WR,DK+WR); chk("dock leads never cross or come within 1.5 mm",g[0]>=1.5,g)
g=min((round(sd(*s,c,c),2),n,m) for n,p in DK+WR for s in segs(p) for c,m in SN.values() if m!=n); chk("dock leads clear of other snaps (3.5 mm metal)",g[0]>=4,g)
for n in("EXC","M_CENTER","M_EDGE"): chk(n+" hole sits on its own thread",min(sd(*s,RI[n],RI[n]) for m,p in T if m==n for s in segs(p))<.1)
for n,(s_,a_) in PH.items(): x,y=RI[n]; chk(n+" hole sits on the sealed end of its own strip",s_[0]<x<s_[2] and s_[1]<y<s_[3] and not a_[1]-.8<y<a_[3]+.8)
g=min((round(sd(*s,c,c),2),n,m) for n,c in RI.items() if n!="SKIN" for m,p in T+PS if m!=n for s in segs(p)); chk("every hole at least 2 mm from other conductors",g[0]>=2,g)
hs=list(RI.items()); g=min((round(math.dist(c,d),2),n,m) for i,(n,c) in enumerate(hs) for m,d in hs[:i]); chk("film holes at least 5 mm apart",g[0]>=5,g)
g=min((round(math.dist(c,d),2),n,m) for n,c in RI.items() for d,m in SN.values()); chk("film holes not under a snap",g[0]>=3.9,g)
chk("board (35 mm) sits inside the dock patch",mm(bb.GetWidth())<48)
chk("skin sensor on the sticky border, clear of the pad",math.dist(SK,(-25,25))>10 and max(map(abs,SK))<38,f"{math.dist(SK,(0,0)):.0f} mm from wound centre")
out=[(a[0]+(c[0]-a[0])*i/200,a[1]+(c[1]-a[1])*i/200) for n,p in WR for a,c in segs(p) for i in range(201)]
out=[p for p in out if max(map(abs,p))>24.6]
chk("cover strip covers the outside wires with 2 mm to spare",out and all(COV[0]+2<x<COV[2]-2 and y<COV[3]-2 for x,y in out) and COV[1]-24<=.5)
chk("cover strip covers the skin hole and stays on the film",COV[0]+3<RI["SKIN"][0]<COV[2]-3 and COV[1]+3<RI["SKIN"][1]<COV[3]-3 and all(max(map(abs,p))<39 for p in CV[5][0]))
if not ok: print("FAILURES"); sys.exit(1)
# ---------- cut files
def dxf(path,pls):
    o=["0","SECTION","2","ENTITIES"]
    for pl in pls:
        for (x1,y1),(x2,y2) in segs(pl): o+=["0","LINE","8","CUT","10",f"{x1:.3f}","20",f"{-y1:.3f}","30","0","11",f"{x2:.3f}","21",f"{-y2:.3f}","31","0"]
    open(path,"w").write("\n".join(o+["0","ENDSEC","0","EOF"])+"\n")
COL={"EXC":"#d62728","M_CENTER":"#1f77b4","M_EDGE":"#2ca02c","T_WOUND":"#ff7f0e","GND":"#333333","T_SKIN":"#b8860b","PH_WE":"#9467bd","PH_REF":"#17a2b8"}
EX={"1-dock-patch":DK+WR,"3-electrode-sheet":T}
def svg(path,outl,lines=()):
    a=[q for pl in outl+[p for _,p in lines] for q in pl]; xs=[q[0] for q in a]; ys=[q[1] for q in a]; m=2; w,h=max(xs)-min(xs)+2*m,max(ys)-min(ys)+2*m; d=lambda pl:"M"+" L".join(f"{x:.3f},{y:.3f}" for x,y in pl)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="{min(xs)-m:.2f} {min(ys)-m:.2f} {w:.2f} {h:.2f}">\n<g id="cut" fill="none" stroke="#000" stroke-width="0.1">'+"".join(f'<path d="{d(p)}"/>' for p in outl)+"</g>\n"
    if lines: s+='<g id="stitch-or-wire-do-not-cut" fill="none" stroke-width="0.5">'+"".join(f'<path d="{d(p)}" stroke="{COL[n]}"/>' for n,p in lines)+"</g>\n"
    open(path,"w").write(s+"</svg>\n")
for n,fn,t,c,m,o,_ in L+[CV]: dxf(f"{G}/cut-files/{fn}.dxf",o); svg(f"{G}/cut-files/{fn}.svg",o,EX.get(fn,()))
json.dump(dict(snaps={v[1]:v[0] for v in SN.values()},film_holes=RI,pH_strips={k:dict(strip=v[0],bare=v[1]) for k,v in PH.items()},skin_sensor=SK,threads=T,dock_leads=DK+WR),open(H+"/positions.json","w"),indent=1)
# ---------- print sheets
K=72/25.4; doc=fitz.open(); hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5))
def poly(pg,pl,T_,**k): sh=pg.new_shape(); sh.draw_polyline([fitz.Point(*T_(p)) for p in pl]); sh.finish(**{'closePath':False,**k}); sh.commit()
def txt(pg,x,y,s,z=9,c=(0,0,0),bold=False): pg.insert_text((x,y),s,fontsize=z,color=c,fontname="hebo" if bold else "helv")
def page(items,title):
    pg=doc.new_page(width=612,height=792); txt(pg,40,40,title,15,bold=True); txt(pg,40,56,"Print at 100% / actual size. Seen from the outside, away from skin. Black = cut. Colour = thread or wire, do not cut.",8.5)
    pg.draw_line((40,68),(40+50*K,68),width=1); [pg.draw_line((40+i*50*K,64),(40+i*50*K,72),width=1) for i in(0,1)]; txt(pg,48+50*K,71,"must measure 50 mm",8.5)
    for (n,fn,t,c,m,o,note),cx,cy in items:
        tf=lambda p:(cx+p[0]*K,cy+p[1]*K); [poly(pg,p,tf,color=(0,0,0),width=.7,closePath=True) for p in o]
        for net,p in EX.get(fn,()): poly(pg,p,tf,color=hx(COL[net]),width=1.3,dashes="[4 2] 0" if (net,p) in WR else None)
        if fn[0]=="3": [poly(pg,box(v[0]),tf,color=hx(COL[k]),width=1,dashes="[2 2] 0") for k,v in PH.items()]
        ex=[q for _,p in EX.get(fn,()) for q in p]+[q for p in o for q in p]; yb=cy+max(q[1] for q in ex)*K+13; x0=cx+min(q[0] for q in o[0])*K
        txt(pg,x0,yb,f"{fn[0]}. {n}",10,bold=True); txt(pg,x0,yb+11,m,8); txt(pg,x0,yb+21,note,8)
I={x[1][0]:x for x in L+[CV]}
page([(I["2"],306,205),(I["1"],200,455),(I["3"],440,455),(I["4"],200,650)],"DressCheck v3 gauze: cut sheet 1 of 2")
page([(I["5"],170,180),(I["6"],430,180),(I["7"],200,330)],"DressCheck v3 gauze: cut sheet 2 of 2")
def legend(pg,x,y,ns):
    for i,(n,t) in enumerate(ns): pg.draw_line((x,y+i*16-3),(x+22,y+i*16-3),color=hx(COL[n]),width=2.4); txt(pg,x+30,y+i*16,t,10)
pg=doc.new_page(width=612,height=792); txt(pg,40,40,"Stitch and wiring guide (enlarged, not a cutting template)",15,bold=True); Z=6.3
def big(cx,cy,fn):
    tf=lambda p:(cx+p[0]*Z,cy+p[1]*Z); [poly(pg,p,tf,color=(.45,.45,.45),width=1,closePath=True) for p in I[fn[0]][5]]
    for net,p in EX[fn]:
        q=[r for r in p if abs(r[0])<=24 and abs(r[1])<=24]
        if len(q)<len(p): (ax,ay),(ex,ey)=q[-1],p[len(q)]; k=min((25.5-abs(ax))/abs(ex-ax),(25.5-abs(ay))/abs(ey-ay)); q=q+[(ax+k*(ex-ax),ay+k*(ey-ay))]
        poly(pg,q,tf,color=hx(COL[net]),width=2.2,dashes="[6 3] 0" if (net,p) in WR else None)
    return tf
tf=big(200,210,"3-electrode-sheet")
for k,(s_,a_) in PH.items():
    poly(pg,box(s_),tf,color=hx(COL[k]),fill=(.8,.8,.8),width=1.5,closePath=True); poly(pg,box(a_),tf,color=hx(COL[k]),fill=hx(COL[k]),fill_opacity=.45,width=1,closePath=True)
for n in RI:
    if n not in("SKIN","THERM"): pg.draw_circle(tf(RI[n]),4,color=hx(COL[n]),fill=(1,1,1),width=2)
txt(pg,49,375,"3. Electrode sheet",11,bold=True)
legend(pg,375,85,[("EXC","Moisture pulse (thread)"),("M_CENTER","Centre moisture (thread)"),("M_EDGE","Edge moisture (thread)"),("PH_WE","pH sensing strip"),("PH_REF","pH reference strip (Ag/AgCl)")])
for i,s in enumerate(["White circles: lead arrives from above.","Grey end of each strip: seal with silicone.","Coloured end: leave bare, facing the pad."]): txt(pg,375,185+i*14,s,10)
txt(pg,375,240,"Different colours must never touch.",10,bold=True)
tf=big(200,560,"1-dock-patch")
for i,(c,n) in SN.items(): pg.draw_circle(tf(c),3.5*Z,color=(.3,.3,.3),width=1); txt(pg,tf(c)[0]-3,tf(c)[1]+4,str(i),11,bold=True)
txt(pg,49,735,"1. Dock patch",11,bold=True)
legend(pg,375,430,[("EXC","Snap 2: thread"),("M_CENTER","Snap 3: thread"),("M_EDGE","Snap 4: thread"),("PH_WE","Snap 7: wire to pH sensing strip"),("PH_REF","Snap 8: wire to pH reference"),("T_WOUND","Snap 5: wire to wound sensor"),("T_SKIN","Snap 6: wire to skin sensor"),("GND","Snap 1: wires to both sensors")])
txt(pg,375,570,"Solid = conductive thread.",10); txt(pg,375,584,"Dashed = insulated wire.",10); txt(pg,375,612,"Two wires leave at the bottom left",10); txt(pg,375,626,"for the skin sensor. Cover them",10); txt(pg,375,640,"with the cover strip (part 7).",10)
doc.save(G+"/print-and-stitch.pdf")
# ---------- exploded view
ev=fitz.open(); pg=ev.new_page(width=1500,height=1400); pg.draw_rect(pg.rect,color=None,fill=(.97,.97,.98)); q=6.2
pr=lambda x,y,z:fitz.Point(560+(x-y*.62)*q*.86,(x*.26+y*.44)*q-z*q)
def slab(o,z,t,c,op=1,lines=()):
    N=int(max(2,t*3))
    for i in range(N+1):
        zz=z+t*i/N; top=i==N; sh=pg.new_shape(); [sh.draw_polyline([pr(x,y,zz) for x,y in p]) for p in o]; k=c if top else tuple(v*.72 for v in c)
        sh.finish(color=(.3,.3,.3) if top else k,fill=k,width=1 if top else .5,even_odd=True,fill_opacity=op,stroke_opacity=1 if top else op,closePath=True); sh.commit()
    for n,p in lines: sh=pg.new_shape(); sh.draw_polyline([pr(x,y,z+t) for x,y in p]); sh.finish(color=hx(COL[n]),width=3.2,closePath=False); sh.commit()
def lab(z,n,m): y=pr(40,-20,z).y; pg.draw_line((940,y),(990,y),color=(.5,.5,.5),width=1); txt(pg,1000,y+2,n,21,bold=True); txt(pg,1000,y+23,m,15,(.35,.35,.35))
for (n,fn,t,c,m,o,_),z in zip(reversed(L),[-198,-172,-151,-137,-113,-82]):
    if fn[0]=="4":
        for k,v in PH.items(): slab([rr(*v[0],.4)],z,t,hx(COL[k]))
    else: slab(o,z,t,c,.55 if fn[0]=="2" else 1,EX.get(fn,()) if fn[0]!="1" else [w for w in DK+WR if abs(w[1][-1][0])<24])
    if fn[0]=="6":
        pg.draw_circle(pr(0,0,z+1.5),9,color=(.6,.2,0),fill=(1,.5,.05)); pg.draw_circle(pr(*SK,z+1.5),9,color=(.4,.3,0),fill=(.8,.6,.1)); txt(pg,pr(*SK,z).x-60,pr(*SK,z).y+28,"skin sensor (under film)",14)
    if fn[0]=="1": [slab([circ(cc,3.5)],z+t,1.2,(.8,.8,.83)) for cc,_n in SN.values()]
    lab(z,n+(" + wound sensor" if fn[0]=="6" else ""),m)
zb=-50; slab([rr(-17.5,-17.5,17.5,17.5,3)],zb,1.6,(.12,.36,.26)); B=lambda x0,y0,x1,y1,h,c:slab([box((x0,y0,x1,y1))],zb+1.6,h,c)
B(-6.6,-17.5,6.6,-.9,2.4,(.72,.72,.74)); slab([circ((-7.5,7.5),5)],zb+1.6,2.7,(.8,.8,.83)); B(.7,10.6,9.7,18.2,3.2,(.8,.8,.82)); slab([circ((0,4.5),12.25,48)],zb+18,5,(.86,.86,.88)); lab(zb+16,"LIR2450 coin cell","rechargeable, sits in the case lid"); lab(zb,"DressCheck v3 board","35 x 35 mm, snaps on")
txt(pg,60,60,"DressCheck v3 gauze: exploded view",30,bold=True); txt(pg,60,90,"Everything below the board is thrown away with each change",18,(.35,.35,.35)); pg.get_pixmap().save(G+"/exploded-view.png")
if len(sys.argv)>1: [doc[i].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(f"{sys.argv[1]}/g{i}.png") for i in range(3)]
print("ALL PASS" if ok else "FAILURES")
