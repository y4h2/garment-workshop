// 公主线连衣裙版型。单位米；片内坐标 y=0 是腰线、往上为正。改参数只改裁片，缝线关系不变。
// 量身（女模特，软尺绷直绕）：胸 94、腰 72.5、臀 98、上臂 29，腰线高 1.185，肩点半宽 0.18
export const BODY={B:.94,W:.725,H:.98,zw:1.185,hipY:-.25,bustY:.155};
export const PARAMS=[
 ["bust","胸围松量","cm",2,20,.5,7,"合身"],["waist","腰围松量","cm",1,24,.5,5,"合身"],["hip","臀围松量","cm",2,24,.5,8,"合身"],["dart","胸省大小","°",0,22,.5,13,"合身"],["split","公主线位置","cm",6,12,.1,9,"合身"],
 ["front","前裙长","cm",35,100,1,72,"裙摆"],["back","后裙长","cm",35,108,1,96,"裙摆"],["flare","摆的大小","°",0,24,.5,14,"裙摆"],["curve","前后过渡","",.5,3,.1,1.4,"裙摆"],
 ["neckD","领口深","cm",5,15,.5,9,"领口和肩"],["neckW","领口宽","cm",6.5,14,.1,8.5,"领口和肩"],["sharp","圆领到V领","%",0,100,5,0,"领口和肩"],["sp","肩宽","cm",32,42,.2,36.4,"领口和肩"],
 ["arm","袖窿深","cm",17,25,.2,19,"袖子"],["sleeve","袖长","cm",0,56,1,20,"袖子"],["cap","袖山高","cm",8,17,.2,14.4,"袖子"],["cuff","袖口宽","%",55,170,1,92,"袖子"]];
export const DEF=Object.fromEntries(PARAMS.map(p=>[p[0],p[6]]));
const V=(x,y)=>[x,y],sub=(a,b)=>[a[0]-b[0],a[1]-b[1]],len=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
export const plen=P=>{let s=0;for(let i=1;i<P.length;i++)s+=len(P[i],P[i-1]);return s};
const bez=(a,b,c,d,n=40)=>Array.from({length:n+1},(_,i)=>{const t=i/n,u=1-t;return[0,1].map(k=>u*u*u*a[k]+3*u*u*t*b[k]+3*u*t*t*c[k]+t*t*t*d[k])});
const rot=(v,a)=>[v[0]*Math.cos(a)-v[1]*Math.sin(a),v[0]*Math.sin(a)+v[1]*Math.cos(a)];
export function resample(P,n){const c=[0];for(let i=1;i<P.length;i++)c.push(c[i-1]+len(P[i],P[i-1]));const o=[];let j=0;for(let k=0;k<=n;k++){const s=c[c.length-1]*k/n;while(j<c.length-2&&c[j+1]<s)j++;const d=c[j+1]-c[j];o.push(lerp(P[j],P[j+1],d?(s-c[j])/d:0))}return o}
// 单调三次插值：给几个控制点，出顺滑的侧线
function pchip(X,Y){const n=X.length,h=[],d=[],m=Array(n).fill(0);for(let i=0;i<n-1;i++){h[i]=X[i+1]-X[i];d[i]=(Y[i+1]-Y[i])/h[i]}
 for(let i=1;i<n-1;i++)if(d[i-1]*d[i]>0){const a=2*h[i]+h[i-1],b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])}m[0]=d[0];m[n-1]=d[n-2];
 return x=>{let i=0;while(i<n-2&&x>X[i+1])i++;const t=(x-X[i])/h[i],t2=t*t,t3=t2*t;return Y[i]*(2*t3-3*t2+1)+h[i]*m[i]*(t3-2*t2+t)+Y[i+1]*(-2*t3+3*t2)+h[i]*m[i+1]*(t3-t2)}}
export function draft(q){
 const c=k=>q[k]/100,B=BODY,yh=B.hipY,yb=B.bustY,fl=Math.tan(q.flare*Math.PI/180);
 const qb=(B.B+c("bust"))/4,qw=(B.W+c("waist"))/4,qh=(B.H+c("hip"))/4,Bf=qb+.005,Bb=qb-.005,Wf=qw+.004,Wb=qw-.004,Hf=qh-.002,Hb=qh+.002,xb=c("split"),th=q.dart*Math.PI/180;
 const sx=c("sp")/2,nw=Math.min(c("neckW"),sx-.025),drop=(sx-.068)*Math.tan(18*Math.PI/180),sl=(sx>nw)?drop/(sx-.068):0;
 const yB=.392,yF=yB+.004+.12*Math.sin(th),spB=yB-drop,spF=yF-drop,hpsB=yB-(nw-.068)*sl,hpsF=yF-(nw-.068)*sl,yUA=Math.min(.23,Math.max(.12,spB-c("arm")));
 const Lf=c("front"),Lb=c("back"),L=f=>Lf+(Lb-Lf)*Math.pow(f*f*(3-2*f),q.curve/1.4);          // f：0 前中 … 1 后中
 const PH=[.2,.5,.8];
 // 一条竖向缝：腰以上 up 控制点，腰以下 腰→臀→按角度外放。返回 [下摆→腰, 腰→胸, 胸→顶]，按弧长取裙长
 function edge(pts,xw,xh,sgn,l){
  const all=pchip([yh-.02,yh,0,yb,pts[1]],[xh+sgn*fl*.004,xh,xw,pts[0],pts[2]]),up=all;
  const f=y=>{if(y>=yh)return all(y);const d=yh-y;return xh+sgn*fl*(d<.2?d*d/.4:d-.1)}; const P=[V(xw,0)];let s=0,y=0;const st=.004;
  while(s<l){y-=st;let p=V(f(y),y),d=len(p,P[P.length-1]);if(s+d>l)p=lerp(P[P.length-1],p,(l-s)/d);P.push(p);s+=d}
  return{low:P.reverse(),mid:Array.from({length:21},(_,i)=>V(up(yb*i/20),yb*i/20))}}
 function hemC(A,Z,wa,wz,la,lz){const an=(p,w)=>Math.atan2(p[0]-w[0],-(p[1]-w[1])),a0=an(A,wa),a1=an(Z,wz),r0=len(A,wa),r1=len(Z,wz);return Array.from({length:25},(_,i)=>{const t=i/24,w=lerp(wa,wz,t),l=L(la+(lz-la)*t),r=l*((r0/L(la))*(1-t)+(r1/L(lz))*t),a=a0+(a1-a0)*t;return V(w[0]+Math.sin(a)*r,w[1]-Math.cos(a)*r)})}
 const mir=P=>P.map(p=>V(-p[0],p[1])).reverse(),panels={};
 function block(front){
  const Q=front?{b:Bf,w:Wf,h:Hf,sp:spF,hps:hpsF,th:th,ph:PH[0],nd:c("neckD"),in:.022}:{b:Bb,w:Wb,h:Hb,sp:spB,hps:hpsB,th:.07,ph:PH[2],nd:.018,in:.012};
  const cut=(Q.b-Q.w),xw=xb-cut*.30,BP=V(xb,yb),depth=spB-yUA,xa=sx-Q.in,Pc=V(xa,Q.sp-.47*depth-(front?.12*Math.sin(th)*.4:0));
  const Ps=(()=>{const r=rot(sub(Pc,BP),-Q.th);return V(BP[0]+r[0],BP[1]+r[1])})(),UA=V(Q.b,yUA),SP=V(sx,Q.sp),HP=V(nw,Q.hps);
  const wl=xb+cut*.32,wr=wl+(Q.w-xw),sw=Q.h-xb,mid=(wl+wr)/2,hl=mid-sw/2,hr=mid+sw/2,D=Q.ph;                          // 侧片自己的坐标：腰和臀以中线对称
  const cE=edge([xb,Pc[1],Pc[0]],xw,xb,1,L(D)),sE=edge([xb,Ps[1],Ps[0]],wl,hl,-1,L(D)),ss=edge([Q.b,yUA+.1,Q.b],wr,hr,1,L(.5));
  const topC=bez(BP,V(BP[0]+(Pc[0]-BP[0])*.12,BP[1]+(Pc[1]-BP[1])*.42),V(Pc[0]-.035,Pc[1]-.006),Pc,20),topS=topC.map(p=>{const r=rot(sub(p,BP),-Q.th);return V(BP[0]+r[0],BP[1]+r[1])});
  const armU=bez(Pc,V(Pc[0]+.002,Pc[1]+.3*(SP[1]-Pc[1])),V(sx-.006,SP[1]-.35*(SP[1]-Pc[1])),SP),t=rot(V(.002,-1),-Q.th*.6),armL=bez(Ps,V(Ps[0]+t[0]*.035,Ps[1]+t[1]*.035),V(UA[0]-.05,UA[1]),UA);
  const nk=q.sharp/100,n0=V(0,Q.hps-Q.nd),neck=front?bez(HP,lerp(V(nw*.96,HP[1]-Q.nd*.62),lerp(HP,n0,.33),nk),lerp(V(nw*.62,n0[1]),lerp(HP,n0,.67),nk),n0,24):bez(HP,V(nw*.8,n0[1]+.002),V(nw*.4,n0[1]),n0,24);
  const cr=[...cE.low],N=front?"前":"后",k=front?"F":"B";
  const hemHalf=hemC(V(0,-L(front?0:1)),cE.low[0],V(0,0),V(xw,0),front?0:1,D);
  panels[k+"C"]={name:N+"中片",edges:{hem:[...mir(hemHalf).slice(0,-1),...hemHalf],pLowR:cE.low,pMidR:cE.mid,pTopR:topC,armR:armU,shR:[SP,HP],neck:[...neck.slice(0,-1),...mir(neck)],shL:[V(-nw,Q.hps),V(-sx,Q.sp)],armL:mir(armU),pTopL:mir(topC),pMidL:mir(cE.mid),pLowL:mir(cE.low)}};
  const side=cut2(ss.mid,yUA),hS=hemC(sE.low[0],ss.low[0],V(wl,0),V(wr,0),D,.5);
  const E={hem:hS,sLow:ss.low,sMid:side,arm:[...armL].reverse(),pTop:[...topS].reverse(),pMid:[...sE.mid].reverse(),pLow:[...sE.low].reverse()};
  const M={hem:mir(hS),pLow:mir(E.pLow),pMid:mir(E.pMid),pTop:mir(E.pTop),arm:mir(E.arm),sMid:mir(E.sMid),sLow:mir(E.sLow)};
  panels[k+"L"]={name:N+"侧片",edges:front?E:M};panels[k+"R"]={name:N+"侧片",edges:front?M:E};      // 后片转到背后，左右对调
  return plen(armU)+plen(armL);
 }
 function cut2(P){const f=pchip([0,yUA*.55,yUA],[P[0][0],P[0][0]+(P[20][0]-P[0][0])*.62,P[20][0]]);return Array.from({length:21},(_,i)=>V(f(yUA*i/20),yUA*i/20))}
 const af=block(true),ab=block(false);
 // 袖子：一整片，y=0 袖山顶，往下为负；前半在 +x
 const sl_=c("sleeve"),info={af,ab};
 if(sl_>.02){
  const ch=Math.min(c("cap"),.17),capf=(w,k)=>bez(V(0,0),V(w*(.42-k*.5),0),V(w*(.52-k),-ch),V(w,-ch));
  const solve=(t,k)=>{let a=.04,b=.4;for(let i=0;i<40;i++){const m=(a+b)/2;plen(capf(m,k))<t?a=m:b=m}return(a+b)/2};
  const wf=solve(af+.008,.05),wb=solve(ab+.010,-.03),S=Math.max(sl_,ch+.025),r=c("cuff"),taper=Math.min(1,Math.max(0,(S-ch)/.35)),need=(S<.2?.31:S<.3?.31-(S-.2)*.3:Math.max(.215,.28-(S-.3)*.26)),kw=Math.max(need/(wf+wb),r*(1-.22*taper)),xf=wf*kw,xk=-wb*kw,un=(a,b)=>[V(a,-ch),V(b,-S)];
  const cf=capf(wf,.05),cb=capf(wb,-.03).map(p=>V(-p[0],p[1]));
  const cuff=[V(xf,-S),V(xf*.5,-S-.004),V(xk*.5,-S-.004),V(xk,-S)];
  for(const s of["L","R"])panels["S"+s]=s=="L"?{name:"袖片",edges:{capB:[...cb].reverse(),capF:cf,unF:un(wf,xf),cuff,unB:[...un(-wb,xk)].reverse()}}:{name:"袖片",edges:{capF:mir(cf),capB:mir([...cb].reverse()),unB:mir([...un(-wb,xk)].reverse()),cuff:mir(cuff),unF:mir(un(wf,xf))}};
  info.bicep=wf+wb;info.cuff=xf-xk;info.S=S;info.R=(wf+wb)/(2*Math.PI)
 }
 for(const k in panels)if(k[0]!="S"&&k[1]!="C"){}                       // 侧片轮廓方向统一由网格那边处理
 const hem=["FC","FL","FR","BC","BL","BR"].reduce((s,k)=>s+plen(panels[k].edges.hem),0);
 info.size={胸围:4*qb*100,腰围:4*qw*100,臀围:4*qh*100,下摆围:hem*100,袖肥:(info.bicep||0)*100,袖窿:(af+ab)*100};
 return{panels,seams:seams(!!panels.SL),info};
}
// 缝线：[片, 边, 片, 边]。两条边都按各自走向，同向/反向由网格那边按 rev 处理
function seams(sl){const o=[];
 for(const k of["F","B"])for(const e of["Low","Mid","Top"]){const[a,b]=k=="F"?["L","R"]:["R","L"];o.push([k+"C","p"+e+"R",k+a,"p"+e]);o.push([k+"C","p"+e+"L",k+b,"p"+e])}
 for(const s of["L","R"])for(const e of["sLow","sMid"])o.push(["F"+s,e,"B"+s,e,0]);
 for(const s of["L","R"])o.push(["FC","sh"+(s=="L"?"R":"L"),"BC","sh"+s]);
 if(sl)for(const s of["L","R"])o.push(["S"+s,"unF","S"+s,"unB",1]);return o}
