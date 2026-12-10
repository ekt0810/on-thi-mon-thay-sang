(function(){
'use strict';
const course=window.IOT_COURSE, parts=['Nền tảng kênh truyền','Hiệu năng và chống fading','Dung lượng và CSI','Ứng dụng trong IoT'], roman=['I','II','III','IV'];
const $=s=>document.getElementById(s);
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}
const two=n=>String(n).padStart(2,'0'), clock=t=>`${Math.floor(t/60)}:${two(Math.floor(t%60))}`;
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[đĐ]/g,'d').toLowerCase().trim();
const {state, set:store} = window.SongProgress;
function hash(){const m=location.hash.match(/^#bai-(\d{1,2})$/);return m&&+m[1]>=1&&+m[1]<=31?+m[1]:null;}
let n=hash()||Math.max(1,Math.min(31,+state.last||1)),tab='lesson',mediaId=0,selection=null,lastWrite=-1;
const opened=new Set([course[n-1].group]),film=$('film'),panel=$('panel');
function status(){const count=course.filter(q=>state.passed[q.n]).length;$('progress').value=count;$('progress-text').textContent=`Đã tự kiểm đúng ${count}/31`;}
const narrow = window.matchMedia('(max-width: 740px)');
function menu(on, returnFocus=false){
 const active = narrow.matches && on;
 document.body.classList.toggle('menu-open',active);
 $('menu').setAttribute('aria-expanded',String(active));$('shade').hidden=!active;
 $('sidenav').inert=narrow.matches&&!active;$('main').inert=active;
 if(active)$('find').focus();else if(returnFocus&&narrow.matches)$('menu').focus();
}
narrow.addEventListener('change',()=>menu(false));
function nav(){
 const root=$('curriculum'),query=fold($('find').value);root.replaceChildren();let matches=0;
 for(let g=1;g<=4;g++){
  const exact=query.match(/^(?:cau\s*|bai\s*)?0*(\d{1,2})$/);
  const list=course.filter(q=>q.group===g&&(exact?q.n===Number(exact[1]):!query||fold(`${q.title} ${q.prompt} ${q.caseTitle} câu ${q.n} ${two(q.n)}`).includes(query)));
  if(!list.length)continue;matches+=list.length;const box=el('section','group'),btn=el('button','group-title'),open=!!query||opened.has(g);
  btn.append(el('span','roman',roman[g-1]),el('span','',parts[g-1]),el('span','chev',open?'−':'+'));btn.setAttribute('aria-expanded',String(open));
  btn.onclick=()=>{if(query)return;if(open)opened.delete(g);else opened.add(g);nav();};box.append(btn);
  if(open)for(const q of list){const b=el('button','lesson-link'+(n===q.n?' active':'')+(state.passed[q.n]?' done':''));b.dataset.lesson=q.n;
   b.setAttribute('aria-label',`Câu ${q.n}. ${q.title}${state.passed[q.n]?', đã tự kiểm đúng':''}`);if(n===q.n)b.setAttribute('aria-current','page');b.append(el('span','idx',state.passed[q.n]?'✓':two(q.n)),el('span','',q.title));b.onclick=()=>go(q.n);box.append(b);}
  root.append(box);
 }
 if(!matches)root.append(el('p','empty','Không tìm thấy bài phù hợp.'));
}
function rich(s){const frag=document.createDocumentFragment();for(const t of s.split(/(\*\*.*?\*\*)/g)){frag.append(t.startsWith('**')&&t.endsWith('**')?el('strong','',t.slice(2,-2)):document.createTextNode(t));}return frag;}
function paragraphs(items){const box=el('div','body-text');for(const item of items){
 if(typeof item==='string'){const p=el('p');p.append(rich(item));box.append(p);}
 else{const outer=el('div','table-wrap'),t=el('table');item.t.forEach((row,i)=>{const tr=el('tr');row.forEach(val=>tr.append(el(i?'td':'th','',val)));t.append(tr);});outer.append(t);box.append(outer);}
}return box;}
function details(label,body,on=false){const d=el('details','sheet');d.open=on;d.append(el('summary','',label),body);return d;}
function highlight(){if(tab!=='transcript')return;for(const b of panel.querySelectorAll('.cue'))b.classList.toggle('now',film.currentTime>=+b.dataset.start&&film.currentTime<+b.dataset.end);}
function view(){
 const q=course[n-1];panel.replaceChildren();panel.setAttribute('aria-labelledby','tab-'+tab);
 for(const b of document.querySelectorAll('[data-tab]')){const on=b.dataset.tab===tab;b.id='tab-'+b.dataset.tab;b.setAttribute('aria-controls','panel');b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;}
 if(tab==='lesson'){
  panel.append(el('h2','','Câu hỏi ôn tập'),el('p','prompt',q.prompt));
  const concept=el('p','concept');concept.append(el('strong','','Hiểu nhanh. '),document.createTextNode(q.study.brief));panel.append(concept);
  const vocab=el('dl','vocabulary');
  for(const [term,meaning] of window.lessonVocabulary(n))vocab.append(el('dt','',term),el('dd','',meaning));
  panel.append(details('Tra ký hiệu và thuật ngữ của bài',vocab));
  const lab=window.makeLab(n);if(lab)panel.append(lab);
  panel.append(details('Lời giải và nguyên lý',paragraphs(q.body),!lab),details(q.caseTitle,paragraphs([q.scenario,...q.steps])));
  const oral=el('section','oral');oral.append(el('h3','','Tập trả lời tự luận'),el('p','',q.study.oral));
  const checklist=el('ul','oral-criteria');q.study.criteria.forEach(criterion=>checklist.append(el('li','',criterion)));
  oral.append(details('Đối chiếu 3 ý trong câu trả lời',checklist));panel.append(oral);
  const links=el('div','refs');for(const [name,url] of q.sources){const a=el('a','',name);a.href=url;a.rel='noopener noreferrer';a.target='_blank';links.append(a);}panel.append(details('Tài liệu đọc sâu',links));
 }else if(tab==='transcript'){
  panel.append(el('h2','','Lời giảng theo thời gian'));q.cues.forEach((c,i)=>{if(!i||c.scene!==q.cues[i-1].scene)panel.append(el('h3','',q.scenes[c.scene-1]));
   const b=el('button','cue');b.dataset.start=c.start;b.dataset.end=c.end;b.append(el('time','',clock(c.start)),el('span','',c.text));b.onclick=()=>{film.currentTime=c.start;film.play().catch(()=>{});};panel.append(b);});highlight();
 }else if(tab==='quiz'){
  panel.append(el('h2','','Tự kiểm tra'),el('p','prompt',q.test));const form=el('form'),choices=el('div','choices'),grade=state.grades[n];
  q.choices.forEach((text,i)=>{const label=el('label','choice'),radio=el('input');radio.type='radio';radio.name='answer';radio.value=i;radio.checked=(selection??grade)===i;label.append(radio,el('span','',text));choices.append(label);});
  const check=el('button','cta','Kiểm tra đáp án');check.type='submit';check.disabled=(selection??grade)==null;form.append(choices,check);panel.append(form);
  form.onchange=e=>{selection=+e.target.value;check.disabled=false;panel.querySelector('.feedback')?.remove();};
  form.onsubmit=e=>{e.preventDefault();const value=new FormData(form).get('answer');if(value===null)return;const choice=+value;store('grades',choice,n);store('gradedAt',Date.now(),n);if(choice===q.correct)store('passed',true,n);selection=null;status();nav();view();$('announcement').textContent=choice===q.correct?'Đáp án đúng. Đã trả lời đúng câu tự kiểm.':'Đáp án chưa đúng.';};
  if(grade!=null&&selection==null){const correct=grade===q.correct;const fb=el('div',correct?'feedback':'feedback wrong');fb.setAttribute('role','status');fb.append(el('strong','',correct?'Chính xác · Đã trả lời đúng câu tự kiểm':'Chưa chính xác'),el('p','',q.answer));panel.append(fb);}
 }else{
  panel.append(el('h2','','Vở ghi của bài này'));const area=el('textarea','notes');area.setAttribute('aria-label','Ghi chú cá nhân');area.placeholder='Ghi lại cách giải hoặc điều bạn còn vướng…';area.value=state.notes[n]||'';
  const hint=el('p','hint','Ghi chú được lưu trong trình duyệt trên máy này.');area.oninput=()=>{hint.textContent=store('notes',area.value,n)?'Đã lưu trên máy này.':'Trình duyệt chưa cho phép lưu ghi chú.';};panel.append(area,hint);
 }
}
function remember(){if(mediaId&&Number.isFinite(film.duration)&&film.currentTime>0){store('positions',film.ended?0:film.currentTime,mediaId);}}
function openLesson(id,scroll){
 remember();mediaId=0;film.pause();n=id;store('last',n);const q=course[n-1];tab='lesson';selection=null;lastWrite=-1;opened.add(q.group);
 const stem=`videos/bai-${two(n)}`;film.poster=stem+'.jpg';film.src=stem+'.mp4';film.load();$('file-link').href=stem+'.mp4';$('film-error').hidden=true;
 $('long-lecture-link').href='chuyen-de/index.html#cau-'+n;
 $('lesson-title').textContent=q.title;$('location').textContent=`Chương ${roman[q.group-1]}  /  ${parts[q.group-1]}`;$('lesson-count').textContent=`Câu ${two(n)} / 31`;$('duration').textContent=clock(Math.round(q.duration));document.title=`${q.title} · Sóng`;$('previous').disabled=n===1;$('next').disabled=n===31;nav();status();view();menu(false);
 if(scroll){window.scrollTo({top:0,behavior:'instant'});$('lesson-title').focus({preventScroll:true});}
}
function go(id){if(id<1||id>31)return;if(n===id){menu(false);$('lesson-title').focus({preventScroll:true});return;}location.hash=`bai-${two(id)}`;}
film.addEventListener('loadedmetadata',()=>{if(!film.currentSrc.endsWith(`bai-${two(n)}.mp4`))return;mediaId=n;const pos=+state.positions[n];if(pos>0&&pos<film.duration-1)film.currentTime=pos;film.playbackRate=+$('speed').value;});
film.addEventListener('timeupdate',()=>{highlight();const t=Math.floor(film.currentTime);if(t>0&&t%4===0&&t!==lastWrite){lastWrite=t;remember();}});
film.addEventListener('pause',remember);film.addEventListener('ended',()=>{if(mediaId){store('positions',0,mediaId);}});
film.addEventListener('error',()=>{$('film-error').hidden=false;});
const speed=Number(state.speed);$('speed').value=speed===.75?'.75':String([1,1.25,1.5,2].includes(speed)?speed:1);
$('speed').onchange=()=>{store('speed',+$('speed').value);film.playbackRate=state.speed;};
$('previous').onclick=()=>go(n-1);$('next').onclick=()=>go(n+1);$('find').oninput=nav;$('menu').onclick=()=>menu(!document.body.classList.contains('menu-open'));$('shade').onclick=()=>menu(false,true);
document.addEventListener('keydown',e=>{
 if(!document.body.classList.contains('menu-open')||document.querySelector('dialog[open]'))return;
 if(e.key==='Escape'){e.preventDefault();menu(false,true);}
 if(e.key==='Tab'){
   const focusable=[$('menu'),...$('sidenav').querySelectorAll('button:not(:disabled),input')];
   if(e.shiftKey&&document.activeElement===focusable[0]){e.preventDefault();focusable.at(-1).focus();}
   else if(!e.shiftKey&&document.activeElement===focusable.at(-1)){e.preventDefault();focusable[0].focus();}
 }
});
window.addEventListener('song:progress',e=>{if(e.detail.field==='passed'){nav();status();}});

const tabs=[...document.querySelectorAll('[data-tab]')];tabs.forEach((b,i)=>{b.onclick=()=>{tab=b.dataset.tab;view();};b.onkeydown=e=>{if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const target=tabs[(i+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length];target.click();target.focus();};});
document.querySelector('a.skip').addEventListener('click',e=>{e.preventDefault();$('lesson-title').focus();$('lesson-title').scrollIntoView({block:'center'});});
window.addEventListener('hashchange',()=>openLesson(hash()||1,true));window.addEventListener('pagehide',remember);
$('course-meta').textContent=`4 chương · 31 bài giảng · ${Math.round(course.reduce((s,q)=>s+q.duration,0)/60)} phút`;
openLesson(n,false);
})();
(function(){const film=document.getElementById('film');const play=document.getElementById('play-toggle');function sync(){play.textContent=film.paused?(film.currentTime>0&&!film.ended?'▶ Phát tiếp':'▶ Phát bài giảng'):'Ⅱ Tạm dừng';}play.onclick=()=>{if(film.paused){film.play().catch(sync);}else film.pause();};['play','pause','ended','emptied','loadedmetadata','seeked'].forEach(e=>film.addEventListener(e,sync));sync();})();
