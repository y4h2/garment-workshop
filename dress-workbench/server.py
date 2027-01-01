"""连衣裙工作台后台：发网页，并把网页交来的裁片跑成能动的 GLB。只监听 127.0.0.1。  python3.13 -I server.py [端口=18787]"""
import sys,os,json,re,time,base64,shutil,subprocess,threading,http.server,urllib.parse
D=os.path.dirname(os.path.abspath(__file__)); L=os.path.dirname(D); S=L+"/pipeline"; OUT=D+"/out"; RUN=D+"/.work"; PY=sys.executable; B=os.environ.get("BLENDER","/Applications/Blender.app/Contents/MacOS/Blender"); os.makedirs(OUT,exist_ok=True)
ST=dict(busy=False,stage="",t0=0,sec=0,error="",id=""); LOCK=threading.Lock(); TYPES=dict(html="text/html; charset=utf-8",js="text/javascript",css="text/css; charset=utf-8",json="application/json",bin="application/octet-stream",glb="model/gltf-binary",jpg="image/jpeg",png="image/png")
def go(jobs,env={}):
    P=[(n,subprocess.Popen(c,stdout=open(f"{RUN}/{n}.log","w"),stderr=subprocess.STDOUT,env={**os.environ,**env},cwd="/")) for n,c in jobs]
    for n,p in P: p.wait()
    for n,p in P:
        t=open(f"{RUN}/{n}.log",errors="ignore").read()
        if p.returncode or "Traceback" in t: raise RuntimeError(n+"："+([l for l in t.splitlines() if "Error" in l][-1:] or [f"退出码 {p.returncode}"])[0][:200])
def make(q,vid):
    try:
        if not all(os.path.exists(f"{L}/people/{n}") for n in("f_sim.glb","f_show.glb")): raise RuntimeError("还没有人体和动作：先跑 zsh pipeline/people.sh <Xbot.glb> <MPFB 素材目录>，见 README")
        shutil.rmtree(RUN,ignore_errors=True); os.makedirs(RUN); json.dump(q["mesh"],open(RUN+"/mesh.json","w")); open(RUN+"/D_col.jpg","wb").write(base64.b64decode(q["tex"].split(",")[1])); bend=float(q["art"].get("bend",60))/100
        ST["stage"]="缝合"; go([("sew",[B,"-t","8","-b","--python",S+"/look.py","--",f"glb={L}/people/f_sim.glb",f"pattern=web:{RUN}/mesh.json","skirt=0","settle=60","sew_frames=16","collar=0","sash=0","cuff3d=0","pin_top=0.05","render=0","stage=2","col_out=0.004","run_fric=0.15",f"shirt_bend={.4+3.5*bend:.2f}","shirt_mass=0.25","arm_out=12",f"forearm={int(float(q['q']['sleeve'])>24)}","out="+RUN])])
        ST["stage"]="待机、走、跑"; go([("sim_"+c,[B,"-t","5","-b",RUN+"/sewn_garment.blend","--python",S+"/dump.py","--",c,str(n),str(v),RUN]) for c,n,v in(("run",150,.06),("walk",150,.035),("idle",110,0))])
        ST["stage"]="算骨骼动画"; go([("prep",[PY,"-I",S+"/prep.py",RUN])]); go([("ssdr",[PY,"-I",S+"/ssdr.py","Shirt","110",RUN])])
        ST["stage"]="打包、查穿模"; sl=float(q["q"]["sleeve"])/100; hide={"torso":[.90,1.40],"leg":[.82,1.0]}
        json.dump(dict(ao=.55,parts=dict(Shirt=dict(tex="D",rough=.82,ext={"KHR_materials_sheen":{"sheenColorFactor":[.2,.2,.2],"sheenRoughnessFactor":.6}})),hide=hide,base=L+"/people/f_show.glb"),open(RUN+"/cfg.json","w")); go([("build",[PY,"-I",S+"/build.py",RUN+"/out.glb",RUN,RUN+"/cfg.json"])]); go([("poke",[B,"-t","4","-b","--python",S+"/poke_h.py","--",RUN+"/out.glb"])],{"MODE":"body"})
        chk={c:int(n) for c,n in re.findall(r" (idle|walk|run) 最多 (\d+)",open(RUN+"/poke.log").read())}; shutil.copy(RUN+"/out.glb",f"{OUT}/{vid}.glb"); json.dump(dict(id=vid,q=q["q"],art=q["art"],check=chk,time=int(time.time())),open(f"{OUT}/{vid}.json","w"),ensure_ascii=False,indent=1); ST["check"]=chk; ST["id"]=vid
    except Exception as e: ST["error"]=str(e)
    finally: ST["sec"]=round(time.time()-ST["t0"]); ST["busy"]=False; ST["stage"]=""
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(s,*a): pass
    def out(s,b,t="application/json; charset=utf-8",code=200):
        if not isinstance(b,bytes): b=json.dumps(b,ensure_ascii=False).encode()
        s.send_response(code); s.send_header("content-type",t); s.send_header("content-length",str(len(b))); s.send_header("cache-control","no-cache"); s.end_headers()
        if s.command!="HEAD": s.wfile.write(b)
    def do_GET(s):
        p=urllib.parse.unquote(urllib.parse.urlparse(s.path).path)
        try:
            if p=="/state": return s.out({**ST,"sec":round(time.time()-ST["t0"]) if ST["busy"] else ST["sec"]})
            if p=="/example.json": return s.out(open(L+"/examples/dress/example.json","rb").read(),TYPES["json"])
            m=re.fullmatch(r"/v/([\w-]+\.glb)",p,re.A)
            if m: return s.out(open(f"{OUT}/{m[1]}","rb").read(),TYPES["glb"])
            m=re.fullmatch(r"/(index\.html|(?:app|draft|sim|i18n|nav|fit|fitui)\.js|nav\.css|vendor/[\w.]+\.js|data/(?:sdf\.bin|sdf\.json|body\.glb)|art/\w+\.jpg|)",p,re.A)
            if m: f=m[1] or "index.html"; return s.out(open(f"{L}/vendor/three/{f[7:]}" if f.startswith("vendor/") else f"{D}/{f}","rb").read(),TYPES[f.rsplit(".",1)[1]])
        except FileNotFoundError: pass
        except (BrokenPipeError,ConnectionResetError): return
        s.out(dict(error="没有这个"),code=404)
    do_HEAD=do_GET
    def do_POST(s):
        n=int(s.headers.get("content-length") or 0)
        if s.path!="/make" or n>3e7 or "application/json" not in (s.headers.get("content-type") or ""): s.close_connection=True; return s.out(dict(error="不接受"),code=400)
        try: q=json.loads(s.rfile.read(n)); assert len(q["mesh"]["v"])<9000 and q["tex"].startswith("data:image/jpeg;base64,"); float(q["q"]["sleeve"])
        except Exception: return s.out(dict(error="数据不对"),code=400)
        with LOCK:
            if ST["busy"]: return s.out(dict(error="上一件还在做"),code=409)
            vid=time.strftime("%m%d-%H%M%S"); ST.update(busy=True,stage="准备",t0=time.time(),error="",id=""); threading.Thread(target=make,args=(q,vid),daemon=True).start()
        s.out(dict(ok=True,id=vid))
class S(http.server.ThreadingHTTPServer): request_queue_size=128
if __name__=="__main__": S(("127.0.0.1",int(sys.argv[1]) if len(sys.argv)>1 else 18787),H).serve_forever()
