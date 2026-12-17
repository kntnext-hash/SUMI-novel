// 顔のない春  |  鈴と声   ·   1920 x 1080    30fps
// Offline game trailer. All motion is computed from the absolute frame number.
const {createCanvas,loadImage,GlobalFonts,Path2D}=require('@napi-rs/canvas');
const fs=require('fs'),path=require('path'),C=require('child_process'),{once}=require('events');
const root=path.resolve(__dirname,process.env.HARU_GAME||'../rc5/game');
const w=1920,h=1080,TAU=Math.PI*2,light='#fffef9',dark='#171921';
const frames=900, rate=30;
const stage=createCanvas(w,h),ctx=stage.getContext('2d');
const art={},pre={};
const fit=a=>Math.max(0,Math.min(1,a)), u=(a,b,x)=>fit((x-a)/(b-a)),s=(a,b,x)=>{let y=u(a,b,x);return y*y*(3-2*y)},lerp=(a,b,k)=>a+(b-a)*k;
const out=(a,b,x)=>1-(1-u(a,b,x))**4;
let seed=194017;
const r=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32);
const rnd=(a,b)=>a+r()*(b-a),rand=k=>{let n=Math.sin(957.54*k+760.73)*9311.099;return n-Math.floor(n)};
function make(W,H,fn){let a=createCanvas(W,H);fn(a.getContext('2d'),W,H);return a}
function withC(fn,c=ctx){c.save();fn(c);c.restore()}
function alpha(a,fn,c=ctx){if(a>.0001)withC(()=>{c.globalAlpha*=fit(a);fn(c)},c)}
function fill(color,a=1,x=0,y=0,W=w,H=h,c=ctx){alpha(a,()=>{c.fillStyle=color;c.fillRect(x,y,W,H)},c)}
function grad(x,y,X,Y,stops,c=ctx){let g=c.createLinearGradient(x,y,X,Y);for(let [n,k] of stops)g.addColorStop(n,k);return g}
function fog(x,y,rx,ry,rgb,opacity,c=ctx){
 if(opacity<=0)return;withC(()=>{c.translate(x,y);c.scale(rx,ry);let o=c.createRadialGradient(0,0,0,0,0,1);for(let [j,t] of [[0,1],[.37,.75],[.69,.28],[1,0]])o.addColorStop(j,'rgba('+rgb+','+fit(opacity*t)+')');c.fillStyle=o;c.fillRect(-1,-1,2,2)},c)}
function camera(z,cx=.5,cy=.5,roll=0){
 ctx.translate(w*.5,h*.5);ctx.rotate(roll);ctx.scale(z,z);ctx.translate(-cx*w,-cy*h)
}
function pic(name,z,cx,cy,roll=0,fx){withC(()=>{camera(z,cx,cy,roll);ctx.drawImage(art[name],0,0,w,h);if(fx)fx()})}
function stroke(x,y,X,Y,width,color,c=ctx){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.lineWidth=width;c.strokeStyle=color;c.stroke()}
function shard(x,y,a,phase,k=1,color='255,255,255'){
 if(a<.01)return;
 withC(()=>{ctx.translate(x,y);ctx.rotate(phase);fog(0,0,95*k,75*k,color,.35*a);
 for(let j=0;j<2;j++){ctx.rotate(Math.PI/2);let l=(j?73:26)*k;ctx.beginPath();ctx.moveTo(-l,0);ctx.quadraticCurveTo(-2,-1,0,-3*k);ctx.quadraticCurveTo(2,-1,l,0);ctx.quadraticCurveTo(2,1,0,4*k);ctx.quadraticCurveTo(-2,1,-l,0);ctx.fillStyle='rgba('+color+','+fit(a)+')';ctx.fill()}})}
const paths={logo:'ui/kurokagi_games.png',hello:'CG_bridge_hello__0',seat:'CG_seat_intro__0',sky:'CG_wire__0',blue:'CG_wire__1A',rain:'BG_shoes_rain__1B',hall:'BG_school_corridor__1B',train:'CG_train_shoulder__1C',river:'CG_river_view__1B',rice:'BG_rice_spring__1A',candy:'CG_candy_fingers__1C',hair:'CG_hair_wind__2',blush:'CG_ear_blush__2',hands:'CG_hands__2',glove:'CG_glove__3',bridge:'BG_bridge_spring__0',classroom:'BG_room_apr__0'};
async function init(){
 GlobalFonts.registerFromPath(path.join(root,'fonts/NotoSerifJP-Regular.otf'),'Haru');
 for (const [n,f] of Object.entries(paths))art[n]=await loadImage(path.join(root,n==='logo'?f:'images/'+f+'.webp'));
 // The paper and dust masks are deterministic, including when rendering only a frame range.
 pre.paper=make(w,h,(c,W,H)=>{
  c.fillStyle='#fbfbfa';c.fillRect(0,0,W,H);
  for(let i=0;i<400;i++)fog(rnd(0,W),rnd(0,H),rnd(52,220),rnd(51,170),'42,42,42',rnd(.002,.019),c);
  for(let i=0;i<12000;i++){let x=rnd(0,W),y=rnd(0,H);stroke(x,y,x+rnd(-14,14),y+rnd(-5,5),rnd(.25,1.1),'rgba(28,28,28,'+rnd(.009,.095)+')',c)}
 });
 pre.grain=make(569,340,(c,W,H)=>{let im=c.createImageData(W,H);for(let i=0;i<im.data.length;i+=4){let y=r()>.5?240:3;im.data[i]=im.data[i+1]=im.data[i+2]=y;im.data[i+3]=r()*9}c.putImageData(im,0,0)});
 pre.iris=make(w,h,(c,W,H)=>{let o=c.createRadialGradient(980,500,260,960,540,1180);o.addColorStop(0,'#13141600');o.addColorStop(.72,'#13141633');o.addColorStop(1,'#12121692');c.fillStyle=o;c.fillRect(0,0,W,H)});
 pre.dust=make(196,196,c=>fog(98,98,96,96,'255,254,245',.96,c));
 pre.halo=make(430,430,c=>fog(215,215,214,214,'255,255,255',.95,c));
 // Cover with bristles and random wicking at the edge of a brush in paper.
 pre.brush=make(2700,1240,(c,W,H)=>{
  for(let y=0;y<H;y++){
   let end=Math.round(2200+99*Math.sin(5*y/H)+45*Math.sin(.029*y)+13*Math.cos(.09*y)+rnd(-31,23));
   c.fillStyle='#101013';c.fillRect(0,y,end,1);
   c.fillStyle='rgba(18,18,21,'+rnd(.14,.65)+')'; c.fillRect(end,y,rnd(1,135),1)
  }
  for(let i=0;i<2200;i++){c.beginPath();let rad=rnd(.3,5);c.ellipse(rnd(2110,2650),rnd(0,H),rad*rnd(1,3.5),rad,-.02,0,TAU);c.fillStyle='rgba(12,12,13,'+rnd(.05,.9)+')';c.fill()}
 });
 pre.ink=make(1280,720,(c,W,H)=>{
   for(let n=0;n<40;n++)fog(rnd(0,W),rnd(0,H),rnd(120,540),rnd(140,530),n%3?'44,48,57':'60,61,61',rnd(.08,.22),c)
 });
 pre.exterior=make(1050,390,(c,W,H)=>{c.drawImage(art.rice,0,210,1920,790,0,0,W,H);c.globalCompositeOperation='destination-in';c.fillStyle=grad(0,0,0,H,[[0,'#0000'],[.26,'#0000'],[.50,'#000'],[.76,'#000'],[1,'#0000']],c);c.fillRect(0,0,W,H)});
}
const motes=Array.from({length:235},()=>[r(),r(),r(),r(),r(),r(),r(),r()]);
function dust(t,n,opa=1,speed=1){
 for(let j=0;j<n;j++){let [xx,yy,z,q,a,m]=motes[j];let x=((xx*2120+40*t*m*speed)%2120)-100,y=(yy*1400+1420-t*(17+25*a)*speed)%1400-100;
 let l=3+z*z*20;let flash=.44+.56*Math.sin(q*67+t*speed*(1+m))**2;
 alpha(opa*flash*(1-z*.7),()=>ctx.drawImage(pre.dust,x-l,y-l,l*2,l*2))}
}
// Each curved petal spins around three local axes before perspective projection.
const petals=Array.from({length:115},()=>[r(),r(),r(),r(),r(),r(),r(),r(),r(),r()]);
function petal(x,y,l,phi,psi,roll,opacity,tint,id){
 let a=Math.cos(phi),b=Math.sin(phi),c=Math.cos(psi),d=Math.sin(psi);
 function P(X,Y,Z){
  let v=Y*a-Z*b,u=X*c+(Y*b+Z*a)*d;
  return [u*l,v*l]
 }
 alpha(opacity,()=>{
  ctx.translate(x,y);ctx.rotate(roll);
  ctx.beginPath();ctx.moveTo(...P(-.01,.81,-.17));
  ctx.bezierCurveTo(...P(-.91,.12,.21),...P(-.58,-.98,.43),...P(-.1,-.85,.33));
  ctx.quadraticCurveTo(...P(-.015,-.78,.18),...P(.01,-.59,.19));
  ctx.quadraticCurveTo(...P(.05,-.75,.25),...P(.17,-.84,.27));
  ctx.bezierCurveTo(...P(.68,-.85,.32),...P(.75,.31,.27),...P(-.01,.81,-.17));ctx.closePath();
  const pal=tint===2?['#fffaf6','#f9d8d3','#bb707b']:tint===1?['#f3fbff','#bdd8ee','#7f919d']:['#ffffff','#efefef','#a7a7a7'];
  ctx.fillStyle=grad(-l*.56,-l*.4,l*.41,l*.72,[[0,pal[0]],[.53,pal[1]],[1,pal[2]]]);ctx.fill();
  if(l>13){ctx.lineWidth=Math.max(.5,l*.013);ctx.strokeStyle=tint?'#764e5e50':'#38383844';ctx.stroke(); ctx.beginPath();ctx.moveTo(...P(0,.77,-.17));ctx.quadraticCurveTo(...P(-.06,.3,0),...P(.01,-.48,.19));ctx.strokeStyle='#ffffff90';ctx.stroke()}
 })
}
function drift(t,n,tint=0,op=1,gust=0,side=1){
 for(let j=0;j<n;j++){
  let [a,b,c,d,e,f,g,i,q,k]=petals[j];
  let z=1.15+4.6*(c**.62),pers=3.6/z,clock=t*(.65+f*.42);
  let X=((a*2710+pers*(clock*129+49*Math.sin(1.71*clock+e*13)+gust*(410+180*g)))%2710+2710)%2710-400;
  let Y=((b*1540+pers*(clock*(61+23*q)+45*Math.sin(1.4*clock+d*9)-gust*185))%1540+1540)%1540-240;
  let l=(4.7+13*i)*pers;
  if(side<0)X=w-X;
  if(X< -120||X>2040||Y< -140||Y>1200)continue;
  petal(X,Y,l,2.34*clock+k*26+gust*2,1.21*clock+e*32,TAU*d+.9*clock+Math.sin(clock*1.6+9*q)+gust,op*(.34+.65*g),tint,j)
 }
}
function grain(f,op=.74){
 let x=-Math.floor(260*rand(f+12)),y=-Math.floor(260*rand(f+193));
 alpha(op,()=>{for(let i=x;i<w;i+=569)for(let j=y;j<h;j+=340)ctx.drawImage(pre.grain,i,j)})
}
function vign(n=.75){alpha(n,()=>ctx.drawImage(pre.iris,0,0))}
function glyph(str,x,y,size,ink,weight=0){
 ctx.font=size+'px "Haru"';ctx.textAlign='center';ctx.textBaseline='alphabetic';ctx.fillStyle=ink;let yy=y+size*.357;
 if(weight){ctx.lineWidth=weight;ctx.lineJoin='round';ctx.strokeStyle=ink;ctx.strokeText(str,x,yy)}
 ctx.fillText(str,x,yy)
}
function text(str,x,y,sz,sp,ink,t,opts={}){
 let letters=[...str],off=0,span=0;
 let widths=letters.map((k,i)=>sz*(opts.em?.includes(k)?1.24:1)*(k==='、'||k==='。'?.65:1)+sp);
 let total=widths.reduce((m,j)=>m+j,0)-sp;
 let start=opts.left?0:-total/2;
 for(let i=0;i<letters.length;i++){
  let ch=letters[i],t0=t-i*(opts.stag??.047),enter=out(0,opts.dur??.43,t0);
  let active=opts.em?.includes(ch),font=sz*(active?1.24:1);
  let dx=(start+off+(widths[i]-sp)/2+((ch==='、'||ch==='。')?sz*.16:0))*(1+(opts.expand??.09)*(1-enter));
  let dy=(opts.lift??29)*(1-enter);
  off+=widths[i];
  alpha(s(0,opts.fade??.26,t0),()=>{
   if(opts.shadow){ctx.shadowColor=opts.shadow;ctx.shadowBlur=opts.blur||14;ctx.shadowOffsetY=1}
   glyph(ch,x+dx,y+dy,font,active&&opts.accent?opts.accent:ink,opts.w??1);
  })
 }
}
function blackout(t,a,b){fill('#09090b',1-s(a,b,t))}
function stripe(t,a,d,color='#fff'){
 let k=u(a,a+d,t);if(k<=0||k>=1)return;
 ctx.save();ctx.globalAlpha*=Math.sin(k*Math.PI)**1.45;ctx.translate(1920*lerp(-.42,1.4,k),510);ctx.rotate(.26);
 fill(grad(-350,0,560,0,[[0,color+'00'],[.44,color+'bd'],[.65,color+'40'],[1,color+'00']]),1,-360,-1100,940,2200);ctx.restore()
}
function iris(t,amt){
 let k=s(0,1,t);fog(w*.5,475,1330,910,'255,255,255',amt*k)
}


// Movement I. An inscribed key on quiet paper. Rings propagate from its finial.
function seal(t){
 fill('#090909');let k=out(.01,1.38,t);
 alpha(s(.03,.82,t),()=>ctx.drawImage(pre.paper,0,0));
 fog(710,479,1570*k,1070*k,'255,255,255',.45*k);
 let z=.905+.058*out(.015,1.55,t)+.021*t/2.8, W=898*z,H=W*art.logo.height/art.logo.width;
 let x=(w-W)/2,y=526-H/2+38*(1-k)-4*t;
 let ax=x+W*.175,ay=y+H*.208;
 for(let j=0;j<4;j++){
  let q=u([.11,.25,.67,.84][j],2.65+j*.1,t),R=23+1020*(1-(1-q)**2.1);
  alpha(.28*s(0,.1,q)*(1-q)**2.5,()=>{
   ctx.beginPath();ctx.arc(ax,ay,R,0,TAU);ctx.lineWidth=1.35;ctx.strokeStyle='#414141';ctx.stroke();
   ctx.beginPath();ctx.arc(ax,ay,R+5,0,TAU);ctx.lineWidth=.65;ctx.strokeStyle='#777777';ctx.stroke()
  })
 }
 drift(t,18,0,.27*s(.18,.9,t));
 alpha(s(.09,.91,t),()=>ctx.drawImage(art.logo,x,y,W,H));
 let p=u(.59,1.63,t),sx=x+W*(.03+1.12*p);
 if(p>0&&p<1){
  fog(sx,y+H*(.53-.12*p),119,235,'255,255,255',.54*Math.sin(Math.PI*p));
  shard(sx,y+H*.39,Math.sin(p*Math.PI)**2*.76,.16+p*.4,.64)
 }
 shard(ax,ay,Math.pow(Math.sin(u(.37,1.34,t)*Math.PI),3),.15+t*.46,1.24);
 vign(.34);
 fill('#fff',s(2.32,2.77,t));
}
function openBrush(t){
 if(t>=.52)return;
 withC(()=>{ctx.translate(-100,0);ctx.rotate(-.037);ctx.drawImage(pre.brush,lerp(-390,-2740,s(0,.52,t)),-25);ctx.globalCompositeOperation='source-atop'});
}
function faceless(t){
 let a=out(0,1.74,t);
 pic('hello',1.63-.43*a-.022*t,.637-a*.094,.321+.126*a,.014*(1-a));
 vign(.69);
 fill(grad(0,0,1170,0,[[0,'#090909ed'],[.46,'#101010d2'],[.69,'#101010ad'],[1,'#14141400']]));
 drift(t+.64,73,0,.83,.57*out(-.18,.84,t));
 alpha(s(.06,.42,t),()=>{
  text('誰の顔も、',411,386,91,12,'#ffffff',t-.06,{em:'顔',w:1.2,stag:.052,shadow:'#0009'});
  text('見えない。',625,595,139,13,'#ffffff',t-.46,{w:1.6,stag:.053,expand:.23,lift:50,shadow:'#000c'});
  let b=out(.54,1.6,t);stroke(213,762,213+480*b,762,1.6,'#ffffffb9');
  alpha(b,()=>{ctx.translate(229+480*b,762);ctx.rotate(Math.PI/4);fill('#eee',1,-4,-4,8,8)});
 });
 withC(()=>{let x=1940-2370*out(0,.38,t);if(x>-400){ctx.translate(x,-40);ctx.rotate(.045);ctx.fillStyle='#fff';ctx.fillRect(-2400,-130,2340,1400);for(let i=0;i<620;i++)fill('#fff',1,-74,i*2-100,rand(2*i)*86,2.2)}});
 // A breeze throws a single pale foreground petal across the cut.
 lensPetal(t,2.51,3.04,0);
}
function lensPetal(t,a,b,palette){
 let k=u(a,b,t);if(k<=0||k>=1)return;
 let x=lerp(-550,2540,k),y=lerp(1160,-80,k);
 fog(x,y,1240,1020,'255,255,255',Math.sin(Math.PI*k)*.69);
 petal(x,y,360+810*Math.sin(Math.PI*k),.35*Math.cos(6*k),.44*Math.sin(k*5),.3-1.21*k,.78,palette);
}
function classroom(t){
 if(t<.62){
  pic('classroom',1.03+t*.093,.494,.5);
  fog(487,360,1240,940,'255,255,255',.52);
 }else{
  let k=out(.62,3.5,t);
  pic('seat',1.26-.22*k,.449+.052*k,.591-.085*k,-.009*(1-k));
  fill(grad(0,1080,0,543,[[0,'#101010e4'],[.39,'#101010b8'],[1,'#09090900']]));
  fog(258,157,837,660,'255,255,255',.50-.14*k);
  text('「また会ったね」',829,866,92,15,'#fff',t-.64,{shadow:'#000b',w:1.6,stag:.055})
 }
 dust(t,101,.85,1.4);vign(.42);lensPetal(t,-.29,.24,0);fill('#fff',.67*s(2.5,2.81,t))
}
function bird(x,y,l,angle,d){
 withC(()=>{ctx.translate(x,y);ctx.scale(l,l);ctx.rotate(angle);let tip=Math.sin(d),m=2+tip*4;
  ctx.beginPath();ctx.moveTo(-15,-10*tip);ctx.quadraticCurveTo(-5,-m,0,0);ctx.quadraticCurveTo(5,-m,17,-10*tip);ctx.quadraticCurveTo(8,2-m,0,3);ctx.quadraticCurveTo(-6,2-m,-15,-10*tip);ctx.fillStyle='#373b43c4';ctx.fill()})
}
function sky(t){
 let q=s(.1,2.9,t),b=out(.26,1.89,t);
 pic('sky',1.16+.34*q,.449,.436-.052*q,.004*q,()=>{
  if(b>0){ctx.save();ctx.beginPath();ctx.ellipse(787,338,257*b,59*b,.201,0,TAU);ctx.clip();ctx.drawImage(art.blue,0,0);ctx.restore()}
  if(t>.3){
   withC(()=>{ctx.globalCompositeOperation='overlay';fog(633+338*b,326+46*b,134*b,41,'42,157,255',.67)});
   shard(650+304*b,324+54*b,Math.sin(Math.PI*u(.32,1.41,t)),.24,.44)
  }
 });
 for(let i=0;i<6;i++)bird(1807-i*56-232*t,610-110*t+i*17+Math.sin(8*i)*46,.86-.07*i,.13+.27*Math.sin(t+3*i),10*t+72*i);
 fog(618,143,922,751,'255,255,255',.30);
 fill(grad(0,1080,0,588,[[0,'#fafbfcdb'],[1,'#f7fafc00']]));
 text('空が青かった。',957,781,75,16,'#202935',t-.2,{accent:'#2768a9',em:'青',stag:.07,w:1.2});
 fill('#fff',.67*(1-s(0,.36,t)));vign(.59)
}
function rain(t,opacity){
 for(let j=0;j<210;j++){
  let [a,b,c,d,e]=motes[j],x=(a*2310-t*(40+80*c)+2100)%2310-140,y=(b*1400+t*(520+820*c))%1400-130;
  let l=13+76*d;alpha((.14+c*.42)*opacity,()=>stroke(x,y,x-9*d,y+l,.76+1.47*e,'#edfbff'))
 }
 for(let i=0;i<20;i++){let [a,b,c,d,q]=motes[i],x=a*1860+34,y=b*880+40+22*Math.max(0,t-d*1.3)**2;
  alpha(.6*opacity,()=>{ctx.beginPath();ctx.ellipse(x,y,3+4*q,6+6*q,.15,0,TAU);ctx.strokeStyle='#1a2f445b';ctx.lineWidth=2;ctx.stroke();ctx.beginPath();ctx.arc(x+1,y+2,2+4*q,.54,2.38);ctx.strokeStyle='#ffffffc0';ctx.stroke()})}
}
function words(t){
 pic(t<.64?'rain':'hall',1.09+.053*t,.498+.014*t,.519,-.007*t);
 fill('#0b203e',.17);
 fill(grad(0,0,1550,0,[[0,'#071420ee'],[.35,'#0f1621d9'],[.64,'#0e1b2bab'],[1,'#14223819']]),1);
 rain(t,1-.69*s(.43,1,t));vign(.59);
 text('「私、今朝、',458,351,86,10,'#fcfdfd',t-.15,{w:1.35,stag:.06,shadow:'#0a151f'});
 text('名乗ってない」',703,549,102,10,'#fff',t-.61,{w:1.4,stag:.053,shadow:'#0a151f'});
 stripe(t,2.43,.74,'#ebfaff')
}
function train(t){
 let b=out(0,3.4,t),z=1.2-.155*b;
 pic('train',z,.471+.043*b,.421+.079*b,-.004+.001*Math.sin(t*18),()=>{
  // A separate landscape travels past the carriage, behind the glass and window sill.
  withC(()=>{ctx.beginPath();ctx.moveTo(987,88);ctx.lineTo(1919,-3);ctx.lineTo(1920,667);ctx.lineTo(1273,654);ctx.lineTo(1214,540);ctx.lineTo(1143,464);ctx.lineTo(1057,410);ctx.lineTo(965,275);ctx.closePath();ctx.clip();
   let x=885+(t*212)%1050;
   for(let j=-1;j<=1;j++)alpha(.29,()=>ctx.drawImage(pre.exterior,x+j*1050,71,1052,531));
   let X=1000+((t*1620+420)%1580);
   fill(grad(X-62,0,X+36,0,[[0,'#28293200'],[.3,'#28293272'],[.6,'#28293293'],[1,'#28293200']]),1,X-68,0,110,680);
   fog(1650,191,820,442,'211,240,255',.55);
  })
 });
 fill(grad(1920,0,850,0,[[0,'#0d1625f3'],[.46,'#0b1525d5'],[.72,'#0b152582'],[1,'#101b2d00']]));
 text('「知ってる。',1452,386,80,8,light,t-.06,{w:1.4,shadow:'#080c16b0',stag:.046});
 text('声でわかった」',1480,557,90,7,light,t-.46,{em:'声',accent:'#b0e2ff',w:1.35,shadow:'#101419c9',stag:.052});
 dust(t,55,.53);stripe(t,-.37,.74,'#ebfaff');vign(.68);
}


function flash(t,at,d=.18,opacity=.65){
 fill('#fffaf2',opacity*(1-s(0,1,Math.abs(t-at)/d)))
}
function rush(t){
 let i=Math.min(3,Math.floor((t+.00001)/.8)),k=(t-.8*i)/.8;
 let b=out(-.16,1.34,k)*.63+k*.37;
 if(i===0){
  pic('candy',1.44-.32*b,.525,.424+.054*b,.03*(1-b));
  shard(1021,338,Math.sin(Math.PI*fit(k)),.31,.79,'255,245,207');
 }else if(i===1){
  pic('hair',1.045+.22*b,.509+.049*b,.491-.061*b,-.018*b);
  drift(2+k*.45,49,0,.83,b*.94);
 }else if(i===2){
  pic('blush',1.47-.37*b,.607-.065*b,.481+.025*b,-.018*(1-b));
  fog(1791,297,890,730,'255,204,182',.31)
 }else{
  pic('hands',1.135+.285*b,.529,.518+.034*b,.015*b);
  for(let j=0;j<5;j++){shard(1091+j*54,189-Math.sin(j*41)*34,.32+.31*Math.cos(j*8+8*k),.36,.63)}
 }
 vign(.71);fog(10,73,1000,530,'255,253,245',.32);
 flash(k,0,.14,i===2?.68:.54);
}
function winter(t){
 fill('#0d1015');
 let q=out(.2,5.4,t),opacity=s(.39,1.37,t);
 alpha(opacity,()=>pic('glove',1.38-.291*q,.497,.568-.055*q,-.005*(1-q)));
 fill(grad(0,990,0,500,[[0,'#080e1be5'],[1,'#10172200']]));
 fill('#131923',.11);vign(.84);
 dust(-t*.28+7,95,.45*s(.16,.96,t));
 for(let i=0;i<94;i++){
  const [a,b,c,d,e,m,g]=motes[i],x=a*2010+Math.sin(d*20+t)*t*14,y=((b*1460+t*(49+89*c))%1460)-160;
  let l=1+6*m*m;
  alpha(s(.17,.93,t)*(.24+.68*g),()=>{if(c>.66)ctx.drawImage(pre.dust,x-l*3,y-l*3,l*6,l*6);else{ctx.beginPath();ctx.arc(x,y,l*.57,0,TAU);ctx.fillStyle='#fff';ctx.fill()}})
 }
 let fade=1-s(4.03,4.55,t);
 alpha(fade,()=>{
  text('わたしは、',497,844,81,10,'#fffcf6',t-.49,{shadow:'#000',w:1.22,stag:.076});
  text('この子が好きだ。',1228,842,92,11,'#fffcf6',t-1.51,{em:'好',accent:'#ffdedf',shadow:'#000',w:1.38,stag:.085,lift:18})
 });
 let k=u(4.05,4.8,t);drift(t+7.4,96,2,.91*s(4.02,4.64,t),k*k*1.43);
 fog(923,697,1408,1120,'255,250,247',.67*s(4.17,4.74,t));
 fill('#fffdf9',s(4.51,4.81,t))
}
function flower(x,y,n,q){
 withC(()=>{ctx.translate(x,y);ctx.rotate(.18+.22*q);ctx.scale(n,n);
 for(let j=0;j<5;j++){
  ctx.rotate(TAU/5);ctx.beginPath();ctx.moveTo(0,-2);ctx.bezierCurveTo(-8,-11,-12,-21,-3,-25);ctx.lineTo(0,-21);ctx.lineTo(3,-25);ctx.bezierCurveTo(12,-21,8,-11,0,-2);ctx.fillStyle=['#98425e','#af657d','#913e58','#bf7686','#9e536b'][j];ctx.fill()
 }} )
}
function end(t){
 let d=out(.07,2.79,t),pan=.6+.4*u(0,5.6,t);
 ctx.drawImage(pre.paper,0,0);
 alpha(s(0,1.43,t),()=>pic('bridge',1.11-.072*pan,.493,.512));
 fill(grad(0,0,0,h,[[0,'#fffaf4a3'],[.22,'#ffffffdb'],[.41,'#fffdfcf4'],[.586,'#fffcf9ee'],[.73,'#fffbf5c9'],[1,'#fff6ef12']]));
 fog(941,444,1208,603,'255,255,255',.90);
 drift(t+11,74,2,.73,1.36*out(0,1.37,t));
 // High-contrast hand-spaced lettering. The title breathes very slowly after resolving.
 let letters=['顔','の','な','い','春'],dx=[-486,-228,-1,218,460],dy=[-5,9,13,19,-4],sizes=[253,170,176,167,270];
 fog(934,456,990,487,'255,255,255',.85);
 withC(()=>{ctx.translate(955,432);ctx.scale(.986+.028*u(0,5.6,t),.986+.028*u(0,5.6,t));
 for(let i=0;i<5;i++){
  let j=t-.08-i*.088,m=out(0,1.18,j);
  alpha(s(0,.71,j),()=>{glyph(letters[i],dx[i]*(1+.084*(1-m)),dy[i]+54*(1-m),sizes[i],i===4?'#863653':'#21242c',i===4?3.6:2.7)})
 }
 alpha(s(.58,1.58,t),()=>{
  flower(591,-145,1.03,d);flower(631,-123,.47,d);flower(-599,141,.51,d);
 });
 let l=236*out(.59,1.92,t);
 for(let j of [-1,1]){
  if(l>0){
   let a=11*j,b=(11+l)*j,clr=grad(a,0,b,0,[[0,'#673646'],[1,'#73304414']]);stroke(a,179,b,179,2,clr)
  }
 }
 alpha(s(.77,1.49,t),()=>{ctx.translate(0,179);ctx.rotate(Math.PI*.25);fill('#863653',1,-5,-5,10,10)})
 });
 text('きみの色が見えるまで。',969,698,51,15,'#332a30',t-.92,{stag:.046,lift:17,w:1.13});
 let m=1-s(.02,.86,t);
 if(m>0)fill('#fffdf9',m*.97);
 let pass=u(0,.88,t);
 if(pass<1){
  for(let j=0;j<8;j++){
   let f=pass+.24*rand(63+j);
   petal(-530+3030*f,1170*j/8-280*f+193,116+182*rand(j*62+4),.58+.94*f,j+f*2.51,.73+j+f*2,.67*(1-pass),2,j)
  }
 }
 for(let i=0;i<9;i++){
  let [a,b,c,q]=petals[17+i];
  petal((i%2?1650:42)+223*b+43*Math.sin(t+i),((t*67+a*1320)%1310)-100,14+22*c,q+2*t,b+t*2.2,c+t*.95,.82,2,i)
 }
 vign(.25);
 fill('#0c0c11',s(5.055,5.55,t))
}
function frame(f){
 let t=f/rate;
 ctx.resetTransform();ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
 fill('#101015');
 if(f<84)seal(t);else if(f<168)faceless(t-2.8);else if(f<252)classroom(t-5.6);else if(f<324)sky(t-8.4);else if(f<408)words(t-10.8);else if(f<492)train(t-13.6);else if(f<588)rush(t-16.4);else if(f<732)winter(t-19.6);else end(t-24.4);
 grain(f,.55)
}
async function main(){
 await init();
 let run=process.argv[2]||'proof',dir=path.join(__dirname,'proof');fs.mkdirSync(dir,{recursive:true});
 if(run==='proof'){
  const list=process.argv.slice(3).map(Number),sample=list.length?list:[9,29,62,97,127,173,227,295,340,378,458,499,532,555,579,615,702,741,782,839];
  let W=500,H=281,grid=createCanvas(W*3,H*Math.ceil(sample.length/3)),g=grid.getContext('2d');
  for(let i=0;i<sample.length;i++){
   let f=sample[i];frame(f);g.drawImage(stage, i%3*W,Math.floor(i/3)*H,W,H);
   fs.writeFileSync(path.join(dir,f+'.jpg'),stage.toBuffer('image/jpeg',93))
  }
  fs.writeFileSync(path.join(dir,'board.jpg'),grid.toBuffer('image/jpeg',94));
  return
 }
 const start=+(process.argv[3]||0),end=+(process.argv[4]||frames);
 const ff=process.env.FF||'ffmpeg';
 const p=C.spawn(ff,['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','30','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','14','-threads','3','-preset','veryfast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-g','60','-force_key_frames','0,2.8,5.6,8.4,10.8,13.6,16.4,17.2,18,18.8,19.6,24.4','-movflags','+faststart',path.resolve(__dirname,run+'.mp4')],{stdio:['pipe','inherit','inherit'],windowsHide:true});
 let begin=Date.now();for(let f=start;f<end;f++){
  frame(f);let buf=Buffer.from(stage.data());if(!p.stdin.write(buf))await once(p.stdin,'drain');
  if(f%60===0)console.log(f,Math.round((Date.now()-begin)*.001),Math.round(process.memoryUsage().rss/1e6));
  if(f%30===0&&global.gc)global.gc()
 }
 p.stdin.end();let [status]=await once(p,'exit');if(status!==0)throw Error('encode failed '+status)
}
main().catch(e=>{console.error(e);process.exit(1)})
