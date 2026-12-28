const NAME={x:["Xia","#ffb3c4"],l:["Lola Mariam","#d9c2ff"],m:["Aling Marsing","#ffc58a"],a:["Anak","#ffe08a"],h:["Asawa","#9fd4ff"]};
function talk(t,w){for(const c of CUES)if(c.w==w&&t>=c.a&&t<c.b){const i=(t-c.a)*24|0,q=k=>+(c.e[k]||0);return Math.min(1,(q(i-1)+2*q(i)+q(i+1))/34)}return 0}
const SUBS=CUES.flatMap(c=>c.s.map(([x,a,b],i)=>({x,a,b:i<c.s.length-1?b:b+.25,w:c.w})));
function frame(t){t=Math.max(0,Math.min(DUR-.001,t));TT=t;let k=SCENES.findIndex(s=>t<s.a+s.d);const s=SCENES[k],u=t-s.a;
 const hard=["ring","balita","lapida"].includes(s.id),nh=k+1<SCENES.length&&["ring","balita","lapida"].includes(SCENES[k+1].id);
 const f=Math.max(hard?0:1-K(u,0,.35),nh?0:k==SCENES.length-1?K(u,s.d-1,s.d-.1):K(u,s.d-.35,s.d));
 const c=SUBS.find(q=>t>=q.a&&t<q.b);let sub="";
 if(c){const l=wrap(c.x),m=Math.max(...l.map(x=>x.length)),fs=m>29?56:64;sub=g(`translate(540 1530) scale(${.92+.08*K(t,c.a,c.a+.12)})`,(c.w!="n"?txt(0,-(l.length-1)*37-72,NAME[c.w][0],42,NAME[c.w][1]):"")+l.map((x,j)=>txt(0,(j-(l.length-1)/2)*74+10,x,fs)).join(""))}
 const ti=k==0?K(u,.15,.6)*(1-K(u,2.7,3.2)):0;
 return DEFS+S[s.id](u,s.L,s.d)+re(0,0,1080,1920,"url(#vg)")+(ti?`<g opacity="${ti}">`+txt(540,210,"Pangarap Natin, Lola",88,"#ffd46a")+txt(540,290,"Kwento ni Xia",52)+"</g>":"")+sub+(f>0?re(0,0,1080,1920,O,0,`opacity="${f.toFixed(3)}"`):"")}
