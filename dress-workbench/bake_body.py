# people/f_show.glb → data/body.glb：手臂放到 A 字站姿（和 bake.py 的距离场同一个姿势），烘成静态网格，去掉骨架。
# 这样仓库里的人体只剩 MPFB / MakeHuman 的 CC0 素材，不带 Mixamo 的骨架。 python3 -I bake_body.py [f_show.glb] [body.glb]   （要 numpy）
import json,struct,sys,os,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); I=sys.argv[1] if len(sys.argv)>1 else D+"/../people/f_show.glb"; O=sys.argv[2] if len(sys.argv)>2 else D+"/data/body.glb"
b=open(I,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); raw=b[28+n:]; N=J["nodes"]; par={c:i for i,x in enumerate(N) for c in x.get("children",[])}
CT={5126:"<f4",5123:"<u2",5125:"<u4",5121:"<u1"}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def rd(i): a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; return np.frombuffer(raw,CT[a["componentType"]],a["count"]*NC[a["type"]],v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],-1)
def local(x):
    if "matrix" in x: return np.array(x["matrix"],float).reshape(4,4).T
    q=np.array(x.get("rotation",[0,0,0,1]),float); a,c,d,w=q; M=np.eye(4); M[:3,:3]=np.array([[1-2*(c*c+d*d),2*(a*c-d*w),2*(a*d+c*w)],[2*(a*c+d*w),1-2*(a*a+d*d),2*(c*d-a*w)],[2*(a*d-c*w),2*(c*d+a*w),1-2*(a*a+c*c)]])*np.array(x.get("scale",[1,1,1])); M[:3,3]=x.get("translation",[0,0,0]); return M
W={}
def world(i):
    if i not in W: W[i]=world(par[i])@local(N[i]) if i in par else local(N[i])
    return W[i]
for i in range(len(N)): world(i)
P={i:M.copy() for i,M in W.items()}
def below(i): return [i]+[k for c in N[i].get("children",[]) for k in below(c)]
for name,s in(("LeftArm",-1),("RightArm",1)):                      # 绕世界 z 轴把上臂转下来 45°
    i=next(i for i,x in enumerate(N) if x.get("name","").split(":")[-1]==name); a=s*math.pi/4; R=np.eye(4); R[:2,:2]=[[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]; h=W[i][:3,3]; T=np.eye(4); T[:3,3]=h-R[:3,:3]@h
    for k in below(i): P[k]=T@R@W[k]
blob=bytearray(); A=[]; V=[]
def put(x):
    while len(blob)%4: blob.append(0)
    V.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(x))); blob.extend(x); return len(V)-1
def add(x,t,ct,mm=False):
    a=dict(bufferView=put(x.tobytes()),componentType=ct,count=len(x),type=t)
    if mm: a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    A.append(a); return len(A)-1
nodes=[]; meshes=[]
for x in N:
    if "mesh" not in x: continue
    sk=J["skins"][x["skin"]]; B=rd(sk["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1).astype(float); M=np.stack([P[j]@B[k] for k,j in enumerate(sk["joints"])]); pr=[]; done={}
    for p in J["meshes"][x["mesh"]]["primitives"]:
        a=p["attributes"]; w=rd(a["WEIGHTS_0"]).astype(float); w/=w.sum(1,keepdims=True); G=np.einsum("vk,vkij->vij",w,M[rd(a["JOINTS_0"]).astype(int)]); X=(np.einsum("vij,vj->vi",G[:,:3,:3],rd(a["POSITION"]))+G[:,:3,3]).astype("<f4"); nr=np.einsum("vij,vj->vi",G[:,:3,:3],rd(a["NORMAL"])); nr=(nr/np.linalg.norm(nr,axis=1,keepdims=True)).astype("<f4"); ix=rd(p["indices"])
        q=dict(attributes=dict(POSITION=add(X,"VEC3",5126,True),NORMAL=add(nr,"VEC3",5126)),indices=add(ix,"SCALAR",J["accessors"][p["indices"]]["componentType"]),material=p["material"])
        if "TEXCOORD_0" in a: q["attributes"]["TEXCOORD_0"]=add(rd(a["TEXCOORD_0"]),"VEC2",5126)
        pr.append(q)
    meshes.append(dict(name=x["name"],primitives=pr)); nodes.append(dict(name=x["name"],mesh=len(meshes)-1))
for im in J["images"]: v=J["bufferViews"][im["bufferView"]]; o=v.get("byteOffset",0); im["bufferView"]=put(raw[o:o+v["byteLength"]])
while len(blob)%4: blob.append(0)
G={k:J[k] for k in("materials","textures","images","samplers") if k in J}; G.update(asset=dict(version="2.0",generator="bake_body.py"),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=A,bufferViews=V,buffers=[dict(byteLength=len(blob))])
j=json.dumps(G,separators=(",",":")).encode(); j+=b" "*(-len(j)%4); open(O,"wb").write(struct.pack("<III",0x46546C67,2,28+len(j)+len(blob))+struct.pack("<II",len(j),0x4E4F534A)+j+struct.pack("<II",len(blob),0x004E4942)+blob); print("写了",O,round((28+len(j)+len(blob))/1e6,1),"MB",[m["name"] for m in meshes])
