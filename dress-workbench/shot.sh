# zsh shot.sh 输出前缀 'JS（可用 t=window.__t）' 角度…
T=$1; J=$2; shift 2; cat > $T.js <<JS
const fs=await import("node:fs/promises");const n="dress lab";const e=(await listTaskSpaces()).find(s=>s.name===n);const task=e?await useTaskSpace(n):await createTaskSpace(n);const p=task.page("p1");
if(!e||${RELOAD:-1}){await p.goto("${URL:-http://127.0.0.1:18787/}?"+Date.now());await p.waitForFunction(()=>window.__ready===true,undefined,{timeout:40000})}
console.log(JSON.stringify(await p.evaluate(async()=>{const t=window.__t,st=n=>{for(let i=0;i<n;i++)t.cl.step()};const r=await(async()=>{$J})();return r??t.cl.stats()})));
await new Promise(r=>setTimeout(r,500));
for(const a of [${(j:,:)@}]){const u=await p.evaluate(a=>{const t=window.__t,r=a*Math.PI/180;t.cam.position.set(Math.sin(r)*4,1.05,Math.cos(r)*4);t.oc.target.set(0,.86,0);t.oc.update();t.render();return document.querySelector("#v3 canvas").toDataURL("image/jpeg",.9)},a);await fs.writeFile("$T"+"_"+a+".jpg",Buffer.from(u.split(",")[1],"base64"))}
await p.screenshot({path:"$T.png"});
JS
sed -i '' "s#\"\$T_\"#\"$T\"+\"_\"#" $T.js; ego-browser nodejs < $T.js 2>&1 | grep -v '^$'
