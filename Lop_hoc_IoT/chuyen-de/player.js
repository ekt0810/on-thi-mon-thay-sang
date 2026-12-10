(() => {
  'use strict';
  const bank=window.SONG_LECTURES, film=document.getElementById('film');
  const library=document.getElementById('library'), markers=document.getElementById('markers');
  const speed=document.getElementById('speed'), play=document.getElementById('play');
  const status=document.getElementById('status'), board=document.getElementById('board');
  const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
  const el=(tag,text)=>{const node=document.createElement(tag);if(text!==undefined)node.textContent=text;return node;};
  let active=null,requested=null,autoplay=false,currentQuestion=0;

  function updateChapter() {
    if(!active || requested!==null)return;
    const chapter=active.chapters.filter(c=>c.start<=film.currentTime+.02).at(-1)||active.chapters[0];
    if(currentQuestion===chapter.n)return;
    currentQuestion=chapter.n;
    for(const a of markers.querySelectorAll('a'))a.setAttribute('aria-current',String(+a.dataset.n===chapter.n));
    board.href='../index.html#bai-'+String(chapter.n).padStart(2,'0');
    board.textContent='Mở bảng học · Câu '+chapter.n;
  }
  function resumeAtTarget(){
    if(requested===null || film.readyState<1 || !film.currentSrc.endsWith('/'+active.slug+'.mp4'))return;
    film.currentTime=requested;requested=null;updateChapter();
    if(autoplay)film.play().catch(()=>{});
  }
  function openQuestion(num,begin=false) {
    const item=bank.find(f=>f.chapters.some(c=>c.n===num))||bank[0];
    const chapter=item.chapters.find(c=>c.n===num)||item.chapters[0];
    const changed=item!==active;active=item;autoplay=begin;requested=chapter.start;currentQuestion=0;
    if(changed){
      film.pause();status.textContent='';markers.replaceChildren();
      document.getElementById('name').textContent=item.title;
      document.getElementById('position').textContent='Câu '+item.range+' · '+clock(Math.round(item.duration));
      document.title=item.title+' · Sóng';
      document.getElementById('direct').href=item.slug+'.mp4';
      for(const c of item.chapters){
        const a=el('a'),li=el('li'),label=el('span'),q=el('span','Câu '+c.n);
        a.href='#cau-'+c.n;a.dataset.n=c.n;q.className='q';label.append(q,document.createTextNode(c.title));
        a.append(el('time',clock(c.start)),label);li.append(a);markers.append(li);
        a.onclick=e=>{e.preventDefault();navigate(c.n,true);};
      }
      for(const a of library.children)a.setAttribute('aria-current',String(a.dataset.slug===item.slug));
      film.poster=item.slug+'.jpg';film.src=item.slug+'.mp4';film.load();
    }
    resumeAtTarget();
  }
  function navigate(n,begin){
    const hash='#cau-'+n;
    if(location.hash!==hash)history.pushState(null,'',hash);
    openQuestion(n,begin);
  }
  function fromHash(){const m=location.hash.match(/^#cau-(\d+)$/);openQuestion(m?Number(m[1]):1);}
  bank.forEach((f,i)=>{
    const a=el('a');a.href='#cau-'+f.chapters[0].n;a.dataset.slug=f.slug;
    a.append(el('small','Chuyên đề '+(i+1)+' · '+clock(Math.round(f.duration))),el('span',f.title));
    a.onclick=e=>{e.preventDefault();navigate(f.chapters[0].n,false);};library.append(a);
  });
  film.addEventListener('loadedmetadata',()=>{film.playbackRate=+speed.value;resumeAtTarget();});
  film.addEventListener('timeupdate',updateChapter);film.addEventListener('seeked',updateChapter);
  film.addEventListener('error',()=>{status.textContent='Trình duyệt chưa đọc được video. Bạn có thể dùng liên kết Mở MP4 riêng.';});
  function sync(){play.textContent=film.paused?(film.currentTime>0&&!film.ended?'▶ Phát tiếp':'▶ Phát bài giảng'):'Ⅱ Tạm dừng';}
  for(const e of ['play','pause','ended','emptied','seeked'])film.addEventListener(e,sync);
  play.onclick=()=>{if(film.paused)film.play().catch(()=>{});else film.pause();};
  speed.onchange=()=>{film.playbackRate=+speed.value;};
  window.addEventListener('hashchange',fromHash);fromHash();
})();
