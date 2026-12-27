# zsh anim.sh 输出前缀 成品id：走、跑、待机各 4 帧（侧前/后）
T=$1; cat > $T.js <<JS
const fs=await import("node:fs/promises");const task=await useTaskSpace("dress lab");const p=task.page("p1");await p.evaluate(async id=>{await window.__show(id)},"$2");
for(const [c,a,n] of [["walk",40,4],["run",40,4],["run",160,4],["idle",20,1]])for(let i=0;i<n;i++){const u=await p.evaluate(([c,a,i])=>window.__pose(c,a,i),[c,a,i/n+.06]);await fs.writeFile("$T"+"_"+c+a+"_"+i+".jpg",Buffer.from(u.split(",")[1],"base64"))}
JS
ego-browser nodejs < $T.js 2>&1 | grep -v '^$' | head -8
