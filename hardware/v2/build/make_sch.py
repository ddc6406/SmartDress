import re,uuid,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from spec import P,FLAGS,TITLES,DNP
SY="/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"dresscheck-v3.kicad_sch")
NS=uuid.UUID("6f1d2c1e-0000-4000-8000-000000000003"); U=lambda s:str(uuid.uuid5(NS,s))
tok=re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+')
def parse(s):
    st=[[]]
    for t in tok.findall(s):
        if t=="(": st.append([])
        elif t==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0][0]
def dump(x,ind=0):
    if isinstance(x,str): return x
    if all(isinstance(i,str) for i in x): return "("+" ".join(x)+")"
    return "("+" ".join(i if isinstance(i,str) else "\n"+"\t"*(ind+1)+dump(i,ind+1) for i in x)+")"
libs={}
def lib(l):
    if l not in libs: libs[l]={x[1].strip('"'):x for x in parse(open((os.path.dirname(OUT)+"/" if l=="dresscheck_v3" else SY)+l+".kicad_sym").read()) if isinstance(x,list) and x[0]=="symbol"}
    return libs[l]
def flat(l,n):
    s=lib(l)[n]; e=[x for x in s if isinstance(x,list) and x[0]=="extends"]
    if not e: return json.loads(json.dumps(s))
    pn=e[0][1].strip('"'); b=flat(l,pn); mine={x[1]:x for x in s if isinstance(x,list) and x[0]=="property"}
    out=[]
    for x in b:
        if isinstance(x,list) and x[0]=="property" and x[1] in mine: x=mine.pop(x[1])
        elif isinstance(x,list) and x[0]=="symbol": x[1]='"'+n+x[1].strip('"')[len(pn):]+'"'
        out.append(x)
    out[1]='"'+n+'"'
    i=max(k for k,x in enumerate(out) if isinstance(x,list) and x[0]=="property")+1
    return out[:i]+list(mine.values())+out[i:]
cache={}
def sym(q):
    if q not in cache:
        l,n=q.split(":"); s=flat(l,n); s[1]='"'+q+'"'; cache[q]=s
    return cache[q]
def pins(s):
    r=[]
    for x in s:
        if isinstance(x,list):
            if x[0]=="pin":
                g={y[0]:y for y in x if isinstance(y,list)}
                r.append((g["number"][1].strip('"'),float(g["at"][1]),float(g["at"][2]),int(float(g["at"][3])),x[1]))
            elif x[0]=="symbol": r+=pins(x)
    return r
G=1.27; body=[]; root=U("root"); npw=0
f=lambda v:f"{round(v,3):g}"
def eff(sz=1.27,just=None,hide=False): return f'(effects (font (size {sz} {sz})){f" (justify {just})" if just else ""})'
def inst(q,ref,val,fp,x,y,rot=0,texts=None,hide_ref=False,uid=None):
    uid=uid or U(ref); s=sym(q); pr={p[1].strip('"'):p for p in s if isinstance(p,list) and p[0]=="property"}
    out=[f'(symbol (lib_id "{q}") (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if ref[0] in "#H" or ref[:2]=="TP" else "yes"}) (on_board yes) (dnp {"yes" if ref in DNP else "no"}) (uuid "{uid}")']
    vals={"Reference":ref,"Value":val,"Footprint":fp,"Datasheet":pr.get("Datasheet",["","",'"~"'])[2].strip('"')}
    for k,v in vals.items():
        hide=k in("Footprint","Datasheet") or (hide_ref and k=="Reference")
        if texts and k in texts: px,py,j=texts[k]
        else:
            a=[z for z in pr[k] if isinstance(z,list) and z[0]=="at"][0]; px,py=x+float(a[1]),y-float(a[2]); j=None
            e=[z for z in pr[k] if isinstance(z,list) and z[0]=="effects"]
            jj=[z for z in e[0] if isinstance(z,list) and z[0]=="justify"] if e else []
            j=" ".join(jj[0][1:]) if jj else None
        out.append(f'(property "{k}" "{v}" (at {f(px)} {f(py)} {90 if rot in(90,270) else 0}){" (hide yes)" if hide else ""} {eff(1.27,j)})')
    for n,*_ in pins(s): out.append(f'(pin "{n}" (uuid "{U(ref+"p"+n)}"))')
    out.append(f'(instances (project "dresscheck-v3" (path "/{root}" (reference "{ref}") (unit 1)))))'); body.append("\n\t\t".join(out))
PW={"GND":"power:GND","+3V3":"power:+3V3","VBUS":"power:VBUS"}
def net(n,x,y,d):
    """d: direction the connection leaves the body: L R U D"""
    global npw
    if n in PW:
        npw+=1; up=n!="GND"
        rot={"U":0,"L":90,"D":180,"R":270}[d] if up else {"D":0,"R":90,"U":180,"L":270}[d]
        dx,dy={"L":(-3.2,0),"R":(3.2,0),"U":(0,-3.4),"D":(0,3.9)}[d]; j={"L":"right","R":"left"}.get(d)
        if rot==90 and j: j={"right":"left","left":"right"}[j]
        inst(PW[n],f"#PWR{npw:03d}",n,"",x,y,rot,{"Reference":(x,y,None),"Value":(x+dx*(1.25 if j else 1),y+dy,j)},True,U(f"pwr{n}{f(x)}{f(y)}"))
    else:
        rot,j={"R":(0,"left"),"U":(90,"left"),"L":(180,"right"),"D":(270,"right")}[d]
        body.append(f'(global_label "{n}" (shape passive) (at {f(x)} {f(y)} {rot}) (fields_autoplaced yes) {eff(1.27,j)} (uuid "{U(f"gl{n}{f(x)}{f(y)}")}"))')
for ref,p in P.items():
    x,y=p["sch"][0]*G,p["sch"][1]*G; q=p["sym"]; t=None
    if q in("Device:R","Device:C","Device:Thermistor_NTC"): t={"Reference":(x+2.8,y-1.3,"left"),"Value":(x+2.8,y+1.3,"left")}
    elif q=="Connector:TestPoint": t={"Reference":(x,y-5.6,None),"Value":(x,y-8,None)}
    elif q in("Device:LED","Diode:1N4148W","Diode:MBR0520LT"): t={"Reference":(x,y-4.2,None),"Value":(x,y+4.4,None)}
    elif q.startswith("Transistor"): t={"Reference":(x+5.5,y-1.3,"left"),"Value":(x+5.5,y+1.3,"left")}
    elif ref=="U3": t={"Reference":(x+4,y-17,"left"),"Value":(x+4,y+15.4,"left")}
    elif q.startswith("Amplifier"): t={"Reference":(x+2,y-5,"left"),"Value":(x+2,y+5,"left")}
    elif q=="Switch:SW_Push": t={"Reference":(x,y-4.5,None),"Value":(x,y+3,None)}
    elif ref=="U2": t={"Reference":(x-5,y-6.2,"left"),"Value":(x+3.5,y+6.4,"left")}
    elif ref in("U4","U1"): 
        ys=[a[2] for a in pins(sym(q))]; t={"Reference":(x+5,y-max(ys)-.6,"left"),"Value":(x+5,y-min(ys)+1.2,"left")}
    inst(q,ref,p["val"],p["fp"],x,y,0,t); seen=set()
    for n,px,py,a,ty in pins(sym(q)):
        X,Y=x+px,y-py; k=(f(X),f(Y)); d={0:"L",180:"R",90:"D",270:"U"}[a]
        if n in p["pins"]:
            if k in seen: continue
            seen.add(k); net(p["pins"][n],X,Y,d)
        elif ty!="no_connect" and k not in seen: body.append(f'(no_connect (at {k[0]} {k[1]}) (uuid "{U(ref+n+"nc")}"))')
for i,n in enumerate(FLAGS):
    x,y=(108+i*9)*G,216*G; inst("power:PWR_FLAG",f"#FLG{i+1:02d}","PWR_FLAG","",x,y,0,{"Reference":(x,y,None),"Value":(x,y-4.5,None)},True); net(n,x,y,"D")
for x,y,t in TITLES: body.append(f'(text "{t}" (exclude_from_sim no) (at {f(x*G)} {f(y*G)} 0) (effects (font (size 2.2 2.2) (bold yes)) (justify left)) (uuid "{U("t"+t)}"))')
s=f'(kicad_sch (version 20260101) (generator "eeschema") (generator_version "10.0") (uuid "{root}") (paper "A3")\n\t(title_block (title "DressCheck square module v3") (date "2026-12-23") (rev "3.1"))\n\t(lib_symbols\n'+"\n".join("\t\t"+dump(v,2) for v in cache.values())+"\n\t)\n\t"+"\n\t".join(body)+'\n\t(sheet_instances (path "/" (page "1")))\n)\n'
open(OUT,"w").write(s); print("parts",len(P),"symbols",len(cache))
