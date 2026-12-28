// Drawing helpers shared with ../animation (same art style).
// Character rigs, drawn after the reference avatars. Every function returns an SVG string.
// Pose fields: bl blink 0-1, lk [x,y] gaze, lid lowered eyes 0-1, joy happy closed eyes, m mouth open 0-1,
// mood "happy"|"sad", tilt head degrees, bob, L/R arm = [elbowX, elbowY, handX, handY, fingers?]
const O="#2a1a2e",SK="#fef2de",SKD="#ecdcc3";
const K=(t,a,b)=>{t=Math.min(1,Math.max(0,(t-a)/(b-a)));return t*t*(3-2*t)},mix=(a,b,k)=>a+(b-a)*k;
const p=(d,f="none",w=13,s=O,x="")=>`<path d="${d}" fill="${f}" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const ci=(x,y,r,f,x2="")=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${x2}/>`;
const el=(x,y,a,b,f,x2="")=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${x2}/>`;
const re=(x,y,w,h,f,r=0,x2="")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${x2}/>`;
const OL=(w=10)=>`stroke="${O}" stroke-width="${w}"`;
const g=(tr,s)=>`<g transform="${tr}">${s}</g>`;
const flower=(x,y,s=1,c="#fbc33c",w="#fff")=>g(`translate(${x} ${y}) scale(${s})`,[0,1,2,3,4].map(i=>{const a=i*1.2566-1.57;return ci(Math.cos(a)*15,Math.sin(a)*15,13,w)}).join("")+ci(0,0,10,c));
const eye=(x,y,rx,ry,o,side,lash)=>{const [dx,dy]=o.lk||[0,0];
 if(o.joy)return p(`M${x-rx} ${y+8}Q${x} ${y-ry*.9} ${x+rx} ${y+8}`,"none",11);
 if(o.bl>.5)return p(`M${x-rx} ${y+4}Q${x} ${y+ry*.55} ${x+rx} ${y+4}`,"none",11)+(lash?p(`M${x+side*rx} ${y+4}l${side*14} -4`,"none",8):"");
 const h=ry*(1-.38*(o.lid||0)),X=x+dx,Y=y+dy+(ry-h)*.9;
 return el(X,Y,rx,h,O)+`<path d="M${X-rx*.72} ${Y+h*.45}Q${X} ${Y+h*.25} ${X+rx*.72} ${Y+h*.45}Q${X} ${Y+h*1.25} ${X-rx*.72} ${Y+h*.45}Z" fill="#7a4320"/>`+ci(X-rx*.3,Y-h*.4,rx*.38,"#fff")+ci(X+rx*.42,Y+h*.36,rx*.18,"#fff")
 +(lash?p(`M${X+side*rx*.5} ${Y-h*.8}Q${X+side*rx*1.1} ${Y-h*.7} ${X+side*rx*1.45} ${Y-h*1.02}`,"none",9):"")
 +(o.lid>.3?p(`M${X-rx*1.1} ${Y-h*.72}Q${X} ${Y-h*1.12} ${X+rx*1.1} ${Y-h*.72}`,"none",10):"")};
const mouth=(x,y,w,h,o,teeth)=>{const m=o.m||0;
 if(m<.08)return o.mood=="sad"?p(`M${x-w*.5} ${y+h*.42}Q${x} ${y+h*.05} ${x+w*.5} ${y+h*.42}`,"none",10):p(`M${x-w*.7} ${y+4}Q${x} ${y+h*.62} ${x+w*.7} ${y+4}`,"none",10);
 const H=h*(.35+.65*m),W=w*(o.mood=="sad"?.68:.9+.1*m);
 return`<path d="M${x-W} ${y}Q${x} ${y+8} ${x+W} ${y}C${x+W*.95} ${y+H*.8} ${x+W*.45} ${y+H} ${x} ${y+H}C${x-W*.45} ${y+H} ${x-W*.95} ${y+H*.8} ${x-W} ${y}Z" fill="#6b1f33"/>`+(teeth?`<path d="M${x-W*.88} ${y+3}Q${x} ${y+9} ${x+W*.88} ${y+3}L${x+W*.8} ${y+H*.25}Q${x} ${y+H*.34} ${x-W*.8} ${y+H*.25}Z" fill="#fff"/>`:"")+el(x,y+H*.86,W*.5,H*.2,"#f07b86")+p(`M${x-W} ${y}Q${x} ${y+8} ${x+W} ${y}C${x+W*.95} ${y+H*.8} ${x+W*.45} ${y+H} ${x} ${y+H}C${x-W*.45} ${y+H} ${x-W*.95} ${y+H*.8} ${x-W} ${y}Z`,"none",9)};
const arm=(sx,sy,a,w=28)=>{if(!a)return"";const[ex,ey,hx,hy,f]=a,an=Math.atan2(hy-ey,hx-ex);
 return p(`M${sx} ${sy}Q${ex} ${ey} ${hx} ${hy}`,"none",w)+ci(hx,hy,w*1.05,O)+(f?[-.62,0,.62].map(d=>p(`M${hx} ${hy}L${hx+Math.cos(an+d)*w*2.1} ${hy+Math.sin(an+d)*w*2.1}`,"none",w*.48)).join(""):"")};
const cheeks=(x,y,d,r=38)=>el(x-d,y,r,r*.48,"#f6aa9d",'opacity=".85"')+el(x+d,y,r,r*.48,"#f6aa9d",'opacity=".85"')+p(`M${x-d-14} ${y-2}l14 -5M${x+d-14} ${y-2}l14 -5`,"none",6,"#fcd3ca");
const freck=(x,y,d)=>[[-15,16],[11,18],[0,0]].map(([a,b])=>ci(x-d+a,y+b,4.5,"#d9905c")+ci(x+d-a,y+b,4.5,"#d9905c")).join("");
const tears=(x,y,o)=>o.tear?ci(x,y+o.tear*70,9,"#7cc7ee",`stroke="#fff" stroke-width="3"`):"";

const blk=(t,s)=>((t+s)%3.3)<.14?1:0,br=(t,s=0)=>Math.sin(t*2.1+s)*4;
const cam=(cx,cy,z,s,ay=960)=>g(`translate(540 ${ay}) scale(${z}) translate(${-cx} ${-cy})`,s);
const cloud=(x,y,s,c="#fff",o=.9)=>g(`translate(${x} ${y}) scale(${s})`,`<g opacity="${o}">`+el(0,0,120,38,c)+ci(-45,-25,45,c)+ci(25,-38,58,c)+"</g>");
const plant=(x,y,s,t)=>g(`translate(${x} ${y}) scale(${s})`,[-52,-26,0,26,52].map((a,i)=>g(`rotate(${a+Math.sin(t*1.3+i)*2.5})`,p("M0 0C-38 -70 -30 -150 0 -200C30 -150 38 -70 0 0Z",i%2?"#3f9c5a":"#57b56b",9)+p("M0 -10L0 -150","none",5,"#2c7a45"))).join("")+p("M-55 -8L55 -8L40 85L-40 85Z","#d9693f",10));
const planks=(c,d,n=9)=>re(-300,-300,1700,2400,c)+Array.from({length:n+6},(_,i)=>re(-300+i*130,-300,6,2400,d)).join("");
const win=(x,y,w,h,sky,t)=>re(x,y,w,h,sky,8,OL(14))+ci(x+w*.6,y+h*.62,34,"#fff0c0")+p(`M${x+w/2} ${y}V${y+h}M${x} ${y+h/2}H${x+w}`,"none",11)+[0,1].map(i=>{const k=Math.sin(t*1.5+i)*16,X=i?x+w+24:x-24,q=i?-1:1;return p(`M${X} ${y-30}L${X+q*w*.42} ${y-30}Q${X+q*(w*.38+k)} ${y+h*.5} ${X+q*(w*.2+k*1.6)} ${y+h+56}L${X-q*8} ${y+h+56}Z`,"#ee6c5c",10)+p(`M${X+q*30} ${y-20}Q${X+q*(34+k*.5)} ${y+h*.5} ${X+q*(20+k)} ${y+h+40}`,"none",7,"#cd4c43")}).join("")+p(`M${x-50} ${y-32}H${x+w+50}`,"none",16);
const fan=(x,y,t)=>p(`M${x} ${y}V${y-250}`,"none",24)+p(`M${x} ${y}V${y-250}`,"none",8,"#7fb6c9")+p(`M${x-75} ${y}Q${x} ${y-40} ${x+75} ${y}Z`,"#7fb6c9",11)+ci(x,y-340,112,"#d8eef2",OL(12))+g(`translate(${x} ${y-340}) rotate(${t*560%360})`,[0,120,240].map(a=>g(`rotate(${a})`,el(0,-52,30,48,"#4a9db8",'opacity=".75"'))).join(""))+[72,38].map(r=>`<circle cx="${x}" cy="${y-340}" r="${r}" fill="none" stroke="${O}" stroke-width="4" opacity=".6"/>`).join("")+ci(x,y-340,18,"#ffd46a",OL(8));
const trike=(x,y,t)=>g(`translate(${x} ${y+Math.sin(t*26)*2})`,p("M-20 -60L150 -80L250 -60","none",30)+p("M-20 -60L150 -80L250 -60","none",12,"#5b6b7a")+p("M190 -150L262 -20M190 -150L150 -175","none",22)+p("M60 -120C60 -165 160 -165 185 -120L170 -88L70 -88Z","#4a7fc4",11)+[-10,265].map(X=>ci(X,0,58,"#4a3a48",OL(13))+ci(X,0,28,"#d5dde3",OL(8))).join("")+p("M-270 -20L-290 -190L-235 -330L-30 -330L-10 -20Z","#ee6c5c",13)+p("M-252 -190L-215 -300L-60 -300L-55 -190Z","#d8f0f2",9)+p("M-275 -110L-20 -110","none",12,"#ffd46a")+p("M-310 -340L10 -340L200 -315","none",26)+p("M-310 -340L10 -340L200 -315","none",10,"#ffd46a")+ci(-150,0,58,"#4a3a48",OL(13))+ci(-150,0,28,"#d5dde3",OL(8))+flower(-150,-60,1.1)+ci(228,-165,20,"#fff3b0",OL(8)));
const bag=(x,y)=>p(`M${x-38} ${y-150}V${y-195}H${x+38}V${y-150}`,"none",14)+re(x-85,y-150,170,150,"#8f6bb0",18,OL(12))+p(`M${x-45} ${y-145}V${y-5}M${x+45} ${y-145}V${y-5}`,"none",11,"#ffd46a");
const house=(x,y,s)=>g(`translate(${x} ${y}) scale(${s})`,re(-260,-330,520,330,"#fbe0b4",0,OL(13))+p("M-320 -320L-210 -500L210 -500L320 -320Z","#c9553f",13)+[-180,-90,0,90,180].map(X=>p(`M${X} -490L${X*1.35} -330`,"none",7,"#9d3b2c")).join("")+re(-190,-250,150,130,"#ffe59a",6,OL(11))+p("M-115 -250V-120M-190 -185H-40","none",8)+re(50,-265,120,265,"#8a4a2b",6,OL(11))+ci(148,-130,8,"#ffd46a"));
const palm=(x,y,s,t)=>g(`translate(${x} ${y}) scale(${s})`,p("M-14 0Q-4 -200 30 -400L52 -395Q24 -200 26 0Z","#a9764a",10)+[-160,-115,-70,-25,20].map((a,i)=>g(`translate(40 -400) rotate(${a+Math.sin(t*1.2+i)*3})`,p("M0 0Q80 -50 190 20Q90 10 0 0Z","#4fae66",9))).join(""));
const steam=(x,y,t)=>[0,1,2].map(i=>{const u=(t*.45+i/3)%1;return`<path d="M${x-40+i*40} ${y-u*130}q-22 -28 0 -56t0 -56" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity="${(Math.sin(u*3.14)*.75).toFixed(2)}"/>`}).join("");
const table=(y,c="#c9793f")=>re(-300,y,1700,46,c,0,OL(13))+re(-300,y+46,1700,900,"#fef2de")+Array.from({length:18},(_,i)=>re(-300+i*96,y+52,48,900,"#ee6c5c",0,'opacity=".28"')).join("")+[1,2,3,4,5].map(i=>re(-300,y+46+i*96-40,1700,48,"#ee6c5c",0,'opacity=".22"')).join("");
const plate=(x,y,f)=>el(x,y,105,26,"#fff",OL(10))+(f?p(`M${x-62} ${y-6}C${x-55} ${y-72} ${x+55} ${y-72} ${x+62} ${y-6}Z`,"#fffaf0",9)+el(x+58,y-10,26,12,"#a5552d",OL(6)):"");
const spark=(x,y,k)=>k<=0||k>=1?"":[0,1,2,3,4,5,6,7].map(i=>{const a=i*.785;return p(`M${x+Math.cos(a)*(50+k*60)} ${y+Math.sin(a)*(50+k*60)}L${x+Math.cos(a)*(75+k*95)} ${y+Math.sin(a)*(75+k*95)}`,"none",11*(1-k)+2,"#fff")}).join("");
const flags=(y,sag,t,o=0)=>{const C=["#ee6c5c","#ffd46a","#3fb0a6","#4a7fc4","#f09bb0"],Y=x=>y+sag*(1-((x-540)/800)**2);return p(`M-260 ${Y(-260)}Q540 ${y+sag*2} 1340 ${Y(1340)}`,"none",7)+Array.from({length:15},(_,i)=>{const x=-240+i*110,q=Math.sin(t*4+i)*14;return p(`M${x} ${Y(x)}L${x+78} ${Y(x+78)}L${x+39+q} ${Y(x)+95}Z`,C[(i+o)%5],8)}).join("")};
const wrap=x=>{if(x.length<=25)return[x];const w=x.split(" ");let best,bd=1e9;for(let i=1;i<w.length;i++){const a=w.slice(0,i).join(" "),b=w.slice(i).join(" "),d=Math.max(a.length,b.length);if(d<bd){bd=d;best=[a,b]}}return best};
const txt=(x,y,s,fs,f="#fff",o=1)=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="Baloo2" font-weight="800" font-size="${fs}" fill="${f}" stroke="${O}" stroke-width="${fs*.24}" stroke-linejoin="round" paint-order="stroke" opacity="${o}">${s}</text>`;
