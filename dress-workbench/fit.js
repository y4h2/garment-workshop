// 松紧：每个点量两件事。s = 布横着被绷长了多少（0.03 就是 3%），g = 布离皮肤多远（米）。两页共用，不依赖 three，测试里也能跑。
// 只看横向（绕身体一圈的方向）：斜着被扯是布正常的垂坠，竖着被拉长一点是自重，都不算紧；全算进去的话，放松了的衣服反而最红。
// c 要有 x / map / es / er / flat / pan / sdf；up：距离场是 Blender 的坐标（z 朝上）；skin：模拟时布垫在皮肤外多出来的厚度，算之前先扣掉，不然细袖子会显得很紧；turn(k)：这片在平面图上是横放的
const hyp=Math.hypot;
export const LIM={tight:[.015,.055],loose:[.035,.09]};
export class Fit{
 constructor(c,tri,{up=0,skin=0,turn=()=>false}={}){const M=c.map,n=this.n=M.length,ix=new Map;Object.assign(this,{c,es:c.es,up,skin,F:tri});this.T=Uint32Array.from(tri,i=>M[i]);this.E=new Uint32Array(tri.length);this.own=c.own?i=>c.own(i):i=>i;
  c.es.forEach((L,e)=>{const a=M[L[0][0]],b=M[L[0][1]];ix.set(a<b?a*1e5+b:b*1e5+a,e)});for(let t=0;t<tri.length;t+=3)for(let j=0;j<3;j++){const a=this.T[t+j],b=this.T[t+(j+1)%3];this.E[t+j]=ix.get(a<b?a*1e5+b:b*1e5+a)}
  this.keys=Object.keys(c.pan);this.kid=new Uint8Array(n);for(let i=0;i<n;i++){const o=this.own(i);this.kid[i]=this.keys.findIndex(k=>o>=c.pan[k].off&&o<c.pan[k].off+c.pan[k].n)}this.turn=this.keys.map(turn);
  for(const k of["s","g","w","b"])this[k]=new Float32Array(n);this.P=new Float32Array(3*n)}
 dist(x,y,z){const S=this.c.sdf,s=S.s,n=S.n,D=S.a,gx=(x-S.lo[0])/s,gy=((this.up?-z:y)-S.lo[1])/s,gz=((this.up?y:z)-S.lo[2])/s,a=Math.floor(gx),b=Math.floor(gy),c=Math.floor(gz);if(a<0||b<0||c<0||a>=n[0]-1||b>=n[1]-1||c>=n[2]-1)return .2;
  const W=n[0],Z=W*n[1],u=gx-a,v=gy-b,w=gz-c,o=a+b*W+c*Z,f=o=>(D[o]*(1-u)+D[o+1]*u)*(1-v)+(D[o+W]*(1-u)+D[o+W+1]*u)*v;return(f(o)*(1-w)+f(o+Z)*w)*1e-4}
 run(){const{c,T,E,F,s,g,w,b,n,P,skin,own,kid,turn}=this,X=c.x,R=c.er,M=c.map,H=c.flat,l2=(P,a,b)=>(P[3*a]-P[3*b])**2+(P[3*a+1]-P[3*b+1])**2+(P[3*a+2]-P[3*b+2])**2;s.fill(0);w.fill(0);
  for(let i=0;i<n;i++){if(M[i]!=i)continue;const x=X[3*i],y=X[3*i+1],z=X[3*i+2];let d=this.dist(x,y,z),k=0,a=0,e=0,f=0;if(skin){k=skin*Math.min(1,Math.max(0,2-d/.012));if(k){const h=.006;a=this.dist(x+h,y,z)-d;e=this.dist(x,y+h,z)-d;f=this.dist(x,y,z+h)-d;k/=hyp(a,e,f)||1}d-=skin}g[i]=Math.max(0,d);P[3*i]=x-a*k;P[3*i+1]=y-e*k;P[3*i+2]=z-f*k}
  for(let t=0;t<T.length;t+=3){const i=T[t],j=T[t+1],k=T[t+2],p=R[E[t]],q=R[E[t+1]],r=R[E[t+2]],u=(p*p+r*r-q*q)/(2*p),v2=r*r-u*u;if(p<.004||!(v2>1.6e-5))continue;      // 原长拼出来的三角形（第一条边放平）对比现在的
   const v=Math.sqrt(v2),a=2*own(F[t]),d=2*own(F[t+1]),e=2*own(F[t+2]),fx=H[d]-H[a],fy=H[d+1]-H[a+1],l=hyp(fx,fy)||1,m=(fx*(H[e+1]-H[a+1])-fy*(H[e]-H[a])<0?-1:1)/l;
   const[o,z]=turn[kid[F[t]]]?[fy/l,fx*m]:[fx/l,-fy*m],st=Q=>{const A=l2(Q,i,j),C=l2(Q,i,k),B=(A+C-l2(Q,j,k))/2,xx=A/(p*p),xy=(B/p-xx*u)/v,yy=(C-2*u*B/p+u*u*xx)/v2;return Math.sqrt(Math.max(0,xx*o*o+2*xy*o*z+yy*z*z))-1},q2=skin?Math.min(st(P),st(X)):st(X),ar=p*v;      // 扣皮肤厚度只许让数字变小：两腿之间左右两点往相反方向扣，会凭空多出拉伸
   for(const y of[i,j,k]){s[y]+=q2*ar;w[y]+=ar}}
  for(let i=0;i<n;i++)if(M[i]==i&&w[i])s[i]/=w[i];
  for(let z=0;z<3;z++)for(const A of[s,g]){w.fill(1);b.set(A);for(let e=0;e<c.ea.length;e++){const i=c.ea[e],j=c.eb[e];b[i]+=A[j];b[j]+=A[i];w[i]++;w[j]++}for(let i=0;i<n;i++)A[i]=b[i]/w[i]}      // 抹平三遍，不然一格一格的
  for(let i=0;i<n;i++)if(M[i]!=i){s[i]=s[M[i]];g[i]=g[M[i]]}return this}
 // 裁片上的一点 → 三角形和重心坐标
 find(k,x,y){const{F,own,c}=this,H=c.flat,K=this.keys.indexOf(k);let best=null,bm=-.25;for(let t=0;t<F.length;t+=3){if(this.kid[F[t]]!=K)continue;const a=2*own(F[t]),b=2*own(F[t+1]),d=2*own(F[t+2]),x0=H[a],y0=H[a+1],x1=H[b]-x0,y1=H[b+1]-y0,x2=H[d]-x0,y2=H[d+1]-y0,D=x1*y2-x2*y1;if(!D)continue;const v=((x-x0)*y2-x2*(y-y0))/D,w=(x1*(y-y0)-(x-x0)*y1)/D,m=Math.min(v,w,1-v-w);if(m>bm){bm=m;best=[t,1-v-w,v,w];if(m>=0)break}}return best}
 // 一条射线 → 打中的第一个三角形
 ray(O,D){const{T}=this,X=this.c.x;let best=null,bt=1e9;for(let t=0;t<T.length;t+=3){const a=3*T[t],b=3*T[t+1],c=3*T[t+2],ax=X[b]-X[a],ay=X[b+1]-X[a+1],az=X[b+2]-X[a+2],bx=X[c]-X[a],by=X[c+1]-X[a+1],bz=X[c+2]-X[a+2],px=D.y*bz-D.z*by,py=D.z*bx-D.x*bz,pz=D.x*by-D.y*bx,d=ax*px+ay*py+az*pz;if(Math.abs(d)<1e-12)continue;
  const sx=O.x-X[a],sy=O.y-X[a+1],sz=O.z-X[a+2],u=(sx*px+sy*py+sz*pz)/d;if(u<0||u>1)continue;const qx=sy*az-sz*ay,qy=sz*ax-sx*az,qz=sx*ay-sy*ax,v=(D.x*qx+D.y*qy+D.z*qz)/d;if(v<0||u+v>1)continue;const r=(bx*qx+by*qy+bz*qz)/d;if(r>0&&r<bt){bt=r;best=[t,1-u-v,u,v]}}return best}
 mix(A,h,k=1,o=0,I=this.F){return h[1]*A[k*I[h[0]]+o]+h[2]*A[k*I[h[0]+1]+o]+h[3]*A[k*I[h[0]+2]+o]}
}
