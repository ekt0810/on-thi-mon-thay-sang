/* Worked examples share the same datasets as the written cases. Open a film after trying the case. */
(function () {
  const dialogs = document.getElementById('practice-dialog');
  const format = seconds => Math.floor(seconds / 60)+':'+String(Math.floor(seconds%60)).padStart(2,'0');
  function node(tag, text, className) {
    const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(className)e.className=className;return e;
  }
  function pause() {dialogs.querySelector('video')?.pause();}
  dialogs.addEventListener('close',pause);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
  window.workshopPlayer = index => {
    const item=window.SONG_WORKSHOPS[index];
    const box=node('details',undefined,'sheet workshop-film');
    box.append(node('summary','Xem video giải từng bước · '+format(Math.round(item.duration))));
    let video;
    box.addEventListener('toggle',()=>{
      if(!box.open){video?.pause();return;}
      if(video)return;
      const wrap=node('div',undefined,'workshop-content');
      video=node('video');video.controls=true;video.playsInline=true;video.preload='metadata';
      video.setAttribute('aria-label','Video chữa bài · '+item.title);
      video.poster='ateliers/'+item.key+'.jpg';video.src='ateliers/'+item.key+'.mp4';wrap.append(video);
      const chapters=node('div',undefined,'workshop-chapters');chapters.setAttribute('aria-label','Mốc video');
      for(const chapter of item.chapters){
        const b=node('button',format(chapter.start)+' · '+chapter.title);b.type='button';
        b.onclick=()=>{video.currentTime=chapter.start;video.play().catch(()=>{});};chapters.append(b);
      }
      wrap.append(chapters);
      const transcript=node('details',undefined,'workshop-transcript');transcript.append(node('summary','Đọc lời giải theo mốc'));
      for(let i=0;i<item.chapters.length;i++){
        transcript.append(node('h4',item.chapters[i].title));
        for(const cue of item.cues.filter(c=>c.scene===i+1)){
          const b=node('button',undefined,'cue');b.type='button';
          b.append(node('time',format(cue.start)),node('span',cue.text));
          b.onclick=()=>{video.currentTime=cue.start;video.play().catch(()=>{});};transcript.append(b);
        }
      }
      const direct=node('a','Mở MP4 riêng');direct.href=video.src;direct.target='_blank';direct.rel='noopener';
      wrap.append(transcript,direct);box.append(wrap);
    });
    return box;
  };
})();
