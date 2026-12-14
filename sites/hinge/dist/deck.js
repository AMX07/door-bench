const $=id=>document.getElementById(id)
const e=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let trials=[],slides=[],current=0,last='doors',fromLibrary=false
const trial=id=>trials.find(t=>t.id===id)
const path=(t,ext)=>'media/'+t.id+'.'+ext
const anchor=t=>'#trial/'+t.id
const flag=t=>`<span class="status ${t.verdict}">${t.verdict}</span>`
const head=(tag,title,body='')=>`<div><div class="eyebrow">${tag}</div><h2>${title}</h2>${body?'<p>'+body+'</p>':''}</div>`
const film=(t,caption,poster)=>`<figure><div class="media"><video muted playsinline preload="none" aria-label="${e(t.title+' '+t.level)}" poster="${poster||path(t,'jpg')}" src="${path(t,'mp4')}"></video><button class="play" aria-label="Play ${e(t.title+' '+t.level)}"><span></span></button><span class="time">0:05</span></div><figcaption>${caption||`<a class="under" href="${anchor(t)}">Trial details</a>${flag(t)}`}</figcaption></figure>`
const copy=(k,v)=>`<div class="copy"><small>${k}</small><p>${v}</p></div>`
function build(){
 const pair=trial('doors-infer')
 const rows=['infer','push','pull'].map((a,i)=>`<tr><th>${['Natural','Push','Pull'][i]}</th>${['blue','orange'].map(c=>{const t=trial(c+'-'+a);return `<td><a href="${anchor(t)}" class="${t.verdict}" aria-label="${t.title}, ${t.level}, ${t.verdict}">${t.verdict}</a></td>`}).join('')}</tr>`).join('')
 slides=[
 ['doors','Door test',`<section class="hero"><div><div class="eyebrow">The door test</div><h1>Push <br><em>or</em> pull<span>?</span></h1><p>Two doors. One instruction. Can FastPAN2 tell which way each door should open?</p><a class="under" href="${anchor(pair)}">Inspect the prompt</a></div>${film(pair,'<span class="cap">Push plate</span><span class="cap">Pull handle</span>','media/hero.jpg')}</section>`],
 ['hinges','The first failure',`<section class="detail">${head('Paired trial','Watch the hinges.','Reactor rewrites the prompt before generating video. Its plan gets both directions right. In the video, both doors swing toward us. The orange door even switches its hinge side.')}<div>${film(pair,'<span>Look at the orange door at 2.5 s</span><a class="under" href="#trial/doors-infer">Details</a>','media/start.jpg')}<button class="under" id="freeze">Show 2.5 s</button></div></section>`],
 ['isolate','Individual results',`<section class="score">${head('Single-door trials','3 of 6 matched.','We isolated each door and tried three instructions with the same seed. The orange door passed all three. The blue one missed all three.')}<div><table><thead><tr><th>Instruction</th><th>Blue plate</th><th>Orange handle</th></tr></thead><tbody>${rows}</tbody></table><p class="meta">Select a result to inspect the full clip and prompt. A brief swing counts if the direction and hinge side are correct.</p></div></section>`],
 ['diagnosis','Error analysis',`<section class="detail">${head('One failure, two causes','Where did it go wrong?','Hinge compares the submitted action, the rewritten plan and the rendered motion. That tells us where a wrong answer first appears.')}<div>${copy('Wrong plan','The blue door can swing away. Reactor’s rewrite says the stop blocks that push. <a class="under" href="#trial/blue-push">Watch the push</a>')}${copy('Wrong motion','With a natural instruction the rewrite correctly predicts a push. The video shows the plate coming toward the volunteer. <a class="under" href="#trial/blue-infer">Watch the swing</a>')}</div></section>`],
 ...experiments(),
 ['method','The pitch',`<section class="detail">${head('Why Hinge','Test the action before trusting the plan.','Hinge lets robotics teams check the consequences a world model predicts before using those predictions to choose an action.')}<div>${copy('Our benchmark','Start from a synthetic photo. State the expected outcome before generating. Change the action or the prompt detail, then check the motion against the constraint.')}${copy('What we measured',trials.length+' five-second FastPAN2 clips on Reactor. One run per case, seed 42, rewriting enabled. We reviewed the motion visually. The solo images had padded sides, which the model partly filled in. ' + '<a class="under" href="#trials">Review all trials</a>')}${copy('Next experiment','Repeat across seeds and compare against recordings of the same actions on real hardware. <a class="under" href="https://arxiv.org/pdf/2611.38268#page=16" target="_blank" rel="noopener">PAN 2 paper</a>')}</div></section>`]]
}

function show(idx){
 document.querySelector('.compare')?.stopPlayers?.();current=idx;last=slides[idx][0]
 $('deck').innerHTML=slides[idx][2]
 $('position').textContent=String(idx+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0')
 $('steps').innerHTML=slides.map(([id,name],i)=>`<button title="${name}" aria-label="${name}" aria-current="${idx===i}" data-go="${id}"></button>`).join('')
 $('prev').disabled=!idx
 $('next').textContent=idx===slides.length-1?'Restart':'Next slide'
 document.querySelectorAll('.play').forEach(b=>{
   const v=b.previousElementSibling, label=b.getAttribute('aria-label')
   b.onclick=()=>{if(!v.paused){v.pause();return}document.querySelectorAll('video').forEach(o=>{if(o!==v)o.pause()});if(v.currentTime>=4.98)v.currentTime=0;v.play().catch(()=>{b.hidden=true;b.style.display='none';v.controls=true})}
   v.onplay=()=>{b.classList.add('playing');b.setAttribute('aria-label','Pause')}
   v.onpause=()=>{b.classList.remove('playing');b.setAttribute('aria-label',label)}
 })
 syncPlayers()
 if($('freeze'))$('freeze').onclick=()=>{
   const original=document.querySelector('video');original.pause()
   original.load();original.poster='media/hinges.jpg'
   original.parentElement.querySelector('.time').textContent='2.50 s'
   original.onplaying=()=>{original.parentElement.querySelector('.time').textContent='0:05'}
 }
 window.scrollTo(0,0)
}
function popup(t){
 document.querySelector('.compare')?.stopPlayers?.();const m=$('modal')
 document.querySelectorAll('video').forEach(v=>v.pause())
 const top=`<div class="bar"><h2 id="dtitle">${t?e(t.title+' · '+t.level):'All trials ('+trials.length+')'}</h2><button id="close">Close</button></div>`
 m.innerHTML=top+(t?`<div class="view"><div><video src="${path(t,'mp4')}" poster="${path(t,'jpg')}" controls playsinline muted autoplay></video><div class="bar"><button class="under" id="share">Copy link</button><a class="under" href="${path(t,'mp4')}" target="_blank" rel="noopener">Open video</a></div></div><div>${flag(t)}<p>${e(t.observed)}</p><small>Expected</small><p>${e(t.target)}</p><small>Rewrite summary</small><p>${e(t.rewrite)}</p></div></div><details><summary>Original prompt</summary><p>${e(t.prompt)}</p></details><a class="under" href="#trials">All trials</a>`:`<div class="modalnav"><button aria-pressed="true" data-filter="">All</button><button data-filter="pilot">Door pilot</button><button data-filter="exit">Push bar</button><button data-filter="wood">Oak door</button><button data-filter="soda">Coke</button><button data-filter="tin">Can opener</button></div><div class="grid">${trials.map(r=>`<a class="tile" data-group="${trials.indexOf(r)<9?'pilot':r.id.split('-')[0]}" href="${anchor(r)}"><img loading="lazy" src="${path(r,'jpg')}" alt=""><span class="line"><strong>${e(r.title)}</strong>${flag(r)}</span><span class="line meta">${e(r.level)}</span></a>`).join('')}</div>`)
 if(!t){
   const filters=m.querySelectorAll('[data-filter]')
   for(const btn of filters)btn.onclick=()=>{
     filters.forEach(other=>other.setAttribute('aria-pressed',String(other===btn)))
     for(const item of m.querySelectorAll('.tile'))item.hidden=!!btn.dataset.filter&&btn.dataset.filter!==item.dataset.group
   }
 }
 if(!m.open)m.showModal()
 m.scrollTop=0
 $('close').onclick=()=>{location.hash=t&&fromLibrary?'trials':last}
 if(t)$('share').onclick=async()=>{try{await navigator.clipboard.writeText(location.href);$('share').textContent='Copied'}catch{window.prompt('Trial link',location.href)}}
}
function route(){
 const hash=location.hash.slice(1),t=hash.startsWith('trial/')?trial(hash.slice(6)):null
 if(hash==='trials'||t){if(!$('deck').children.length)show(0);fromLibrary=!!$('modal').querySelector('.grid');popup(t);return}
 $('modal').close();$('modal').innerHTML=''
 show(Math.max(0,slides.findIndex(s=>s[0]===hash)))
}
$('modal').oncancel=ev=>{ev.preventDefault();$('close').click()}
$('modal').onclick=ev=>{if(ev.target===$('modal'))$('close').click()}
$('prev').onclick=()=>{if(current)location.hash=slides[current-1][0]}
$('next').onclick=()=>location.hash=slides[(current+1)%slides.length][0]
$('library').onclick=()=>location.hash='trials'
$('steps').onclick=ev=>{if(ev.target.dataset.go)location.hash=ev.target.dataset.go}
if(!document.fullscreenEnabled)$('full').style.display='none'
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
document.addEventListener('keydown',ev=>{
 if(ev.target.tagName==='INPUT'||$('modal').open||ev.altKey||ev.ctrlKey||ev.metaKey)return
 if(ev.key==='ArrowLeft')$('prev').click()
 if(ev.key==='ArrowRight')$('next').click()
})
fetch('trials.json').then(r=>r.json()).then(data=>{trials=data;$('count').textContent=data.length;build();route();window.onhashchange=route}).catch(()=>{$('deck').textContent='Could not load trials. Reload this page to try again.'})
