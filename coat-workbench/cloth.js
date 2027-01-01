// 外套的实时布料。起点是 Blender 做好的站姿；改版型 = 按裁片上的比例改每条边的原长，布自己找新的平衡。
import {draft,seams,resample,plen} from "./draft.js";
const hyp=Math.hypot;
export const cfg={tack:1e-6,H:.028,sub:14,bend:.5,g:9.8,vis:.10,damp:3.5};
function delaunay(P){const n=P.length,pts=P.concat([[-50,-50],[50,-50],[0,80]]);let T=[mk(n,n+1,n+2)];
 function mk(a,b,c){const[ax,ay]=pts[a],[bx,by]=pts[b],[cx,cy]=pts[c],d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by)),A=ax*ax+ay*ay,B=bx*bx+by*by,C=cx*cx+cy*cy,x=(A*(by-cy)+B*(cy-ay)+C*(ay-by))/d,y=(A*(cx-bx)+B*(ax-cx)+C*(bx-ax))/d;return{a,b,c,x,y,r:(ax-x)**2+(ay-y)**2}}
 for(let i=0;i<n;i++){const p=pts[i],E=new Map,K=[];for(const t of T){if((p[0]-t.x)**2+(p[1]-t.y)**2<t.r*(1-1e-12)){for(const[u,v]of[[t.a,t.b],[t.b,t.c],[t.c,t.a]]){const k=v*1e5+u;E.has(k)?E.delete(k):E.set(u*1e5+v,[u,v])}}else K.push(t)}T=K;for(const[u,v]of E.values())T.push(mk(u,v,i))}
 return T.filter(t=>t.a<n&&t.b<n&&t.c<n).map(t=>[t.a,t.b,t.c])}
const inside=(q,B)=>{let c=false;for(let i=0,j=B.length-1;i<B.length;j=i++){const a=B[i],b=B[j];if(a[1]>q[1]!=b[1]>q[1]&&q[0]<(b[0]-a[0])*(q[1]-a[1])/(b[1]-a[1])+a[0])c=!c}return c};
const dseg=(q,a,b)=>{const x=b[0]-a[0],y=b[1]-a[1],t=Math.max(0,Math.min(1,((q[0]-a[0])*x+(q[1]-a[1])*y)/(x*x+y*y||1)));return hyp(a[0]+x*t-q[0],a[1]+y*t-q[1])};
function mvc(q,B){const n=B.length,w=new Float32Array(n);let s=0;const D=B.map(b=>[b[0]-q[0],b[1]-q[1]]),R=D.map(d=>hyp(d[0],d[1])),tn=D.map((d,i)=>{const e=D[(i+1)%n];return Math.tan(Math.atan2(d[0]*e[1]-d[1]*e[0],d[0]*e[0]+d[1]*e[1])/2)});for(let i=0;i<n;i++){w[i]=(tn[(i+n-1)%n]+tn[i])/R[i];s+=w[i]}for(let i=0;i<n;i++)w[i]/=s;return w}
const bound=(p,cnt)=>{const B=[],ix={};for(const[e,P]of Object.entries(p)){ix[e]=B.length;B.push(...resample(P,cnt[e]).slice(0,-1))}return[B,ix]};
// 裁片 → 粗网（一侧的平面网格；左右各用一份）。只在打包时跑，网页直接读结果
export function mesh(q){const d=draft(q),P=d.pan,H=cfg.H,cnt={},keys=Object.keys(P),N=(...e)=>Math.max(1,Math.round(Math.max(...e.map(plen))/H));for(const k of keys)cnt[k]={};
 for(const[a,e,b,f]of seams(q.pl))cnt[a][e]=cnt[b][f]=N(P[a][e],P[b][f]);
 for(const[S,C,D]of q.pl?[["SF","FC","FS"],["SB","BC","BS"]]:[["SF","F"],["SB","B"]]){cnt[C].arm=N(P[C].arm);if(D)cnt[D].arm=N(P[D].arm);cnt[S].cap=cnt[C].arm+(D?cnt[D].arm:0)}
 const pan={},flat=[],tri=[];let n=0;for(const k of keys){for(const e in P[k])cnt[k][e]??=N(P[k][e]);const[B,ix]=bound(P[k],cnt[k]),I=[],xs=B.map(b=>b[0]),ys=B.map(b=>b[1]);let r=0;
  for(let y=Math.min(...ys)+H/2;y<Math.max(...ys);y+=H*.866,r++)for(let x=Math.min(...xs)+(r%2?H/2:0);x<Math.max(...xs);x+=H){const p=[x,y];if(!inside(p,B))continue;let m=9;for(let i=0;i<B.length&&m>H*.6;i++)m=Math.min(m,dseg(p,B[i],B[(i+1)%B.length]));if(m>H*.6)I.push(p)}
  const Q=B.concat(I);for(let t of delaunay(Q)){const c=[0,1].map(j=>(Q[t[0]][j]+Q[t[1]][j]+Q[t[2]][j])/3);if(!inside(c,B))continue;const ar=(Q[t[1]][0]-Q[t[0]][0])*(Q[t[2]][1]-Q[t[0]][1])-(Q[t[1]][1]-Q[t[0]][1])*(Q[t[2]][0]-Q[t[0]][0]);if(Math.abs(ar)<1e-7)continue;if(ar<0)t=[t[0],t[2],t[1]];tri.push(...t.map(i=>i+n))}
  pan[k]={off:n,nb:B.length,n:Q.length,ix,cnt:cnt[k]};flat.push(...Q.flat());n+=Q.length}
 const ev=(k,e)=>{const p=pan[k],o=[];for(let i=0;i<=p.cnt[e];i++)o.push(p.off+(p.ix[e]+i)%p.nb);return o},pr=[],join=(a,b)=>a.forEach((x,i)=>pr.push([x,b[i]]));
 for(const[a,e,b,f,r]of seams(q.pl))join(ev(a,e),r?ev(b,f).reverse():ev(b,f));
 for(const[S,C,D]of q.pl?[["SF","FC","FS"],["SB","BC","BS"]]:[["SF","F"],["SB","B"]]){const arm=D?[...ev(D,"arm").slice(0,-1),...ev(C,"arm")]:ev(C,"arm");join(ev(S,"cap"),arm.reverse())}
 return{d,pan,n,flat,tri,pairs:pr,cb:ev(q.pl?"BC":"B","cb"),front:ev(q.pl?"FC":"F","front"),vent:ev(q.pl?"BC":"B","vent")}}
export class Coat{
 // G：打包好的底子 {q,pan,n,flat,tri,map,x,tack,...}；n 是一侧的点数，左右两侧排在一起共 2n
 constructor(G,sdf){Object.assign(this,G);this.sdf=sdf;this.N=2*G.n;this.flat0=Float32Array.from(G.flat);this.flat=this.flat0.slice();this.x0=Float32Array.from(G.x);this.x=this.x0.slice();this.v=new Float32Array(this.N*3);this.px=new Float32Array(this.N*3);
  const t=G.tri,T=[],bk=v=>{for(const k in G.pan)if(v>=G.pan[k].off&&v<G.pan[k].off+G.pan[k].n)return k[0]=="B"||k=="SF"};      // 平面图上都是逆时针；后片和袖前片穿到身上是翻过来的，三角形倒一下，整件的法线才都朝外
  for(const s of[0,1])for(let i=0;i<t.length;i+=3){const f=bk(t[i])!=!!s;T.push(t[i]+s*G.n,t[i+(f?2:1)]+s*G.n,t[i+(f?1:2)]+s*G.n)}this.T=Uint32Array.from(T);
  const d=draft(G.q);this.W={};for(const k in G.pan){const p=G.pan[k],[B]=bound(d.pan[k],p.cnt);this.W[k]=[];for(let i=p.nb;i<p.n;i++)this.W[k].push(mvc([G.flat[2*(p.off+i)],G.flat[2*(p.off+i)+1]],B))}
  this.rig();this.m=new Float32Array(this.N);const g=[0,0,0];for(let i=0;i<this.N;i++){const y=G.x[3*i+1],u=Math.max(0,Math.min(1,(y-1.25)/.11));this.m[i]=Math.min(.006+.054*u*u*(3-2*u),this.dist(this.x0,3*i,g))}      // 肩上有垫肩和胸衬：保留刚穿好时离身体的距离，不然整件往下塌 3 cm
  this.t=0}
 own(i){return i<this.n?i:i-this.n}
 fl(F,a,b){a=2*this.own(a);b=2*this.own(b);return hyp(F[a]-F[b],F[a+1]-F[b+1])}
 rig(){const M=this.map,T=this.T,E=new Map;for(let t=0;t<T.length;t+=3)for(let j=0;j<3;j++){const a=T[t+j],b=T[t+(j+1)%3],o=T[t+(j+2)%3],A=M[a],B=M[b],k=A<B?A*1e5+B:B*1e5+A;(E.get(k)||E.set(k,[]).get(k)).push([a,b,o])}
  this.es=[...E.values()];this.bs=this.es.filter(L=>L.length>1).map(L=>[L[0],L[1]]);const X=this.x0,D=(a,b)=>hyp(X[3*a]-X[3*b],X[3*a+1]-X[3*b+1],X[3*a+2]-X[3*b+2]);
  this.ea=Uint32Array.from(this.es,L=>M[L[0][0]]);this.eb=Uint32Array.from(this.es,L=>M[L[0][1]]);this.e0=Float32Array.from(this.ea,(a,i)=>D(a,this.eb[i]));this.ba=Uint32Array.from(this.bs,b=>M[b[0][2]]);this.bb=Uint32Array.from(this.bs,b=>M[b[1][2]]);this.b0=Float32Array.from(this.ba,(a,i)=>D(a,this.bb[i]));this.ta=Uint32Array.from(this.tack,t=>M[t[0]]);this.tb=Uint32Array.from(this.tack,t=>M[t[1]]);this.t0=Float32Array.from(this.ta,(a,i)=>D(a,this.tb[i]));
  this.s0=.005;this.el=this.elen(this.flat0);this.bl=this.blen(this.flat0);this.er=this.e0.slice();this.br=this.b0.slice()}
 elen(F){return Float32Array.from(this.es,L=>L.reduce((s,e)=>s+this.fl(F,e[0],e[1]),0)/L.length)}
 blen(F){return Float32Array.from(this.bs,([p,q])=>{const M=this.map,l=(this.fl(F,p[0],p[1])+this.fl(F,q[0],q[1]))/2,f=e=>{const a=this.fl(F,e[0],e[2]),b=this.fl(F,e[1],e[2]),u=(a*a-b*b+l*l)/(2*l);return[u,Math.sqrt(Math.max(1e-9,a*a-u*u))]},A=f(p),B=f(M[p[0]]==M[q[0]]?q:[q[1],q[0],q[2]]);return hyp(A[0]-B[0],A[1]+B[1])})}
 set(q){const d=this.d=draft(q);for(const k in this.pan){const p=this.pan[k],[B]=bound(d.pan[k],p.cnt);B.forEach((b,i)=>{this.flat[2*(p.off+i)]=b[0];this.flat[2*(p.off+i)+1]=b[1]});this.W[k].forEach((w,j)=>{let x=0,y=0;for(let i=0;i<w.length;i++){x+=w[i]*B[i][0];y+=w[i]*B[i][1]}const o=2*(p.off+p.nb+j);this.flat[o]=x;this.flat[o+1]=y})}
  const e=this.elen(this.flat),b=this.blen(this.flat);for(let i=0;i<e.length;i++)this.er[i]=this.e0[i]*e[i]/this.el[i];for(let i=0;i<b.length;i++)this.br[i]=this.b0[i]*b[i]/this.bl[i];this.t=0;return d}
 dist(X,i,g){const S=this.sdf,s=S.s,n=S.n,q=S.a,gx=(X[i]-S.lo[0])/s,gy=(X[i+1]-S.lo[1])/s,gz=(X[i+2]-S.lo[2])/s,a=gx|0,b=gy|0,c=gz|0;if(gx<0||gy<0||gz<0||a>=n[0]-1||b>=n[1]-1||c>=n[2]-1)return 1;
  const W=n[0],Z=W*n[1],o=a+b*W+c*Z,u=gx-a,v=gy-b,w=gz-c,c00=q[o]*(1-u)+q[o+1]*u,c10=q[o+W]*(1-u)+q[o+W+1]*u,c01=q[o+Z]*(1-u)+q[o+Z+1]*u,c11=q[o+Z+W]*(1-u)+q[o+Z+W+1]*u,e0=c00*(1-v)+c10*v,e1=c01*(1-v)+c11*v;
  g[0]=((q[o+1]-q[o])*(1-v)+(q[o+W+1]-q[o+W])*v)*(1-w)+((q[o+Z+1]-q[o+Z])*(1-v)+(q[o+Z+W+1]-q[o+Z+W])*v)*w;g[1]=(c10-c00)*(1-w)+(c11-c01)*w;g[2]=e1-e0;return(e0*(1-w)+e1*w)*1e-4}
 step(dt=1/60){const X=this.x,P=this.px,V=this.v,M=this.map,n=this.N,h=dt/cfg.sub,al=2e-8/(h*h),be=Math.pow(10,-4.6-2.4*cfg.bend)/(h*h),da=Math.exp(-h*cfg.damp),g=[0,0,0];this.t+=dt;
  for(let s=0;s<cfg.sub;s++){
   for(let i=0;i<n;i++){if(M[i]!=i)continue;const j=3*i;for(let k=0;k<3;k++){V[j+k]*=da;P[j+k]=X[j+k]}V[j+1]-=cfg.g*h;const sp=hyp(V[j],V[j+1],V[j+2]);if(sp>3){const q=3/sp;V[j]*=q;V[j+1]*=q;V[j+2]*=q}X[j]+=V[j]*h;X[j+1]+=V[j+1]*h;X[j+2]+=V[j+2]*h}
   for(let pass=0;pass<3;pass++){const A=pass==0?this.ba:pass==1?this.ta:this.ea,B=pass==0?this.bb:pass==1?this.tb:this.eb,R=pass==0?this.br:pass==1?this.t0:this.er,c=pass==0?be:pass==1?(this.q.db?cfg.tack:1e-5)/(h*h):al;for(let e=0;e<A.length;e++){const a=3*A[e],b=3*B[e],dx=X[b]-X[a],dy=X[b+1]-X[a+1],dz=X[b+2]-X[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-9,q=(l-R[e])/(l*(2+c));X[a]+=dx*q;X[a+1]+=dy*q;X[a+2]+=dz*q;X[b]-=dx*q;X[b+1]-=dy*q;X[b+2]-=dz*q}}
   for(let e=0;e<this.ta.length;e++){const a=3*this.ta[e],b=3*this.tb[e];this.dist(X,a,g);const l=hyp(g[0],g[1],g[2]);if(l<1e-6)continue;const u=g[0]/l,v=g[1]/l,w=g[2]/l,q=(this.s0-(X[a]-X[b])*u-(X[a+1]-X[b+1])*v-(X[a+2]-X[b+2])*w)/2;if(q<=0)continue;X[a]+=u*q;X[a+1]+=v*q;X[a+2]+=w*q;X[b]-=u*q;X[b+1]-=v*q;X[b+2]-=w*q}      // 叠门和后开衩：左片始终压在右片外面
   for(let i=0;i<n;i++){if(M[i]!=i)continue;const j=3*i,d=this.dist(X,j,g);if(d>=this.m[i])continue;const l=hyp(g[0],g[1],g[2])||1,p=this.m[i]-d,a=g[0]/l,b=g[1]/l,c=g[2]/l;X[j]+=a*p;X[j+1]+=b*p;X[j+2]+=c*p;const rx=X[j]-P[j],ry=X[j+1]-P[j+1],rz=X[j+2]-P[j+2],rn=rx*a+ry*b+rz*c,tx=rx-rn*a,ty=ry-rn*b,tz=rz-rn*c,tl=hyp(tx,ty,tz),f=tl>1e-9?Math.min(1,.5*p/tl+.03):0;X[j]-=tx*f;X[j+1]-=ty*f;X[j+2]-=tz*f}
   for(let i=0;i<n;i++){if(M[i]!=i)continue;const j=3*i;for(let k=0;k<3;k++)V[j+k]=(X[j+k]-P[j+k])/h}
   if(cfg.vis)for(let e=0;e<this.ea.length;e++){const a=3*this.ea[e],b=3*this.eb[e];for(let k=0;k<3;k++){const q=(V[b+k]-V[a+k])*cfg.vis;V[a+k]+=q;V[b+k]-=q}}}
  for(let i=0;i<n;i++)if(M[i]!=i)for(let k=0;k<3;k++)X[3*i+k]=X[3*M[i]+k]}
 reset(){this.x.set(this.x0);this.v.fill(0);this.t=0}
 // 每个点的朝向（法线、顺着衣服往下的方向、两者叉乘），细网靠它跟着转。缝口两侧并成的那个点只有一套朝向，两片才不会错开
 frames(X,O=new Float32Array(this.N*9)){const T=this.T,M=this.map,n=this.N,N=new Float32Array(n*3),U=new Float32Array(n*3),ea=this.ea,eb=this.eb;
  if(!this.wa){const X0=this.x0,w=(a,b)=>{const x=Math.max(-1,Math.min(1,X0[3*a]/.08))*.7;return(X0[3*b]-X0[3*a])*x-(X0[3*b+1]-X0[3*a+1])};this.wa=Float32Array.from(ea,(a,e)=>w(a,eb[e]));this.wb=Float32Array.from(eb,(b,e)=>w(b,ea[e]))}
  for(let t=0;t<T.length;t+=3){const i=3*M[T[t]],j=3*M[T[t+1]],k=3*M[T[t+2]],ax=X[j]-X[i],ay=X[j+1]-X[i+1],az=X[j+2]-X[i+2],bx=X[k]-X[i],by=X[k+1]-X[i+1],bz=X[k+2]-X[i+2],nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;N[i]+=nx;N[i+1]+=ny;N[i+2]+=nz;N[j]+=nx;N[j+1]+=ny;N[j+2]+=nz;N[k]+=nx;N[k+1]+=ny;N[k+2]+=nz}
  for(let e=0;e<ea.length;e++){const a=3*ea[e],b=3*eb[e],p=this.wa[e],q=this.wb[e];for(let z=0;z<3;z++){const d=X[b+z]-X[a+z];U[a+z]+=p*d;U[b+z]-=q*d}}
  const nrm=A=>{for(let i=0;i<A.length;i+=3){const l=hyp(A[i],A[i+1],A[i+2])||1;A[i]/=l;A[i+1]/=l;A[i+2]/=l}};nrm(N);nrm(U);
  for(let k=0;k<2;k++){const Q=N.slice(),V=U.slice();for(let e=0;e<ea.length;e++){const a=3*ea[e],b=3*eb[e];for(let z=0;z<3;z++){N[a+z]+=.5*Q[b+z];N[b+z]+=.5*Q[a+z];U[a+z]+=.5*V[b+z];U[b+z]+=.5*V[a+z]}}nrm(N);nrm(U)}      // 抹平两遍
  for(let i=0;i<n;i++){const o=9*i,m=3*M[i];if(M[i]!=i){for(let z=0;z<9;z++)O[o+z]=O[3*m+z];continue}const a=N[m],b=N[m+1],c=N[m+2];let x=U[m],y=U[m+1],z=U[m+2];const d=x*a+y*b+z*c;x-=a*d;y-=b*d;z-=c*d;const l=hyp(x,y,z)||1;x/=l;y/=l;z/=l;O[o]=a;O[o+1]=b;O[o+2]=c;O[o+3]=x;O[o+4]=y;O[o+5]=z;O[o+6]=b*z-c*y;O[o+7]=c*x-a*z;O[o+8]=a*y-b*x}return O}
 stats(){let mv=0,mx=0,st=0,sp=0;for(let i=0;i<this.N;i++){const d=hyp(...[0,1,2].map(k=>this.x[3*i+k]-this.x0[3*i+k]));mv+=d;mx=Math.max(mx,d)}for(let e=0;e<this.ea.length;e++){if(this.er[e]<.004)continue;const a=3*this.ea[e],b=3*this.eb[e];st+=Math.abs(hyp(this.x[a]-this.x[b],this.x[a+1]-this.x[b+1],this.x[a+2]-this.x[b+2])/this.er[e]-1)}let k=0;for(let i=0;i<this.N;i++)if(this.map[i]==i){sp+=this.v[3*i]**2+this.v[3*i+1]**2+this.v[3*i+2]**2;k++}return{moveAvgMm:+(1e3*mv/this.N).toFixed(1),moveMaxMm:+(1e3*mx).toFixed(1),stretch:+(100*st/this.ea.length).toFixed(2),speed:+Math.sqrt(sp/k).toFixed(4)}}
}
