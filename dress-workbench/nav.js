// 两个页面共用的顶栏。cur：正在看哪件；hash()：这件现在的参数；pick(k)：能在本页换的就换并返回 true，不能换就跳到另一页
const G=[["dress","Dress","连衣裙","ワンピース"],["fitted","Fitted coat","收腰大衣","ウエストシェイプコート"],["flared","Flared coat","大摆大衣","フレアコート"],["straight","Straight coat","直筒大衣","ストレートコート"],["suit","Suit jacket","西服","ジャケット"]],W={share:["Share","分享","共有"],done:["Copied","已复制","コピー済み"],lang:["Language","语言","言語"],items:["Garments","衣服","服"]};
const store={get(k){try{return sessionStorage.getItem("g:"+k)||""}catch{return""}},set(k,v){try{sessionStorage.setItem("g:"+k,v)}catch{}}};
export const saved=store.get;
export function nav({page,cur,LANG,LANGS,STATIC,hash,link,pick,note}){
 const el=document.querySelector("#nav"),L=["en","zh","ja"].indexOf(LANG),root=page=="dress"?"./":"../",mk=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e},keep=()=>{const h=hash();if(h!=null)store.set(cur,h)};
 const q=new URLSearchParams(location.search).get("lang"),url=(k,h)=>{const u=new URL(k=="dress"?root:root+"coat/",location.href);if(q)u.searchParams.set("lang",q);u.hash=h||(k=="dress"?"":"c="+k);return u.href};
 const brand=mk("a","brand","Garment Workshop");brand.href=root;const items=mk("nav","items");items.setAttribute("aria-label",W.items[L]);
 for(const g of G){if(!STATIC&&g[0]!=cur)continue;const a=mk("a","",g[1+L]);a.dataset.k=g[0];a.href=url(g[0]);items.append(a)}      // 本机只开连衣裙时没有大衣页，不放链接
 const go=(e,k)=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;e.preventDefault();if(k==cur)return;keep();if(!pick?.(k,store.get(k)))location.href=url(k,store.get(k))};
 items.onclick=e=>{const a=e.target.closest("a");if(a)go(e,a.dataset.k)};brand.onclick=e=>go(e,"dress");
 const tools=mk("div","tools"),sel=mk("select"),code=mk("a","","GitHub"),b=mk("button","",W.share[L]);sel.setAttribute("aria-label",W.lang[L]);for(const l in LANGS){const o=mk("option","",LANGS[l]);o.value=l;o.lang=l;o.selected=l==LANG;sel.append(o)}
 sel.onchange=()=>{const u=new URL(location.href);u.searchParams.set("lang",sel.value);u.hash=hash()??location.hash;location.href=u.href};
 code.href="https://github.com/y4h2/garment-workshop";code.target="_blank";code.rel="noopener";b.type="button";b.setAttribute("aria-live","polite");let t;
 b.onclick=async()=>{const u=link();try{await navigator.clipboard.writeText(u);b.textContent=W.done[L];note(true);clearTimeout(t);t=setTimeout(()=>b.textContent=W.share[L],1800)}catch{note(false,u)}};
 tools.append(sel,code,b);el.replaceChildren(brand,items,tools);
 const mark=k=>{cur=k;for(const a of items.children){const on=a.dataset.k==k;if(on){a.setAttribute("aria-current","page");items.scrollTo({left:a.offsetLeft-items.offsetLeft-(items.clientWidth-a.offsetWidth)/2})}else a.removeAttribute("aria-current")}};mark(cur);return{mark,name:k=>G.find(g=>g[0]==k)[1+L]}}
