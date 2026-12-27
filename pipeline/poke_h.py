# 穿模检查：直接解成品 GLB 自己算骨骼（不经 Blender 导入器），看腿和躯干有没有顶出布。blender -b --python poke_h.py -- x.glb
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json,struct,sys,numpy as np
b=open(sys.argv[-1],"rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); raw=b[28+n:]
CT={5126:"<f4",5123:"<u2",5125:"<u4",5121:"<u1"}; NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def rd(i): a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; return np.frombuffer(raw,CT[a["componentType"]],a["count"]*NC[a["type"]],v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],-1).astype(float)
def mat(t,q,s):
    x,y,z,w=(q/np.linalg.norm(q,axis=-1,keepdims=True)).T; M=np.zeros((len(q),4,4)); M[:,3,3]=1; M[:,:3,3]=t
    M[:,0]=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[:,0]],1); M[:,1]=np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[:,1]],1); M[:,2]=np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[:,2]],1); M[:,:3,:3]*=s[None,None]; return M

N=J["nodes"]; par={c:i for i,x in enumerate(N) for c in x.get("children",[])}
def order(i,o,seen):
    if i in seen: return
    if i in par: order(par[i],o,seen)
    seen.add(i); o.append(i)
O=[];sn=set(); [order(i,O,sn) for i in range(len(N))]
def tri(p): return rd(p["indices"]).astype(int).reshape(-1,3)
parts=[]
for x in N:
    if "mesh" not in x: continue
    m=J["meshes"][x["mesh"]];
    for p in m["primitives"]:
        sk=J["skins"][x["skin"]]; at=p["attributes"]; P=rd(at["POSITION"]); we=rd(at["WEIGHTS_0"]); we/=we.sum(1,keepdims=True); jo=rd(at["JOINTS_0"]).astype(int)
        nm=[N[i]["name"] for i in sk["joints"]]; dom=np.array(nm)[jo[np.arange(len(jo)),we.argmax(1)]]
        parts.append((x["name"],np.c_[P,np.ones(len(P))],rd(at["NORMAL"]),jo,we,sk,rd(sk["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1),tri(p),np.array([any(k in d for k in("UpLeg","Leg","Hips","Spine")) for d in dom])))
body=[q for q in parts if q[0].startswith("Skin")]; cl=[q for q in parts if any(q[0].startswith(k) for k in("Shirt","Skirt","Pants"))]; assert len(body)>=1 and len(cl)>=1,[q[0] for q in parts]
import os
if os.environ.get("MODE")=="coat":                     # 里面的上衣/裤子/腰带有没有戳到外套外面
    body=[(q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7],np.ones(len(q[1]),bool)) for q in parts if any(q[0].startswith(k) for k in("Shirt","Pants","Sash"))]; cl=[q for q in parts if q[0].startswith("Coat")]
    for i,q in enumerate(body):                       # 法线朝向投票：上衣按离中轴，裤子按离各自腿心
        P=q[1][:,:3]; k=(P[:,0]>0)&(P[:,1]<.8) if q[0].startswith("Pants") else np.ones(len(P),bool); s_=np.sign((q[2][k][:,[0,2]]*(P[k]-P[k].mean(0))[:,[0,2]]).sum()); body[i]=q[:2]+(q[2]*s_,)+q[3:]
CR=[q for q in parts if any(k in q[0] for k in("Pants","shoes","Skin"))] if os.environ.get("MODE")=="coat" else []
if CR: print("[cross] 查这几件",[q[0] for q in CR],"全部",sorted({q[0] for q in parts}))
from collections import Counter; NF=int(os.environ.get("NF","20"))
for a in J["animations"]:
    tr={(c["target"]["node"],c["target"]["path"]):(rd(a["samplers"][c["sampler"]]["input"])[:,0],rd(a["samplers"][c["sampler"]]["output"])) for c in a["channels"]}; T=max(v[0][-1] for v in tr.values()); R=[]; Zs=[]; RC=[]; CZ=[]
    for f in range(NF):
        tm=T*(f+.37)/NF; W={}
        def val(i,k,d):
            if (i,k) not in tr: return np.array(N[i].get(k,d),float)
            t,v=tr[(i,k)]; j=min(max(np.searchsorted(t,tm)-1,0),len(t)-2); u=np.clip((tm-t[j])/(t[j+1]-t[j]),0,1); A,B=v[j],v[j+1]
            if k=="rotation" and A@B<0: B=-B
            return A*(1-u)+B*u
        for i in O:
            if "matrix" in N[i]: L=np.array(N[i]["matrix"]).reshape(4,4).T
            else:
                L=mat(val(i,"translation",[0,0,0])[None],val(i,"rotation",[0,0,0,1])[None],np.array(1.))[0]; L[:3,:3]=L[:3,:3]*val(i,"scale",[1,1,1])[None]
            W[i]=W[par[i]]@L if i in par else L
        def pose(q):
            M=np.stack([W[j]@q[6][n] for n,j in enumerate(q[5]["joints"])]); B=np.einsum("vk,vkij->vij",q[4],M[q[3]]); X=np.einsum("vij,vj->vi",B,q[1])[:,:3]; nr=np.einsum("vij,vj->vi",B[:,:3,:3],q[2]); return X,nr/np.linalg.norm(nr,axis=1,keepdims=True)
        V=[];F=[]
        for q in cl: X=pose(q)[0]; b0=len(V); V+=X.tolist(); F+=(q[7]+b0).tolist()
        bv=BVHTree.FromPolygons(V,F); n=0
        for q in body:
            X,nr=pose(q); u=np.zeros(len(X),bool); u[np.unique(q[7])]=True
            for i in np.where(u&q[8])[0]:
                p,d=Vector(X[i]),Vector(nr[i])
                if bv.ray_cast(p+d*.0005,d,.4)[0] is not None: continue
                h=bv.ray_cast(p-d*.0005,-d,.02)
                if h[0] is not None and abs(h[1].dot(d))>.5: n+=1; Zs.append(round(p.y,1))
        if CR:                                                # 真相交：裤子、鞋的面和外套的面有没有互相穿过（不管多深）
            k=0
            for q in CR:
                X=pose(q)[0]; ov=BVHTree.FromPolygons(X.tolist(),q[7].tolist()).overlap(bv); o={i for i,_ in ov}; k+=len(o); CZ+=[(q[0][:5],round(float(X[q[7][i]].mean(0)[1]),1)) for i in o]
                if ov and os.environ.get("WHERE"):
                    VV=np.array(V); FF=np.array(F); bn=np.array([N[b]["name"] for b in q[5]["joints"]]); vi=q[7][[i for i,_ in ov]][:,0]; dm=q[3][vi,q[4][vi].argmax(1)]; print("[where]",a["name"],f,q[0],"里",X[vi].mean(0).round(2),"布",VV[FF[[j for _,j in ov]]].mean((0,1)).round(2),len(ov),Counter(bn[dm].tolist()).most_common(2))
            RC.append(k)
        R.append(n)
    from collections import Counter
    print("[poke]","身体点",sum(int(q[8].sum()) for q in body),sys.argv[-1][-9:],a["name"],"最多",max(R),"每帧",R,"高度",Counter(Zs).most_common(4))
    if CR: print("[cross]",a["name"],"相交面 最多",max(RC),"平均 %.0f"%(sum(RC)/len(RC)),"每帧",RC,"部位和高度",Counter(CZ).most_common(8))
