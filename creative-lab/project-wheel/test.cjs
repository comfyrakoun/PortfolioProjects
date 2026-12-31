const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const vm=require("node:vm");
const html=readFileSync(__dirname+"/index.html","utf8");
const ctx={module:{exports:{}}};
vm.runInNewContext(html.match(/<script id="project-core">([\s\S]*?)<\/script>/)[1],ctx);
const F=ctx.module.exports;
for(const list of F.catalog){
 assert.equal(list.length,100);
 assert.equal(new Set(list.map(x=>x.id)).size,100);
 assert.equal(new Set(list.map(x=>x.name.toLowerCase())).size,100);
 assert(list.every(x=>x.id&&!x.id.includes("-")&&x.name));
}
let count=0;
for(let i=0;i<100;i++)for(let j=0;j<100;j++)for(let k=0;k<100;k++){
 const b=F.brief([i,j,k],"test");assert(b.title && b.pitch && b.mvp && b.method && b.metric && b.demo);
 assert.equal(b.id,F.catalog[0][i].id+"-"+F.catalog[1][j].id+"-"+F.catalog[2][k].id);
 count++;
}
assert.equal(count,1000000); // Distinct IDs proven from independent unique delimiter-free component IDs.
for(let i=0;i<1000;i++){
 const a=F.roll("seed-"+i),b=F.roll("seed-"+i);
 assert.deepEqual(a,b);assert(a.every(n=>Number.isInteger(n)&&n>=0&&n<100));
}
for(let i=0;i<100;i++)for(let current of [0,125.7,17000.2,-5]){
 const r=F.rotationTarget(i,100,current,2);assert(r>=current+720-1e-8);
 const d=((r+(i+.5)*3.6)%360+360)%360;assert(Math.min(d,360-d)<1e-8);
}
for(let bad of [null,[0,0],[100,0,0],[-1,0,0],[0,.5,0]])assert.throws(()=>F.brief(bad),/valid wheel indices/);
assert(F.asText(F.brief([2,3,2],"test")).includes("racecar-optimize-ml"));
console.log("PASS: 100 unique items per wheel, 1,000,000 complete uniquely identified briefs, 1,000 deterministic seed checks, 400 pointer alignment checks, 5 invalid-index checks.");
