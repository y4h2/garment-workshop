"""把连衣裙页面（根目录）和大衣页面（coat/）打成一个纯静态网站（不用后台、不用 Blender）：python3 build_site.py [输出目录=../_site]   需要 Pillow（把身体贴图压成 WebP）"""
import sys,os,io,json,shutil,struct,subprocess
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); L=os.path.dirname(D); O=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else L+"/_site"
os.makedirs(O,exist_ok=True)
for d in("vendor","data","art"): os.makedirs(f"{O}/{d}",exist_ok=True)
for f in("nav.js","nav.css","fit.js","fitui.js","app.js","draft.js","sim.js","i18n.js","data/sdf.bin","data/sdf.json"): shutil.copy(f"{D}/{f}",f"{O}/{f}")
for f in os.listdir(D+"/art"): shutil.copy(f"{D}/art/{f}",f"{O}/art/{f}")
for f in os.listdir(L+"/vendor/three"): shutil.copy(f"{L}/vendor/three/{f}",f"{O}/vendor/{f}")
shutil.copy(L+"/examples/dress/example.json",O+"/example.json"); shutil.copy(L+"/LICENSE",O+"/LICENSE"); shutil.copy(L+"/THIRD_PARTY.md",O+"/THIRD_PARTY.md")
h=open(D+"/index.html").read(); a='<html lang="zh">'; assert a in h
open(O+"/index.html","w").write(h.replace(a,'<html lang="en" data-static>').replace("<title>连衣裙工作台</title>",'<title>Princess-line dress workshop</title><meta name="description" content="Drag a point on a sewing pattern and watch the dress change on the body, live in the browser."><meta property="og:title" content="Princess-line dress workshop"><meta property="og:description" content="Drag a point on a sewing pattern and watch the dress change, live in the browser."><meta name="twitter:card" content="summary">'))
b=open(D+"/data/body.glb","rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; V=j["bufferViews"]; im={i["bufferView"]:i for i in j["images"]}; out=b""
for i,v in enumerate(V):
    o=v.get("byteOffset",0); c=B[o:o+v["byteLength"]]
    if i in im:
        p=Image.open(io.BytesIO(c)); m=io.BytesIO(); p.convert("RGBA" if p.mode in("RGBA","LA","P") else "RGB").save(m,"WEBP",quality=88,method=6); c=m.getvalue(); im[i]["mimeType"]="image/webp"
    out+=b"\0"*(-len(out)%4); v["byteOffset"]=len(out); v["byteLength"]=len(c); out+=c
for t in j["textures"]: t["extensions"]={"EXT_texture_webp":{"source":t.pop("source")}}
for k in("extensionsUsed","extensionsRequired"): j[k]=j.get(k,[])+["EXT_texture_webp"]
out+=b"\0"*(-len(out)%4); j["buffers"][0]["byteLength"]=len(out); J=json.dumps(j,separators=(",",":")).encode(); J+=b" "*(-len(J)%4)
open(O+"/data/body.glb","wb").write(struct.pack("<4sII",b"glTF",2,28+len(J)+len(out))+struct.pack("<I4s",len(J),b"JSON")+J+struct.pack("<I4s",len(out),b"BIN\0")+out)
subprocess.run([sys.executable,L+"/coat-workbench/build_site.py",O+"/coat"],check=True)
# 代码文件的网址带上版本号，更新网站以后浏览器不会拿缓存里的旧代码配新网页
import hashlib,re
C=[f"{O}/{d}{f}" for d in("","coat/") for f in("index.html","app.js","draft.js","sim.js","cloth.js","i18n.js","nav.js","nav.css","fit.js","fitui.js") if os.path.exists(f"{O}/{d}{f}")]; ver=hashlib.sha256(b"".join(open(p,"rb").read() for p in C)).hexdigest()[:10]
for p in C:
    s=open(p).read(); open(p,"w").write(re.sub(r'((?:from\s*|src=|href=|import\()"\.\.?/(?:app|draft|sim|cloth|i18n|nav|fit|fitui)\.(?:js|css))"',lambda m:f'{m[1]}?v={ver}"',s))
print(O,round(sum(os.path.getsize(os.path.join(r,f)) for r,_,F in os.walk(O) for f in F)/1e6,1),"MB")
