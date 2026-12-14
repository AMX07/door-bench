const sets=[
 ['exit','Exit push bar','The hinge moves to the wrong side.','Watch the latch on the right. Even when the prompt specifies a left hinge, the right edge stays fixed.'],
 ['wood','Oak door','How close is closed?','From a 122 px gap, the push made it wider. Describing the final position narrowed it to 19 px.'],
 ['soda','Coke can','The tab lifts. Where’s the hole?','The scored panel is below the rivet in the starting image. Watch the opening form on the opposite side, even when the prompt specifies exactly where it should be.'],
 ['tin','Manual can opener','The knob turns. Does it cut?','We asked for the start of a cut. The hands move in all three videos, but none shows a clear slit growing along the rim.']
]
function experiments(){
 const stats=['Natural','Action','Directed'].map(level=>{
  const rs=trials.slice(9).filter(r=>r.level===level)
  return '<tr><th>'+level+'</th>'+['Pass','Partial','Miss'].map(v=>'<td>'+rs.filter(t=>t.verdict===v).length+'</td>').join('')+'</tr>'
 }).join('')
 return [
 ['instructions','Prompt design',`<section class="detail">${head('Four scenes · twelve new trials','Does more detail help?','We kept the starting image, seed and target fixed within each scene. We changed how much of the answer the prompt supplied.')}<div>
 ${copy('Natural · name the goal','“The person opens the Coke can.”')}
 ${copy('Action · describe the movement','Add which hand steadies the can and which finger lifts the ring.')}
 ${copy('Directed · specify the result','Describe the pivot, which part of the lid folds in and where the opening should appear. This tests whether the video can show a supplied outcome.')}</div></section>`],
 ...sets.map(([id,name,title,desc])=>{
  const group=trials.filter(r=>r.id.startsWith(id+'-'))
  return [id,name,`<section class="compare">${head(name,title,desc)}
  <div class="cols">${group.map(t=>`<div><div class="line"><h3>${t.level}</h3>${flag(t)}</div>
   ${film(t,`<a class="under" href="${anchor(t)}">Prompt &amp; clip</a>${t.widths?`<span class="gap" data-id="${t.id}">${t.widths.at(-1)} px gap</span>`:''}`)}
   <p>${e(t.observed)}</p></div>`).join('')}</div>
   <div class="controls"><button class="dark" id="together">Play all</button><input type="range" aria-label="Seek all three clips" min="0" max="120" step="1" value="0" id="seek"><output id="clock">0.00 s</output><button id="end">End frame</button></div>
   ${id==='wood'?'<div class="note">Gap estimate uses the visible bedroom color near the top of each 1,248 px frame. Smaller means closer to shut.</div>':''}
   </section>`]
 }),
 ['summary','Results by prompt',`<section class="score">${head('Prompt detail · 12 trials','No full matches in this set.','Ten clips showed part of the expected action. Two missed the target. Adding the intended result still left errors in how the objects moved or changed.')}<div><table><thead><tr><th>Prompt</th><th>Pass</th><th>Partial</th><th>Miss</th></tr></thead><tbody>${stats}</tbody></table><p class="meta">Each row covers the exit door, oak door, soda tab and can opener. A pass requires the intended motion and visible result. Partial means some motion matched. A miss contradicts the target.</p><a href="#trials" class="under">See the evidence</a></div></section>`]
 ]
}
function syncPlayers(){
 const vs=[...document.querySelectorAll('.cols video')]
 if(vs.length!==3)return
 const [master]=vs,btn=$('together'),seek=$('seek'),clock=$('clock')
 let linked=false,preview=true;display(vs[0].src.includes("soda-")?108:120)
 function display(frame){
  seek.value=frame;clock.textContent=(frame/24).toFixed(2)+' s'
  document.querySelectorAll('.gap').forEach(el=>{el.textContent=trial(el.dataset.id).widths[frame]+' px gap'})
 }
 function halt(){
  linked=false
  vs.forEach(v=>v.pause())
  btn.textContent='Play all'
 }
 function setFrame(f){
  halt()
  vs.forEach(v=>{goTime(v,f/24)})
  display(f)
 }
 function tick(){
  if(!linked||!master.isConnected){halt();return}
  const frame=Math.min(120,Math.round(master.currentTime*24))
  display(frame)
  if(master.ended||frame===120){setFrame(120);return}
  for(const v of vs.slice(1))if(v.readyState>=2&&Math.abs(v.currentTime-master.currentTime)>.11)v.currentTime=master.currentTime
  requestAnimationFrame(tick)
 }
 btn.onclick=async()=>{
  if(linked){halt();return}
  const t=preview||Number(seek.value)>=120?0:Number(seek.value);preview=false
  setFrame(t)
  linked=true;btn.textContent='Pause all'
  try{await Promise.all(vs.map(v=>v.play()));tick()}catch{halt();vs.forEach(v=>{v.controls=true;v.nextElementSibling.style.display='none'})}
 }
 seek.oninput=()=>{preview=false;setFrame(+seek.value)}
 $('end').onclick=()=>setFrame(120)
 vs.forEach(v=>{
   v.preload='auto'
   v.nextElementSibling.addEventListener('click',ev=>{if(linked){ev.stopImmediatePropagation();halt()}},true)
   v.addEventListener('timeupdate',()=>{
    if(!linked&&!v.paused){preview=false;seek.value=Math.min(120,Math.round(v.currentTime*24));clock.textContent=(+seek.value/24).toFixed(2)+' s'}
    const g=v.closest('figure').querySelector('.gap')
    if(g)g.textContent=trial(g.dataset.id).widths[Math.min(120,Math.round(v.currentTime*24))]+' px gap'
   })
 })
 master.addEventListener('ended',()=>{if(linked)setFrame(120)})
 document.querySelector('.compare').stopPlayers=halt
}
function goTime(v,seconds){
 v.removeAttribute('poster');if(v.readyState<1){
   v.onloadedmetadata=()=>{v.onloadedmetadata=null;v.currentTime=seconds}
   if(v.networkState===0||v.networkState===1)v.load()
 }else v.currentTime=seconds
}
