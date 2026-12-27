"""站姿的距离场：人 + 上衣 + 裤子最外面那层。  blender -b --python sdf.py -- <base.glb> <输出目录>
  写 sdf.bin（int16，0.1 mm）+ sdf.json。坐标是网页用的（y 朝上，脸朝 +z）"""
import sys,json,struct,time,numpy as np
from collections import deque
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
I,O=sys.argv[sys.argv.index("--")+1:][:2]; b=open(I,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); o=28+n
def rd(i,t,k): a=J["accessors"][i]; w=J["bufferViews"][a["bufferView"]]; return np.frombuffer(b,t,a["count"]*(3 if a["type"]=="VEC3" else 1),o+w["byteOffset"]).reshape(-1,k)
P={}
for m in J["meshes"]:
    X=[];F=[];k=0
    for p in m["primitives"]: x=rd(p["attributes"]["POSITION"],"<f4",3).astype(float); X.append(x); F.append(rd(p["indices"],"<u2",3).astype(int)+k); k+=len(x)
    nm=m["name"].split(".")[0]; x,f=np.concatenate(X),np.concatenate(F); P[nm]=(np.concatenate([P[nm][0],x]),np.concatenate([P[nm][1],f+len(P[nm][0])])) if nm in P else (x,f)      # Under 有两块（皮肤、底层），同名的并起来
for n_ in("eyebrow002","eyelashes01","short02","low-poly"): P.pop(n_,None)
tree=lambda M:BVHTree.FromPolygons(np.concatenate([x for x,_ in M]).tolist(),np.concatenate([f+s for (_,f),s in zip(M,np.cumsum([0]+[len(x) for x,_ in M[:-1]]))]).tolist())
T=tree(list(P.values())); s=.0125; lo=(-.625,.15,-.325); N=(101,127,53); sh=N[::-1]; D=np.full(sh,.16); R=np.zeros(sh+(3,)); t0=time.time()
for k in range(N[2]):
    for j in range(N[1]):
        for i in range(N[0]):
            p=V((lo[0]+i*s,lo[1]+j*s,lo[2]+k*s)); r=T.find_nearest(p,.16)
            if r[0] is not None: D[k,j,i]=r[3]; R[k,j,i]=(p-r[0]).normalized()
# 内外：裤子里的腿、大衣盖住的皮肤在成品里是挖掉的，身体不封闭，裤子又是双层，法线靠不住。
# 所以把人和衣服当一个整体，从外面往里灌：先只走离表面 3 cm 以外的格子（袖口、裤脚、领口这些开口灌不进去），再贴着表面补 5 格
def flood(free,Q,out,steps=10**9):
    Q=deque((c,0) for c in Q)
    while Q:
        c,n=Q.popleft()
        if n>=steps: continue
        for ax in range(3):
            for d in(-1,1):
                e=list(c); e[ax]+=d; e=tuple(e)
                if 0<=e[ax]<sh[ax] and free[e] and not out[e]: out[e]=True; Q.append((e,n+1))
    return out
out=np.zeros(sh,bool); out[0,0,0]=True; flood(D>.03,[(0,0,0)],out); far=out.copy(); flood(D>.011,[tuple(c) for c in np.argwhere(out)],out,5)
wall=np.argwhere(D<=.011); lab=out.copy()                                  # 贴着表面的格子：背着表面走 2～3 格，看走到的是里面还是外面
for k,j,i in wall:
    v=R[k,j,i]; hit=0
    for a in(1.5,2.2,3.): e=tuple(int(round(c+v[ax]*a)) for c,ax in((k,2),(j,1),(i,0))); hit+=all(0<=e[q]<sh[q] for q in range(3)) and out[e]
    lab[k,j,i]=hit>=2
A=np.clip(np.where(lab,D,-D)*1e4,-1600,1600).astype("<i2"); A.tofile(O+"/sdf.bin"); json.dump(dict(s=s,lo=lo,n=N),open(O+"/sdf.json","w")); print("SDF %.0fs 里面占 %.3f"%(time.time()-t0,(~lab).mean()))
