import {draft,DEF} from "../draft.js";import {Cloth,cfg} from "../sim.js";import fs from "fs";
const J=JSON.parse(fs.readFileSync(new URL("../data/sdf.json",import.meta.url))),b=fs.readFileSync(new URL("../data/sdf.bin",import.meta.url));J.a=new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
cfg.bend=+process.argv[2];cfg.sub=+process.argv[3];cfg.vis=+process.argv[4];const c=new Cloth(J);c.build(draft(DEF));let o=process.argv.slice(2)+": ";for(let f=0;f<=420;f++){c.step();if(f>160&&f%40==0){const s=c.stats();o+=f+" v"+s.speed+" 伸"+s.avgStretch+" | "}}console.log(o);
