// 裁片 → 三角网格 → 缝合 → 垂坠（XPBD，小步长）。改版型时网格的连接关系不变，只改每条边的原长，衣服当场跟着变。
import {resample,plen} from "./draft.js";
const H=.024,hyp=Math.hypot;
export const cfg={H,sub:18,bend:.6,vis:.08};
function delaunay(P){                                                  // Bowyer–Watson
 const n=P.length,pts=P.concat([[-50,-50],[50,-50],[0,80]]);let T=[mk(n,n+1,n+2)];
 function mk(a,b,c){const[ax,ay]=pts[a],[bx,by]=pts[b],[cx,cy]=pts[c],d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by)),A=ax*ax+ay*ay,B=bx*bx+by*by,C=cx*cx+cy*cy,x=(A*(by-cy)+B*(cy-ay)+C*(ay-by))/d,y=(A*(cx-bx)+B*(ax-cx)+C*(bx-ax))/d;return{a,b,c,x,y,r:(ax-x)**2+(ay-y)**2}}
 for(let i=0;i<n;i++){const p=pts[i],E=new Map,K=[];for(const t of T){if((p[0]-t.x)**2+(p[1]-t.y)**2<t.r*(1-1e-12)){for(const[u,v]of[[t.a,t.b],[t.b,t.c],[t.c,t.a]]){const k=v*1e5+u;E.has(k)?E.delete(k):E.set(u*1e5+v,[u,v])}}else K.push(t)}T=K;for(const[u,v]of E.values())T.push(mk(u,v,i))}
 return T.filter(t=>t.a<n&&t.b<n&&t.c<n).map(t=>[t.a,t.b,t.c])}
const inside=(q,B)=>{let c=false;for(let i=0,j=B.length-1;i<B.length;j=i++){const a=B[i],b=B[j];if(a[1]>q[1]!=b[1]>q[1]&&q[0]<(b[0]-a[0])*(q[1]-a[1])/(b[1]-a[1])+a[0])c=!c}return c};
const dseg=(q,a,b)=>{const x=b[0]-a[0],y=b[1]-a[1],t=Math.max(0,Math.min(1,((q[0]-a[0])*x+(q[1]-a[1])*y)/(x*x+y*y||1)));return hyp(a[0]+x*t-q[0],a[1]+y*t-q[1])};
function mvc(q,B){const n=B.length,w=new Float32Array(n);let s=0;const D=B.map(b=>[b[0]-q[0],b[1]-q[1]]),R=D.map(d=>hyp(d[0],d[1])),tn=D.map((d,i)=>{const e=D[(i+1)%n];return Math.tan(Math.atan2(d[0]*e[1]-d[1]*e[0],d[0]*e[0]+d[1]*e[1])/2)});for(let i=0;i<n;i++){w[i]=(tn[(i+n-1)%n]+tn[i])/R[i];s+=w[i]}for(let i=0;i<n;i++)w[i]/=s;return w}
const bound=(p,cnt)=>{const B=[],ix={};for(const[e,P]of Object.entries(p.edges)){ix[e]=B.length;B.push(...resample(P,cnt[e]).slice(0,-1))}return[B,ix]};
const ell=(a,rx,rz)=>1/hyp(Math.cos(a)/rx,Math.sin(a)/rz);
export class Cloth{
 constructor(sdf){this.sdf=sdf;this.g=9.8;this.R=.75}
 build(d){                                                             // 新网格，从围着身体的裁片开始缝
  this.d=d;const cnt={},P=d.panels;this.keys=Object.keys(P);for(const k of this.keys)cnt[k]={};
  for(const[a,e,b,f]of d.seams)cnt[a][e]=cnt[b][f]=Math.max(1,Math.round(Math.max(plen(P[a].edges[e]),plen(P[b].edges[f]))/H));
  if(P.SL)for(const s of["L","R"]){const op={L:"R",R:"L"}[s];for(const[k,c]of[["F","capF"],["B","capB"]]){const up=Math.max(1,Math.round(plen(P[k+"C"].edges["arm"+op])/H)),lo=Math.max(1,Math.round(plen(P[k+s].edges.arm)/H));cnt[k+"C"]["arm"+(k=="F"?op:s)]=up;cnt[k+s].arm=lo;cnt["S"+s][c]=up+lo}}
  this.pan={};let n=0;const tri=[],off={};
  for(const k of this.keys){const p=P[k];for(const e in p.edges)cnt[k][e]??=Math.max(1,Math.round(plen(p.edges[e])/H));
   const[B,ix]=bound(p,cnt[k]),I=[],xs=B.map(b=>b[0]),ys=B.map(b=>b[1]);let r=0;
   for(let y=Math.min(...ys)+H/2;y<Math.max(...ys);y+=H*.866,r++)for(let x=Math.min(...xs)+(r%2?H/2:0);x<Math.max(...xs);x+=H){const q=[x,y];if(!inside(q,B))continue;let m=9;for(let i=0;i<B.length&&m>H*.6;i++)m=Math.min(m,dseg(q,B[i],B[(i+1)%B.length]));if(m>H*.6)I.push(q)}
   const Q=B.concat(I),nb=B.length;for(const t of delaunay(Q)){const c=[(Q[t[0]][0]+Q[t[1]][0]+Q[t[2]][0])/3,(Q[t[0]][1]+Q[t[1]][1]+Q[t[2]][1])/3];if(!inside(c,B))continue;let[a,b,e]=t;const ar=(Q[b][0]-Q[a][0])*(Q[e][1]-Q[a][1])-(Q[b][1]-Q[a][1])*(Q[e][0]-Q[a][0]);if(Math.abs(ar)<1e-7)continue;if(ar<0!=(k[0]=="S"))[b,e]=[e,b];tri.push([a+n,b+n,e+n])}
   this.pan[k]={off:n,nb,n:Q.length,ix,cnt:cnt[k],w:I.map(q=>mvc(q,B))};n+=Q.length}
  this.n=n;this.tri=new Uint32Array(tri.flat());this.flat=new Float32Array(n*2);this.fillFlat(d);
  const ev=(k,e)=>{const p=this.pan[k],o=[];for(let i=0;i<=p.cnt[e];i++)o.push(p.off+(p.ix[e]+i)%p.nb);return o};this.ev=ev;const pr=[];
  const join=(a,b)=>{for(let i=0;i<a.length;i++)if(a[i]!=b[i])pr.push([a[i],b[i]])};
  this.place();const near=(a,b)=>{const D=(u,v)=>hyp(...[0,1,2].map(c=>this.x[3*u+c]-this.x[3*v+c]));return D(a[0],b[0])+D(a.at(-1),b.at(-1))<=D(a[0],b.at(-1))+D(a.at(-1),b[0])?b:[...b].reverse()};
  for(const[a,e,b,f]of d.seams){const u=ev(a,e),v=ev(b,f);join(u,near(u,v))}
  if(P.SL)for(const s of["L","R"]){const op={L:"R",R:"L"}[s];for(const[k,c]of[["F","capF"],["B","capB"]]){let cap=ev("S"+s,c);const pt=this.at(cap[0])[1]<this.at(cap.at(-1))[1];if(pt)cap.reverse();             // 山顶 → 腋下
     let up=ev(k+"C","arm"+(k=="F"?op:s));if(this.at(up[0])[1]<this.at(up.at(-1))[1])up.reverse();let lo=ev(k+s,"arm");if(this.at(lo[0])[1]<this.at(lo.at(-1))[1])lo.reverse();join(cap.slice(0,up.length),up);join(cap.slice(up.length-1),lo)}}
  this.pairs=pr;this.welded=false;this.t=0;this.map=Uint32Array.from({length:n},(_,i)=>i);this.rig();this.gap=9}
 at(i){return[this.flat[2*i],this.flat[2*i+1]]}
 fillFlat(d){for(const k of this.keys){const p=this.pan[k],[B]=bound(d.panels[k],p.cnt),o=p.off;B.forEach((b,i)=>{this.flat[2*(o+i)]=b[0];this.flat[2*(o+i)+1]=b[1]});p.w.forEach((w,j)=>{let x=0,y=0;for(let i=0;i<w.length;i++){x+=w[i]*B[i][0];y+=w[i]*B[i][1]}const q=2*(o+p.nb+j);this.flat[q]=x;this.flat[q+1]=y})}}
 place(){                                                              // 裁片等长地弯在身体外面：腰以上竖直，往下按角度张开（不拉伸）
  const x=this.x=new Float32Array(this.n*3),zc=.045,A={FC:0,FL:52,FR:-52,BL:128,BR:-128,BC:180},q=this.d.info;
  for(const k of this.keys){const p=this.pan[k];if(k[0]=="S"){const s=k[1]=="L"?1:-1,R=Math.max(.058,q.R*1.03),c=Math.SQRT1_2;for(let i=p.off;i<p.off+p.n;i++){const[u,v]=this.at(i),a=u*1/R,l=-v-.004,h=R*Math.cos(a),f=R*Math.sin(a)*(s>0?1:-1);x[3*i]=s*(.163+c*l+c*h);x[3*i+1]=1.435-c*l+c*h;x[3*i+2]=.016+f*(1)}continue}
   const a=A[k]*Math.PI/180,nx=Math.sin(a),nz=Math.cos(a),r=ell(Math.PI/2-a,.185,.155),mid=k[1]=="C"?0:(()=>{let m=0;for(const e of["pMid","sMid"]){m+=this.at(this.ev_(k,k[0]&&e))[0]/2}return m})(),ty=nz,tx=-nx;
   for(let i=p.off;i<p.off+p.n;i++){let[u,v]=this.at(i);u-=mid;let y,o=0;if(v>=0)y=v;else{const t=-v,s=.12,m=.30;y=0;let e=t<s?t*t/(2*s)*m:(t-s/2)*m;o=e;y=-Math.sqrt(Math.max(0,1-m*m*Math.min(1,t/s)**2))*t}
    x[3*i]=nx*(r+o)+nz*u;x[3*i+1]=1.185+y;x[3*i+2]=nz*(r+o)-nx*u+zc}}}
 ev_(k,e){const p=this.pan[k];return p.off+(p.ix[e]+(p.cnt[e]>>1))%p.nb}
 rig(){                                                                // 约束：边长 + 抗弯（相邻两三角的对角点）
  const M=this.map,n=this.n,T=this.tri,E=new Map;this.v=new Float32Array(n*3);this.px=new Float32Array(n*3);
  for(let t=0;t<T.length;t+=3)for(let j=0;j<3;j++){const a=T[t+j],b=T[t+(j+1)%3],o=T[t+(j+2)%3],A=M[a],B=M[b],k=A<B?A*1e5+B:B*1e5+A;(E.get(k)||E.set(k,[]).get(k)).push([a,b,o])}
  const st=[],bd=[];for(const L of E.values()){st.push(L[0]);if(L.length>1)bd.push([L[0],L[1]])}
  this.ea=Uint32Array.from(st,e=>M[e[0]]);this.eb=Uint32Array.from(st,e=>M[e[1]]);this.es=[...E.values()];this.bs=bd;this.ba=Uint32Array.from(bd,b=>M[b[0][2]]);this.bb=Uint32Array.from(bd,b=>M[b[1][2]]);this.rest()}
 fl(a,b){return hyp(this.flat[2*a]-this.flat[2*b],this.flat[2*a+1]-this.flat[2*b+1])}
 rest(){this.er=Float32Array.from(this.es,L=>L.reduce((s,e)=>s+this.fl(e[0],e[1]),0)/L.length);
  this.br=Float32Array.from(this.bs,([p,q])=>{const l=(this.fl(p[0],p[1])+this.fl(q[0],q[1]))/2,f=e=>{const a=this.fl(e[0],e[2]),b=this.fl(e[1],e[2]),u=(a*a-b*b+l*l)/(2*l);return[u,Math.sqrt(Math.max(1e-9,a*a-u*u))]},A=f(p),Bq=f(this.map[p[0]]==this.map[q[0]]?q:[q[1],q[0],q[2]]);return hyp(A[0]-Bq[0],A[1]+Bq[1])})}
 morph(d){                                                             // 版型改了：同一张网，换原长。网格被拉得太变形、或加减袖子时返回 false（要重新缝）
  if(!!d.panels.SL!=!!this.d.panels.SL)return false;this.d=d;this.fillFlat(d);let hi=0;for(const k of this.keys)for(const[e,P]of Object.entries(d.panels[k].edges)){const s=plen(P)/this.pan[k].cnt[e]/H;hi=Math.max(hi,this.pan[k].cnt[e]>3?s:0)}this.rest();this.awake=1.6;return hi<1.45}
 weld(){const M=this.map,f=i=>{while(M[i]!=i)i=M[i];return i};for(const[a,b]of this.pairs){const A=f(a),B=f(b);if(A!=B)M[Math.max(A,B)]=Math.min(A,B)}for(let i=0;i<this.n;i++)M[i]=f(i);
  const c=new Float32Array(this.n),s=new Float32Array(this.n*3);for(let i=0;i<this.n;i++){const m=M[i];c[m]++;for(let k=0;k<3;k++)s[3*m+k]+=this.x[3*i+k]}for(let i=0;i<this.n;i++)if(M[i]==i)for(let k=0;k<3;k++)this.x[3*i+k]=s[3*i+k]/c[i];this.welded=true;this.rig()}
 body(X,i,m){                                                          // 距离场推出身体，带摩擦
  const S=this.sdf,s=S.s,n=S.n,D=S.a,gx=(X[i]-S.lo[0])/s,gy=(-X[i+2]-S.lo[1])/s,gz=(X[i+1]-S.lo[2])/s,a=gx|0,b=gy|0,c=gz|0;if(gx<0||gy<0||gz<0||a>=n[0]-1||b>=n[1]-1||c>=n[2]-1)return;
  const W=n[0],WW=W*n[1],o=a+b*W+c*WW,u=gx-a,v=gy-b,w=gz-c,q=(k)=>D[k];
  const c00=q(o)*(1-u)+q(o+1)*u,c10=q(o+W)*(1-u)+q(o+W+1)*u,c01=q(o+WW)*(1-u)+q(o+WW+1)*u,c11=q(o+WW+W)*(1-u)+q(o+WW+W+1)*u,e0=c00*(1-v)+c10*v,e1=c01*(1-v)+c11*v,d=(e0*(1-w)+e1*w)*1e-4;if(d>=m)return;
  let dx=((q(o+1)-q(o))*(1-v)+(q(o+W+1)-q(o+W))*v)*(1-w)+((q(o+WW+1)-q(o+WW))*(1-v)+(q(o+WW+W+1)-q(o+WW+W))*v)*w,dy=(c10-c00)*(1-w)+(c11-c01)*w,dz=e1-e0,l=hyp(dx,dy,dz)||1,p=m-d;dx/=l;dy/=l;dz/=l;
  X[i]+=dx*p;X[i+2]-=dy*p;X[i+1]+=dz*p;const P=this.px,nx=dx,ny=dz,nz=-dy,rx=X[i]-P[i],ry=X[i+1]-P[i+1],rz=X[i+2]-P[i+2],rn=rx*nx+ry*ny+rz*nz,tx=rx-rn*nx,ty=ry-rn*ny,tz=rz-rn*nz,tl=hyp(tx,ty,tz),f=tl>1e-9?Math.min(1,.45*p/tl+.02):0;X[i]-=tx*f;X[i+1]-=ty*f;X[i+2]-=tz*f}
 step(dt=1/60){
  const X=this.x,P=this.px,Vv=this.v,M=this.map,n=this.n,N=cfg.sub,h=dt/N,ea=this.ea,eb=this.eb,er=this.er,ba=this.ba,bb=this.bb,br=this.br,g=this.welded?Math.min(1,this.t/.25)*this.g:0,al=3e-8/(h*h)*1e0,be=Math.pow(10,-4.2-2.6*cfg.bend)/(h*h),damp=Math.exp(-h*(this.welded?2.2:9));
  this.t+=dt;const ks=this.welded?0:Math.min(1,.02+this.t*.5);
  for(let s=0;s<N;s++){
   for(let i=0;i<n;i++){if(M[i]!=i)continue;const j=3*i;for(let k=0;k<3;k++){Vv[j+k]*=damp;P[j+k]=X[j+k]}Vv[j+1]-=g*h;const sp=hyp(Vv[j],Vv[j+1],Vv[j+2]);if(sp>4){const q=4/sp;Vv[j]*=q;Vv[j+1]*=q;Vv[j+2]*=q}X[j]+=Vv[j]*h;X[j+1]+=Vv[j+1]*h;X[j+2]+=Vv[j+2]*h}
   for(let pass=0;pass<2;pass++){const A=pass?ea:ba,B=pass?eb:bb,R=pass?er:br,c=pass?al:be;for(let e=0;e<A.length;e++){const a=3*A[e],b=3*B[e],dx=X[b]-X[a],dy=X[b+1]-X[a+1],dz=X[b+2]-X[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-9,q=(l-R[e])/(l*(2+c*(pass?1:1)));X[a]+=dx*q;X[a+1]+=dy*q;X[a+2]+=dz*q;X[b]-=dx*q;X[b+1]-=dy*q;X[b+2]-=dz*q}}
   if(!this.welded)for(const[u,v]of this.pairs){const a=3*u,b=3*v;for(let k=0;k<3;k++){const q=(X[b+k]-X[a+k])*.5*Math.min(1,ks*.12);X[a+k]+=q;X[b+k]-=q}}
   for(let i=0;i<n;i++)if(M[i]==i)this.body(X,3*i,.008);
   for(let i=0;i<n;i++){if(M[i]!=i)continue;const j=3*i;for(let k=0;k<3;k++)Vv[j+k]=(X[j+k]-P[j+k])/h}
   if(cfg.vis)for(let e=0;e<ea.length;e++){const a=3*ea[e],b=3*eb[e];for(let k=0;k<3;k++){const q=(Vv[b+k]-Vv[a+k])*cfg.vis;Vv[a+k]+=q;Vv[b+k]-=q}}}
  if(!this.welded){let m=0;for(const[u,v]of this.pairs)m=Math.max(m,hyp(X[3*u]-X[3*v],X[3*u+1]-X[3*v+1],X[3*u+2]-X[3*v+2]));this.gap=m;if(m<.006||this.t>2.5){this.gapAtWeld=m;this.weld();this.t=0}}}
 out(){const X=this.x,M=this.map;for(let i=0;i<this.n;i++)if(M[i]!=i){const a=3*i,b=3*M[i];X[a]=X[b];X[a+1]=X[b+1];X[a+2]=X[b+2]}return X}
 stats(){let s=0,mx=0;for(let e=0;e<this.ea.length;e++){const a=3*this.ea[e],b=3*this.eb[e],r=hyp(this.x[a]-this.x[b],this.x[a+1]-this.x[b+1],this.x[a+2]-this.x[b+2])/this.er[e]-1;s+=Math.abs(r);mx=Math.max(mx,r)}let sp=0;for(let i=0;i<this.v.length;i++)sp+=this.v[i]**2;return{n:this.n,tri:this.tri.length/3,avgStretch:+(100*s/this.ea.length).toFixed(2),maxStretch:+(100*mx).toFixed(1),speed:+Math.sqrt(3*sp/this.v.length).toFixed(4),gap:this.gapAtWeld}}
}
