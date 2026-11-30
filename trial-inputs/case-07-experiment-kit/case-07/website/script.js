'use strict';
const $ = id => document.getElementById(id);
const colors = ['Red','Cyan','Amber','Violet'];
const palette = {Red:'#ff657a', Cyan:'#30d6ec', Amber:'#ffcc59', Violet:'#b39aff'};
const lanes = [0,1,2,3];
const junctions = [{x:220,lo:0},{x:220,lo:2},{x:400,lo:1},{x:580,lo:0},{x:580,lo:2}];
const X0=75, X1=725, Y=[76,134,192,250];
let seed=1, model, time=0, playing=false, last=0;
function rng(s){return ()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296;};}
function simulate(s){
  const random=rng(s), initial=junctions.map(()=>random()<.5?0:1), state=initial.slice();
  const order=colors.slice();for(let i=3;i>0;i--){const j=Math.floor(random()*(i+1));[order[i],order[j]]=[order[j],order[i]];}
  // Arrival times are spread across distinct quarter-second intervals.
  const ends=[.98,1.23,1.48,1.73];for(let i=3;i>0;i--){const j=Math.floor(random()*(i+1));[ends[i],ends[j]]=[ends[j],ends[i]];}
  const pulses=order.map((color,lane)=>({color,lane,initialLane:lane,start:0.015+random()*.12,end:ends[lane],events:[]}));
  const events=[];
  for(const p of pulses){for(const x of [220,400,580])events.push({p,x,t:p.start+(p.end-p.start)*(x-X0)/(X1-X0)});}
  events.sort((a,b)=>a.t-b.t||a.p.initialLane-b.p.initialLane);
  const trace=[];
  for(const e of events){const {p,x,t}=e;const j=junctions.findIndex(q=>q.x===x&&(p.lane===q.lo||p.lane===q.lo+1));if(j<0)continue;
    const before=p.lane, mode=state[j];if(mode)p.lane=p.lane===junctions[j].lo?p.lane+1:p.lane-1;state[j]^=1;
    const step={t,x,j,before,after:p.lane,mode,color:p.color};p.events.push(step);trace.push(step);
  }
  const arrivals=pulses.slice().sort((a,b)=>a.end-b.end).map(p=>({color:p.color,lamp:p.lane+1,t:p.end}));
  return {initial,final:state,pulses,trace,arrivals};
}
function circle(ctx,x,y,r,fill){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();}
function line(ctx,x,y,x2,y2,color,w=2){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x2,y2);ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke();}
function text(ctx,s,x,y,color='#dce2fa',size=14){ctx.fillStyle=color;ctx.font=`${size}px system-ui`;ctx.fillText(s,x,y);}
function draw(canvas,t){
  const ctx=canvas.getContext('2d');ctx.fillStyle='#101426';ctx.fillRect(0,0,800,340);
  text(ctx,`Seed ${seed}  •  t = ${t.toFixed(2)} s`,20,28,'#dce2fa',17);
  for(let i=0;i<4;i++){line(ctx,X0,Y[i],X1,Y[i],'#53607d',3);text(ctx,`IN ${i+1}`,12,Y[i]+5);text(ctx,`L${i+1}`,755,Y[i]+5);circle(ctx,X1,Y[i],13,'#343e59');}
  const states=model.initial.slice();for(const e of model.trace)if(e.t<=t)states[e.j]^=1;
  junctions.forEach((q,j)=>{const a=Y[q.lo],b=Y[q.lo+1],col=states[j]?'#fa79af':'#62e2bd';ctx.fillStyle='#1c2940';ctx.fillRect(q.x-28,a-15,56,b-a+30);ctx.strokeStyle=col;ctx.strokeRect(q.x-28,a-15,56,b-a+30);text(ctx,`J${j+1} ${states[j]?'×':'='}`,q.x-18,a-23,col,14);line(ctx,q.x-22,a,q.x+22,states[j]?b:a,col,3);line(ctx,q.x-22,b,q.x+22,states[j]?a:b,col,3);});
  model.pulses.forEach(p=>{let x=X0,lane=p.initialLane;if(t>=p.start)x=X0+(X1-X0)*Math.min(1,(t-p.start)/(p.end-p.start));for(const e of p.events)if(t>=e.t)lane=e.after;if(t<p.end){circle(ctx,x,Y[lane],8,palette[p.color]);text(ctx,p.color[0],x-4,Y[lane]-12,palette[p.color],12);}});
  for(let i=0;i<4;i++){const done=model.arrivals.filter(a=>a.lamp===i+1&&a.t<=t);done.forEach((a,j)=>circle(ctx,X1-j*17,Y[i],8,palette[a.color]));}
  text(ctx,'Red',20,315,palette.Red);text(ctx,'Cyan',85,315,palette.Cyan);text(ctx,'Amber',160,315,palette.Amber);text(ctx,'Violet',245,315,palette.Violet);
  text(ctx,'Arrived: '+model.arrivals.filter(a=>a.t<=t).map(a=>a.color).join(' → '),350,315,'#dce2fa',14);
}
function render(){draw($('board'),time);$('time').value=Math.round(time*1000);$('clock').textContent=time.toFixed(2)+' s';$('seed').textContent='Seed '+seed;}
function frames(){const sheet=$('sheet');sheet.replaceChildren();for(let i=0;i<9;i++){const c=document.createElement('canvas');c.width=800;c.height=340;c.setAttribute('aria-label',`Frame ${(i*.25).toFixed(2)} seconds`);draw(c,i*.25);sheet.append(c);}}
function updateAnswer(){ $('solution').textContent='Lamps: '+lanes.map(i=>`L${i+1}: ${model.arrivals.filter(a=>a.lamp===i+1).map(a=>a.color).join(', ')||'empty'}`).join(' | ')+' · Final states: '+model.final.map((m,i)=>`J${i+1} ${m?'crossed':'straight'}`).join(', ');$('trace').textContent='Arrival order: '+model.arrivals.map(a=>`${a.color} (${a.t.toFixed(2)} s)`).join(' → ');}
function init(){model=simulate(seed);time=0;playing=false;$('play').textContent='Play';$('result').hidden=true;$('reveal').setAttribute('aria-expanded','false');render();frames();updateAnswer();}
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Pause':'Play';last=performance.now();};
$('prev').onclick=()=>{time=Math.max(0,time-.25);render();};$('next').onclick=()=>{time=Math.min(2,time+.25);render();};$('time').oninput=e=>{time=+e.target.value/1000;render();};$('new').onclick=()=>{seed++;init();};
$('reveal').onclick=()=>{$('result').hidden=false;$('reveal').setAttribute('aria-expanded','true');};$('hide').onclick=()=>{$('result').hidden=true;$('reveal').setAttribute('aria-expanded','false');};
$('save').onclick=()=>{const c=document.createElement('canvas');c.width=2400;c.height=1020;const ctx=c.getContext('2d');[...$('sheet').children].forEach((f,i)=>ctx.drawImage(f,(i%3)*800,Math.floor(i/3)*340));const a=document.createElement('a');a.download=`relay-seed-${seed}.png`;a.href=c.toDataURL();a.click();};
function tick(now){if(playing){time=(time+(now-last)/1000*+$('speed').value)%2;render();}last=now;requestAnimationFrame(tick);}
init();requestAnimationFrame(tick);
