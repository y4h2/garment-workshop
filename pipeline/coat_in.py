# 循环做好以后：上衣、裤子跑到外套外面的点沿法线压回去（压的量先往四周扩、再抹平，不留尖）。blender -b --python coat_in.py -- <目录>
import sys,time,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index("--")+1]+"/"; L=dict(np.load(S+"loops.npz")); ct=np.load(S+"topo_Lining.npz")["tri"].tolist(); t0=time.time(); import os; M=.010; DP=.035; CUF=float(os.environ.get('CUF','.034')); GAPS=dict(idle=.028,walk=.028,run=.034)      # GAP：外套离裤子留多少。压成骨骼动画还有约 1 cm 误差，留少了会戳出来
# 先把陷进裤子里的外套推出来（小腿后踢顶穿下摆），推的量沿布抹平；里衬、领子、扣子跟着外套同一处走
pt=np.load(S+"topo_Pants.npz")["tri"].tolist(); lt=np.load(S+"topo_Lining.npz")["tri"]; e=np.unique(np.sort(np.concatenate([lt[:,[0,1]],lt[:,[1,2]],lt[:,[2,0]]]),1),axis=0); a,b=e.T; NV=lt.max()+1; dg=np.maximum(np.bincount(np.r_[a,b],minlength=NV),1); bi={g:np.load(S+f"bind_{g}.npz") for g in("Coat","Collar","Button")}
CROSS={}; IZ=L["idle_Lining"][0][:,2].copy(); RZ=os.environ.get("RZ","1")=="1"
for c in("idle","walk","run"):                                      # 跑步腿快、两帧之间差得多，间隙给大些；站和走给大了胯会鼓
    GAP=float(os.environ.get("GAP",GAPS[c])); CROSS[c]=left=[]; n0=[];mxx=0
    for f in range(len(L[f"{c}_Lining"])):
        tot=np.zeros((NV,3)); P=L[f"{c}_Pants"][f].astype(float); bv=BVHTree.FromPolygons(P.tolist(),pt); q=np.array(pt); fn=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]); k=(P[q].mean(1)[:,2]<.8)&(P[q].mean(1)[:,0]>.0) if c=="idle" and f==0 else None
        if k is not None: cc=P[q].mean(1); sp=np.sign((fn[k][:,:2]*(cc[k]-cc[k].mean(0))[:,:2]).sum())
        for it in range(6):
            X=L[f"{c}_Lining"][f]+tot; d=np.zeros((NV,3)); m=0
            for i in np.where(X[:,2]<1.12)[0]:
                zr=IZ[i] if RZ else X[i,2]; GP=GAP if zr<.90 else GAP-(GAP-.009)*min(1,(zr-.90)/.14)      # 胯往上收腰，间隙跟着收小；按站姿时的高度算，不然抬起来的大腿会被当成胯
                h=bv.find_nearest(Vector(X[i]),.10)
                if h[0] is None: continue
                nn=np.array(h[1])*sp; r=X[i]-np.array(h[0]); s=r@nn
                if s<GP and abs(s)>.6*np.linalg.norm(r)-1e-4: d[i]=nn*(GP-s); m+=s<0
            if it==0: n0.append(m)
            D0=d.copy()
            for _ in range(6):
                av=np.stack([np.bincount(a,d[b,x],NV)+np.bincount(b,d[a,x],NV) for x in range(3)],1)/dg[:,None]; d=.35*d+.65*av; ln=np.linalg.norm(D0,axis=1)>0; d[ln]=.5*d[ln]+.5*D0[ln]
            tot+=d
        LG=[]                                                      # 小腿和裤口：布一定在腿筒外面。最近点落在裤口边上时法线判不出里外，改用绕小腿轴的半径
        for s_ in(1,-1):
            lg=P[(L["idle_Pants"][0][:,2]<.45)&(L["idle_Pants"][0][:,0]*s_>0)]; cc=lg.mean(0); u=np.linalg.svd(lg-cc,full_matrices=False)[2][0]; tl=(lg-cc)@u; r=lg-cc-tl[:,None]*u; e1=np.cross(u,[1,0,0.]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1); th=np.arctan2(r@e2,r@e1); nt=int((tl.max()-tl.min())/.02)+1; gr=np.zeros((nt,24)); np.maximum.at(gr,(((tl-tl.min())/.02).astype(int),((th+np.pi)/(2*np.pi)*24).astype(int)%24),np.linalg.norm(r,axis=1))
            for _ in range(2): gr=np.maximum(gr,np.maximum(np.roll(gr,1,1),np.roll(gr,-1,1))*(gr==0)); gr=np.where(gr==0,np.maximum(np.r_[gr[1:],gr[-1:]],np.r_[gr[:1],gr[:-1]]),gr)
            LG.append((cc,u,e1,e2,tl.min(),gr))
        for it in range(4):
            X=L[f"{c}_Lining"][f]+tot; d=np.zeros((NV,3)); k_=0
            for cc,u,e1,e2,t0_,gr in LG:
                x=X-cc; t=x@u-t0_; r=x-(x@u)[:,None]*u; n_=np.linalg.norm(r,axis=1); ti=(t/.02).astype(int); ok=(t>=0)&(ti<len(gr))&(n_>1e-3); m_=np.zeros(NV); an=((np.arctan2(r@e2,r@e1)+np.pi)/(2*np.pi)*24).astype(int)%24; m_[ok]=gr[ti[ok],an[ok]]+CUF-n_[ok]; go=ok&(m_>0); k_+=int((go&(m_>CUF)).sum()); d[go]+=(r[go]/n_[go,None])*np.minimum(m_[go],.03)[:,None]
            if it==0: pre=k_
            ln=np.linalg.norm(d,axis=1)>1e-5
            if not ln.any(): break
            D0=d.copy()
            for _ in range(8):
                av=np.stack([np.bincount(a,d[b,x],NV)+np.bincount(b,d[a,x],NV) for x in range(3)],1)/dg[:,None]; d=.35*d+.65*av; d[ln]=.5*d[ln]+.5*D0[ln]
            tot+=d
        TX=lambda t_:BVHTree.FromPolygons((L[f"{c}_Lining"][f]+t_).tolist(),ct).overlap(bv); raw=TX(0*tot); hot=np.zeros(NV,bool); best=(len(TX(tot)),tot)
        for it in range(10):                                       # 原来没穿、是上面推出来的（夹在两腿之间，推开一条撞进另一条）：那一小块少推一点，直到不撞
            o_=TX(tot)
            if len(o_)<best[0]: best=(len(o_),tot)
            if not o_ or len(raw)>=len(o_): break
            hot[np.unique(lt[[k for k,_ in o_]])]=True; w=hot.astype(float)
            for _ in range(12): w=np.maximum(hot,.98*(np.bincount(a,w[b],NV)+np.bincount(b,w[a],NV))/dg)
            tot=tot*(1-.45*w)[:,None]
        tot=best[1] if best[0]<len(TX(tot)) else tot
        I0=L["idle_Lining"][0]; out=np.where((abs(I0[:,0])>.13)[:,None],np.stack([np.sign(I0[:,0]),0*I0[:,0],0*I0[:,0]],1),np.stack([0*I0[:,0],np.sign(I0[:,1]+.03),0*I0[:,0]],1)); more=0; hot=np.zeros(NV,bool)
        for it in range(14):                                       # 两腿交错时前襟边会夹在两个膝盖之间，推开一条腿就撞进另一条：夹着的那段往身体外（前片往前、后片往后）一步 8 mm 挪到离开，再多挪两步
            o_=BVHTree.FromPolygons((L[f"{c}_Lining"][f]+tot).tolist(),ct).overlap(bv)
            if o_: hot[np.unique(lt[[k for k,_ in o_]])]=True; more=2
            elif more==0: break
            else: more-=1
            w=hot.astype(float)
            for _ in range(10): w=np.maximum(hot,.98*(np.bincount(a,w[b],NV)+np.bincount(b,w[a],NV))/dg)
            tot+=.008*w[:,None]*out
        ov=len(BVHTree.FromPolygons((L[f"{c}_Lining"][f]+tot).tolist(),ct).overlap(bv))
        left.append(ov)
        mxx=max(mxx,np.linalg.norm(tot,axis=1).max()); L[f"{c}_Lining"][f]+=tot.astype(np.float32)
        for g,z in bi.items(): L[f"{c}_{g}"][f]+=np.einsum("vk,vkx->vx",z["w"],tot[z["i"]]).astype(np.float32)
    print("[in] 外套陷进裤子的点",c,"每帧平均 %.0f 最多 %d 推出最多 %.1f cm"%(np.mean(n0),max(n0),100*mxx),"还相交",left,"%.0fs"%(time.time()-t0),flush=True)
for g in("Shirt","Pants"):
    t=np.load(S+f"topo_{g}.npz")["tri"]; nb=np.unique(np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1),axis=0); a,b=nb.T; dg=np.maximum(np.bincount(np.r_[a,b],minlength=t.max()+1),1)
    for c in("idle","walk","run"):
        X=L[f"{c}_{g}"].astype(float); C=L[f"{c}_Lining"]; bad=[]
        if c=="idle":
            q=X[0]; k=np.ones(len(q),bool) if g=="Shirt" else (q[:,2]<.8)&(q[:,0]>0)
        for f in range(len(X)):
            p=X[f]; fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); n=np.stack([sum(np.bincount(t[:,j],fn[:,x],len(p)) for j in range(3)) for x in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
            if c=="idle" and f==0: sg=np.sign((n[k][:,:2]*(p[k]-p[k].mean(0))[:,:2]).sum())
            for _ in range(12 if g=="Shirt" else 3): n=n+np.stack([np.bincount(a,n[b,x],len(p))+np.bincount(b,n[a,x],len(p)) for x in range(3)],1)/dg[:,None]*2; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
            n=n*sg; bv=BVHTree.FromPolygons(C[f].tolist(),ct); pu=np.zeros(len(p)); lo,hi=C[f].min(0)-.02,C[f].max(0)+.02
            for i in np.where(((p>lo)&(p<hi)).all(1))[0]:
                v=Vector(n[i]); h=bv.ray_cast(Vector(p[i]+n[i]*M),-v,(.022 if g=="Shirt" else DP)+M)
                if h[0] is not None and abs(h[1].dot(v))>.4: pu[i]=h[3]      # 压到外套里面 M
            if g=="Pants" and (os.environ.get("NOPRESS") or not CROSS[c][f]): pu[:]=0             # 上一步已经分开了就别再压裤子：抬腿时胯前的褶会被误判，反而压出相交
            bad.append((pu>M).sum())
            for _ in range(4): s=np.zeros_like(pu); np.maximum.at(s,a,pu[b]); np.maximum.at(s,b,pu[a]); pu=np.maximum(pu,.85*s)
            for _ in range(10 if g=="Shirt" else 5): pu=.4*pu+.6*(np.bincount(a,pu[b],len(pu))+np.bincount(b,pu[a],len(pu)))/dg
            X[f]=p-n*pu[:,None]
        L[f"{c}_{g}"]=X.astype(np.float32); print("[in]",g,c,"戳出的点 每帧平均 %.0f 最多 %d"%(np.mean(bad),max(bad)),"%.0fs"%(time.time()-t0),flush=True)
# 一直被外套盖住的上衣面不画：从 14 个方向看，任何一帧都看不到的才算
t=np.load(S+"topo_Shirt.npz"); q=t["tri"]; NP=L["idle_Shirt"].shape[1]; hit=np.zeros((NP,5)); nf=0
for c in("idle","walk","run"):                                      # 沿布的外法线和它四周 40° 看出去：三成以上的帧看得到外面才算露着（偶尔从缝里漏一下的不算）
    for f in np.linspace(0,len(L[f"{c}_Shirt"])-1,4).astype(int):
        p=L[f"{c}_Shirt"][f].astype(float); fn=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]); n=np.stack([sum(np.bincount(q[:,j],fn[:,x],NP) for j in range(3)) for x in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        if nf==0: sg=np.sign((n[:,:2]*(p-p.mean(0))[:,:2]).sum())
        n=n*sg; e1=np.cross(n,[0,0,1.]); e1/=np.maximum(np.linalg.norm(e1,axis=1,keepdims=True),1e-9); e2=np.cross(n,e1); bv=BVHTree.FromPolygons(L[f"{c}_Lining"][f].tolist(),ct); nf+=1
        for d,(a_,b_) in enumerate(((0,0),(.84,0),(-.84,0),(0,.84),(0,-.84))):
            v=n+a_*e1+b_*e2
            for i in range(NP): hit[i,d]+=bv.ray_cast(Vector(p[i]-n[i]*.012),Vector(v[i]).normalized(),.6)[0] is None
see=(hit/nf>=.3).any(1); nb=np.unique(np.sort(np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]),1),axis=0); cnt=lambda s:np.bincount(nb[:,0],s[nb[:,1]],NP)+np.bincount(nb[:,1],s[nb[:,0]],NP)
for _ in range(3): see=see&(cnt(see)>=3)                             # 去掉零星点
lb=np.arange(NP)                                                      # 只留露着的大块（领子、胸前），小块是漏的
for _ in range(400):
    l2=lb.copy(); e=nb[see[nb].all(1)]; np.minimum.at(l2,e[:,0],lb[e[:,1]]); np.minimum.at(l2,e[:,1],lb[e[:,0]])
    if (l2==lb).all(): break
    lb=l2
sz=np.bincount(lb[see],minlength=NP); mx=np.bincount(lb[see],abs(L["idle_Shirt"][0][see,0]),NP)/np.maximum(sz,1); see&=(sz[lb]>=.5*sz.max())|((sz[lb]>=60)&(mx[lb]>.40)); print("[in] 露着的上衣点",int(see.sum()),"/",NP)
for _ in range(3): s=see.copy(); np.logical_or.at(s,nb[:,0],see[nb[:,1]]); np.logical_or.at(s,nb[:,1],see[nb[:,0]]); see=s
k=see[q].any(1); np.savez(S+"topo_Shirt.npz",tri=q[k],uv=t["uv"][k],ao=t["ao"],utri=q[~k],uuv=t["uv"][~k]); print("[in] 上衣留下的面 %d / %d"%(k.sum(),len(k)),"%.0fs"%(time.time()-t0)); np.savez(S+"loops.npz",**L)
