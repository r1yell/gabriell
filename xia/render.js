// node render.js still <outdir> 1,5,12   or   node render.js video <outdir>
const {chromium}=require("playwright"),fs=require("fs"),path=require("path");
const [,,mode,out,times]=process.argv,FPS=24,N=Math.floor(require("./timeline.js").DUR*FPS),W=4;
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();
const list=mode=="still"?times.split(",").map(t=>[+t,`t${t}.jpg`]):Array.from({length:N},(_,i)=>[i/FPS,`f${String(i).padStart(5,0)}.jpg`]);
await Promise.all(Array.from({length:mode=="still"?1:W},async(_,w)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on("pageerror",e=>console.log("ERR",e.message));
 await p.goto("file://"+path.join(__dirname,"index.html"));await p.evaluate(()=>{document.body.className="r";return document.fonts.load('800 60px Baloo2')});
 for(let i=w;i<list.length;i+=mode=="still"?1:W){await p.evaluate(t=>draw(t),list[i][0]);await p.screenshot({path:path.join(out,list[i][1]),type:"jpeg",quality:93})}}));
await b.close()})();
