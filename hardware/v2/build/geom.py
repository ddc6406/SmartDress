import os,sys,json,pcbnew
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); D=os.path.dirname(H)
from spec import P,NEAR,SNAPS
m=pcbnew.ToMM; R="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"; o={}
for ref,p in P.items():
    l,n=p["fp"].split(":"); rot=[]
    for a in ((0,90,180,270) if not p["fixed"] else (p["pcb"][2],)):
        f=pcbnew.FootprintLoad((D+"/" if l=="dresscheck_v3" else R)+l+".pretty",n); f.SetOrientationDegrees(a); f.BuildCourtyardCaches(); b=f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        rot.append(dict(a=a,box=[m(b.GetLeft()),m(b.GetTop()),m(b.GetRight()),m(b.GetBottom())],pads=[[q.GetNumber(),p["pins"][q.GetNumber()],m(q.GetPosition().x),m(q.GetPosition().y)] for q in f.Pads() if q.GetNumber() in p["pins"]]))
    o[ref]=dict(fixed=p["fixed"],pcb=p["pcb"],rot=rot)
ob=[[108.9,100,126.1,105.7]]+[[x-1.35,y-1.35,x+1.35,y+1.35] for x,y,_ in SNAPS.values()]
ob+=[[102.3,122.2,105.5,127.7],[104.8,121.2,106.4,128.8],[106.4,119.9,113.6,130.1],[113.6,121.4,115.1,128.6]]
json.dump(dict(parts=o,near=NEAR,obst=ob),open(H+"/geom.json","w"))
