"""做好的大衣版本（带骨架的 GLB）→ 站姿静态数据，给网页实时改版型用。不带骨架和动作。
  python3 -I bake.py <coat.glb> <info.json> <输出目录>      要 numpy、Pillow
  写出 base.glb（人、上衣、裤子，已烘成静态）、raw.json + raw.bin（外套各零件的站姿网格，给 mesh.mjs 用）、coat_*.webp（外套贴图）"""
import json,struct,sys,os,io,numpy as np
from PIL import Image
I,INF,O=sys.argv[1:4]; os.makedirs(O,exist_ok=True); b=open(I,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); raw=b[28+n:]; N=J["nodes"]; par={c:i for i,x in enumerate(N) for c in x.get("children",[])}
CT={5126:"<f4",5123:"<u2",5125:"<u4",5121:"<u1",5122:"<i2",5120:"<i1"}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16); NRM={5121:255.,5123:65535.,5122:32767.,5120:127.}
def rd(i):
    a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; t=np.dtype(CT[a["componentType"]]); k=NC[a["type"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); st=v.get("byteStride",0)
    x=np.frombuffer(raw,t,a["count"]*k,o).reshape(-1,k) if not st or st==t.itemsize*k else np.lib.stride_tricks.as_strided(np.frombuffer(raw,np.uint8,(a["count"]-1)*st+t.itemsize*k,o),(a["count"],t.itemsize*k),(st,1)).copy().view(t)
    return x.astype(float)/NRM[a["componentType"]] if a.get("normalized") else x
T={i:{k:x.get(k,d) for k,d in(("translation",[0,0,0]),("rotation",[0,0,0,1]),("scale",[1,1,1]))} for i,x in enumerate(N)}; an=next(a for a in J["animations"] if a["name"]=="idle")
for c in an["channels"]: s=an["samplers"][c["sampler"]]; T[c["target"]["node"]][c["target"]["path"]]=rd(s["output"])[1 if s.get("interpolation")=="CUBICSPLINE" else 0].tolist()
def local(i):
    if "matrix" in N[i]: return np.array(N[i]["matrix"],float).reshape(4,4).T
    q=np.array(T[i]["rotation"],float); a,c,d,w=q/np.linalg.norm(q); M=np.eye(4); M[:3,:3]=np.array([[1-2*(c*c+d*d),2*(a*c-d*w),2*(a*d+c*w)],[2*(a*c+d*w),1-2*(a*a+d*d),2*(c*d-a*w)],[2*(a*d-c*w),2*(c*d+a*w),1-2*(a*a+c*c)]])*np.array(T[i]["scale"]); M[:3,3]=T[i]["translation"]; return M
W={}
def world(i):
    if i not in W: W[i]=world(par[i])@local(i) if i in par else local(i)
    return W[i]
def baked(x,p):
    sk=J["skins"][x["skin"]]; B=rd(sk["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1).astype(float); M=np.stack([world(j)@B[k] for k,j in enumerate(sk["joints"])]); a=p["attributes"]; G=0; tot=0
    for s in range(3):
        if f"JOINTS_{s}" in a: w=rd(a[f"WEIGHTS_{s}"]).astype(float); G=G+np.einsum("vk,vkij->vij",w,M[rd(a[f"JOINTS_{s}"]).astype(int)]); tot=tot+w.sum(1)
    G=G/tot[:,None,None]; X=np.einsum("vij,vj->vi",G[:,:3,:3],rd(a["POSITION"]))+G[:,:3,3]; nr=np.einsum("vij,vj->vi",G[:,:3,:3],rd(a["NORMAL"])); return X,nr/np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9)
blob=bytearray(); A=[]; V=[]
def put(x,B=blob):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(x); return o
def add(x,t,ct,mm=False):
    V.append(dict(buffer=0,byteOffset=put(x.tobytes()),byteLength=x.nbytes)); a=dict(bufferView=len(V)-1,componentType=ct,count=len(x),type=t)
    if mm: a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    A.append(a); return len(A)-1
OUT=("Coat","Lining","Collar","Button"); nodes=[];meshes=[];R=bytearray();H={}
for x in N:
    if "mesh" not in x: continue
    nm=J["meshes"][x["mesh"]]["name"]
    if nm in OUT:
        p=J["meshes"][x["mesh"]]["primitives"][0]; X,_=baked(x,p); h=dict(mat=p["material"],n=len(X))
        for k,y in(("x",X.astype("<f4")),("uv",rd(p["attributes"]["TEXCOORD_0"]).astype("<f4")),("tri",rd(p["indices"]).astype("<u4"))): h[k]=[put(y.tobytes(),R),int(y.size)]
        if "COLOR_0" in p["attributes"]: y=rd(p["attributes"]["COLOR_0"]).astype("<f4")[:,:3].copy(); h["col"]=[put(y.tobytes(),R),int(y.size)]
        H[nm]=h; continue
    pr=[]
    for p in J["meshes"][x["mesh"]]["primitives"]:
        ix=rd(p["indices"]).reshape(-1); u,inv=np.unique(ix,return_inverse=True); X,nr=baked(x,p); a=p["attributes"]; q=dict(attributes=dict(POSITION=add(X[u].astype("<f4"),"VEC3",5126,True),NORMAL=add(nr[u].astype("<f4"),"VEC3",5126)),indices=add(inv.astype("<u2"),"SCALAR",5123),material=p["material"])
        if "TEXCOORD_0" in a: q["attributes"]["TEXCOORD_0"]=add(rd(a["TEXCOORD_0"]).astype("<f4")[u],"VEC2",5126)
        if "COLOR_0" in a: q["attributes"]["COLOR_0"]=add(rd(a["COLOR_0"]).astype("<f4")[u][:,:3].copy(),"VEC3",5126)
        pr.append(q)
    meshes.append(dict(name=nm,primitives=pr)); nodes.append(dict(name=nm,mesh=len(meshes)-1))
mats=json.loads(json.dumps(J["materials"])); used=sorted({p["material"] for m in meshes for p in m["primitives"]}); mp={m:i for i,m in enumerate(used)}
for m in meshes:
    for p in m["primitives"]: p["material"]=mp[p["material"]]
def pic(ti,mx):
    i=J["images"][J["textures"][ti]["source"]]; v=J["bufferViews"][i["bufferView"]]; o=v.get("byteOffset",0); im=Image.open(io.BytesIO(raw[o:o+v["byteLength"]])); im=im.convert("RGBA" if im.mode in("RGBA","LA","P") else "RGB")
    if max(im.size)>mx: im=im.resize([max(1,round(s*mx/max(im.size))) for s in im.size],Image.LANCZOS)
    f=io.BytesIO(); im.save(f,"WEBP",quality=86,method=5); return f.getvalue(),im.size
IM=[];TX=[];seen={}
def tex(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k.endswith("Texture"):
                t=v["index"]
                if t not in seen: d,_=pic(t,1024); V.append(dict(buffer=0,byteOffset=put(d),byteLength=len(d))); IM.append(dict(bufferView=len(V)-1,mimeType="image/webp")); TX.append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(IM)-1)))); seen[t]=len(TX)-1
                v["index"]=seen[t]
            else: tex(v)
MM=[mats[i] for i in used]
for m in MM: tex(m)
put(b""); ex=["EXT_texture_webp"]; G=dict(asset=dict(version="2.0",generator="coat-workbench/bake.py"),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=MM,textures=TX,images=IM,samplers=[dict(wrapS=10497,wrapT=10497)],accessors=A,bufferViews=V,buffers=[dict(byteLength=len(blob))],extensionsUsed=ex+[e for e in J.get("extensionsUsed",[])],extensionsRequired=ex)
j=json.dumps(G,separators=(",",":")).encode(); j+=b" "*(-len(j)%4)
while len(blob)%4: blob.append(0)
open(O+"/base.glb","wb").write(struct.pack("<III",0x46546C67,2,28+len(j)+len(blob))+struct.pack("<II",len(j),0x4E4F534A)+j+struct.pack("<II",len(blob),0x004E4942)+blob)
for nm,h in H.items():
    m=J["materials"][h["mat"]]; h["m"]=dict(r=m["pbrMetallicRoughness"].get("roughnessFactor",1),ns=m.get("normalTexture",{}).get("scale",1),col=m["pbrMetallicRoughness"].get("baseColorFactor"),ext=m.get("extensions"),side=m.get("doubleSided",False))
    for k,t in(("col",m["pbrMetallicRoughness"].get("baseColorTexture")),("nor",m.get("normalTexture"))):
        if t: d,sz=pic(t["index"],2048 if nm=="Coat" else 1024); f=f"{nm.lower()}_{k}.webp"; open(f"{O}/{f}","wb").write(d); h["m"]["tex_"+k]=f; print(f,sz,len(d)//1000,"KB",t)
i=json.load(open(INF)); json.dump(dict(id=i["id"],name=i["name"],p=i["p"]["coat"],parts=H),open(O+"/raw.json","w"),ensure_ascii=False); open(O+"/raw.bin","wb").write(R); print("base.glb",len(blob)//1000,"KB",{k:h["n"] for k,h in H.items()},J.get("extensionsUsed"))
