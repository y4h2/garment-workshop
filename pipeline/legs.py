# 跑步时两腿交错，两个膝盖之间只剩 2 cm，大衣前襟夹在中间推不出去：两条大腿各往外张 deg 度，脚反着转回来保持放平。
# 骨头和裤子一起动（裤子按站姿的高度从胯往下渐变），别的衣服不动，后面 coat_in 会按新的腿位推。
import numpy as np
sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
def rot(a,t): a=a/np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def about(R,p): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@p; return M
def spread(P,pants,idle,bones,parents,rest,arm,deg):
    # P：骨架坐标里的姿势 (帧,骨,4,4)；pants：裤子在胯部坐标里的循环；rest：静止骨头（同一套胯部坐标）；arm：骨架的缩放和朝向
    nm=[str(b).split(":")[-1] for b in bones]; pr=[str(b).split(":")[-1] for b in parents]; ix={b:i for i,b in enumerate(nm)}; h=ix["Hips"]; A=arm.copy(); A[:3,3]=0; Ai=np.linalg.inv(A); hr=rest[h]; G=pants.astype(float).copy()
    def under(b,top):
        while b:
            if b==top: return True
            b=pr[ix[b]] if b in ix else ""
        return False
    W=np.einsum("ij,fbjk->fbik",A,P); O=W.copy(); zc=idle[(abs(idle[:,0])<.012),2].min()       # 裆底高度
    for s,side in((1,"Left"),(-1,"Right")):
        up,ft=ix[side+"UpLeg"],ix[side+"Foot"]; R=rot(np.array([0,1.,0]),-s*np.radians(deg)); w=sm((zc+.12-idle[:,2])/.20)*np.where(idle[:,2]>zc-.02,sm(abs(idle[:,0])/.06),1.)*(idle[:,0]*s>0)
        for f in range(len(P)):
            H=hr@np.linalg.inv(W[f,h]); D=about(R,(H@W[f,up])[:3,3]); Dw=np.linalg.inv(H)@D@H
            for b in nm:
                if under(b,side+"UpLeg"): O[f,ix[b]]=Dw@W[f,ix[b]]
            q=(H@O[f,ft])[:3,3]; Fw=np.linalg.inv(H)@about(R.T,q)@H
            for b in nm:
                if under(b,side+"Foot"): O[f,ix[b]]=Fw@O[f,ix[b]]
            x=pants[f].astype(float); G[f]+=((x@D[:3,:3].T+D[:3,3])-x)*w[:,None]
    return np.einsum("ij,fbjk->fbik",Ai,O),G.astype(np.float32)
