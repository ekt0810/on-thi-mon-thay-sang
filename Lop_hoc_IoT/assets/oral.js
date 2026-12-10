/* Guided recall of the exact questions, with learner-owned, local self assessment. */
(function () {
  const course = window.IOT_COURSE;
  const {state, set} = window.SongProgress;
  const dialog = document.getElementById('review-dialog');
  function el(tag,text,cls) {
    const node=document.createElement(tag);
    if(text!==undefined) node.textContent=text;
    if(cls) node.className=cls;
    return node;
  }
  function button(text,click,cls='room-button') {
    const b=el('button',text,cls);
    b.type='button';b.onclick=click;return b;
  }
  function render(n,back) {
    const lesson=course[n-1], heading=document.getElementById('review-title'), body=document.getElementById('review-body');
    const rating=state.oralRating[n]||'';
    const ratingName = rating==='again'?'Cần ôn lại':rating==='explained'?'Đã tự giải thích':'Chưa tự đánh giá';
    const remaining=course.filter(q=>state.oralRating[q.n]==='again').length;
    const scored=course.filter(q=>state.oralRating[q.n]).length;
    heading.textContent='Luyện tự luận';body.replaceChildren();
    const nav=el('div',undefined,'oral-toolbar'), label=el('label','Chọn câu '), select=el('select');
    select.id='oral-pick';select.setAttribute('aria-label','Chọn câu tự luận');
    for(const q of course){
      const o=el('option',q.n+'. '+q.title);o.value=q.n;o.selected=q.n===n;select.append(o);
    }
    select.onchange=()=>render(Number(select.value),back);label.append(select);nav.append(label);
    const nextGap=button('Ôn câu còn vướng',()=>{
      const gap=course.slice(n).concat(course.slice(0,n)).find(q=>state.oralRating[q.n]==='again');
      if(gap)render(gap.n,back);
    });
    if(remaining)nav.append(nextGap);
    body.append(nav,el('p',scored+'/31 câu đã tự đánh giá · '+remaining+' câu cần ôn lại','room-meta'));
    const card=el('section',undefined,'oral-card');
    card.append(el('p','Câu '+n+' · '+ratingName,'oral-number'),el('h3',lesson.prompt));
    const bilingual=el('details',undefined,'oral-english');bilingual.append(el('summary','Xem câu hỏi tiếng Anh'));
    const orig=el('p',lesson.study.originalEnglish);orig.lang='en';bilingual.append(orig);card.append(bilingual);
    const prompt=el('label','Trả lời thành tiếng hoặc ghi ý chính trước khi mở đáp án.','oral-label');
    prompt.htmlFor='oral-answer';const answer=el('textarea',undefined,'notes');answer.id='oral-answer';
    answer.value=state.oralNotes[n]||'';answer.placeholder='Nêu khái niệm, giải thích cơ chế, rồi chọn một ví dụ.';
    const hint=el('p','','hint');hint.setAttribute('role','status');
    answer.oninput=()=>{hint.textContent=set('oralNotes',answer.value,n)?'Đã lưu bài viết trên máy này.':'Bài viết đang được giữ trong phiên này.';};
    card.append(prompt,answer,hint);body.append(card);
    const reveal=el('details',undefined,'sheet oral-key');reveal.append(el('summary','Đối chiếu 3 ý của đề gốc'));
    const list=el('ol',undefined,'oral-criteria');for(const text of lesson.study.examCriteria)list.append(el('li',text));
    reveal.append(list);
    const actions=el('div',undefined,'oral-actions');
    for(const [value,text] of [['again','Cần ôn lại'],['explained','Đã tự giải thích']]){
      const b=button(text,()=>{
        const stored=set('oralRating',value,n);
        card.querySelector('.oral-number').textContent='Câu '+n+' · '+text;
        render(n,back);
        const note=body.querySelector('.oral-saved');note.textContent=stored?'Đã lưu tự đánh giá.':'Tự đánh giá được giữ trong phiên này.';
        body.querySelector('.oral-next').focus({preventScroll:true});
      });
      b.setAttribute('aria-pressed',String(rating===value));actions.append(b);
    }
    reveal.append(el('p','Bạn tự đánh giá sau khi so câu trả lời với ba ý trên.','oral-guide'),actions);
    body.append(reveal,el('p','','hint oral-saved'));
    const controls=el('div',undefined,'room-controls');
    controls.append(button('Về lộ trình',back),
      button('Mở bài giảng '+n,()=>{dialog.close();document.querySelector('[data-tab=lesson]').click();location.hash='bai-'+String(n).padStart(2,'0');document.getElementById('lesson-title').focus();}),
      button(n===course.length?'Về câu 1':'Câu tiếp →',()=>render(n%course.length+1,back),'cta oral-next'));
    body.append(controls);set('oralLast',n);dialog.scrollTop=0;heading.focus({preventScroll:true});
  }
  window.openOralPractice=(back,n)=>render(n||state.oralLast||1,back);
})();
