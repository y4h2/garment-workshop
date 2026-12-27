# 袖口离肩多远（沿手臂），每个动作取若干帧。python -I cuffchk.py <目录>
import numpy as np,sys
for k in("idle","walk","run"):
    d=np.load(f"{sys.argv[1]}/sim_{k}.npz",allow_pickle=True); B=[str(b) for b in d["bones"]]; P=d["pose"]; A=d["arm"]; S=d["Shirt"]
    for s in("Left","Right"):
        i,j,h=[next(n for n,b in enumerate(B) if b.endswith(s+x)) for x in("Arm","ForeArm","Hand")]; o=[]
        for f in range(0,len(S),max(1,len(S)//6)):
            q=[P[f][n][:3,3] for n in(i,j,h)]; L1=np.linalg.norm(q[1]-q[0]); L2=np.linalg.norm(q[2]-q[1]); u=(q[2]-q[1])/L2; w=S[f]-q[1]; t=w@u; r=np.linalg.norm(w-t[:,None]*u,axis=1); a=(t>-.02)&(r<.09)&(t<L2+.1); o.append(round(100*float(L1+np.quantile(t[a],.98)),1) if a.any() else 0)
        print(k,s,"臂长 %.1f"%(100*(L1+L2)),"袖口到",o)
