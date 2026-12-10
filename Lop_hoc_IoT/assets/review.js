(function () {
  'use strict';
  const model = window.SongReview;
  const course = window.IOT_COURSE;
  const chapters = ['Nền tảng kênh truyền', 'Hiệu năng và chống fading', 'Dung lượng và CSI', 'Ứng dụng trong IoT'];
  const dialog = document.getElementById('review-dialog');
  const body = document.getElementById('review-body');
  const heading = document.getElementById('review-title');
  let current = null;
  let index = 0;

  function el(tag, text, cls) {
    const e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function button(label, handler, cls = 'room-button') {
    const b = el('button', label, cls);
    b.type = 'button'; b.addEventListener('click', handler);
    return b;
  }
  function name(slot) {
    if (slot === 'diagnostic') return 'Kiểm tra đầu vào';
    if (slot === 'mock') return 'Thi thử toàn môn';
    if (slot === 'mistakes') return 'Ôn câu còn vướng';
    return 'Chương ' + slot.slice(-1) + ' · ' + chapters[Number(slot.slice(-1))-1];
  }
  function title(text, focus=false) {
    heading.textContent = text;
    if (focus) heading.focus({preventScroll:true});
    dialog.scrollTop = 0;
  }
  function openLesson(n) {
    dialog.close();
    document.querySelector('[data-tab="lesson"]').click();
    location.hash = 'bai-' + String(n).padStart(2,'0');
    document.getElementById('lesson-title').focus({preventScroll:true});
    window.scrollTo(0,0);
  }
  function enter(slot, fresh=false) {
    const saved = model.load(slot);
    current = fresh || !saved ? model.start(slot) : saved;
    if (!current) { home(true); return; }
    index = model.cursor(current);
    if (current.finished) results(true); else question(true);
  }
  function entry(slot, description, host) {
    const old = model.load(slot);
    const card = el('section', undefined, 'route-card');
    card.append(el('h3', name(slot)),el('p',description));
    const label = old ? (old.finished ? 'Xem kết quả' : 'Tiếp tục làm') : 'Bắt đầu';
    const start = button(label,()=>enter(slot),old || slot==='diagnostic'?'cta':'room-button');
    start.dataset.slot = slot;
    card.append(start);
    if(old?.finished && (slot!=='mistakes'||model.mistakes().length)) {
      card.append(button('Làm lượt mới',()=>enter(slot,true),'text-button'));
    }
    host.append(card);
  }
  function home(focus=false) {
    current = null; body.replaceChildren(); title('Lộ trình ôn tập',focus);
    body.append(el('p','Mới bắt đầu? Làm 8 câu đầu vào. Khi chấm xong, chọn bài cần học lại, xem ví dụ rồi thử một câu có dữ kiện khác.','room-intro'));
    const routes = el('div',undefined,'routes');
    entry('diagnostic','Hai câu mỗi chương. Có thể chọn “Chưa biết” để xác định chỗ cần học trước.',routes);
    entry('mock','31 câu, mỗi bài một tình huống. Xem điểm và lời giải sau khi nộp cả lượt.',routes);
    const oral=el('section',undefined,'route-card oral-route');
    oral.append(el('h3','Tự luận theo đề gốc'),el('p','Trả lời từng câu bằng lời của bạn. Mở ba ý đối chiếu, tự đánh dấu câu cần ôn rồi quay lại sau.'));
    const startOral=button('Luyện tự luận',()=>window.openOralPractice(()=>home(true)));
    startOral.id='start-oral';oral.append(startOral);
    routes.append(oral);body.append(routes);
    const gaps = model.mistakes().length;
    if(gaps || model.load('mistakes')) {
      const gapSection = el('div',undefined,'gap-entry');
      entry('mistakes',gaps + ' bài cần ôn theo lần tự kiểm hoặc lượt luyện gần nhất.',gapSection);
      body.append(gapSection);
    }
    body.append(el('h3','Luyện theo chương'));
    const list = el('div',undefined,'chapter-routes');
    chapters.forEach((chapter,i)=>{
      const slot='chapter'+(i+1), s=model.load(slot);
      const count=course.filter(q=>q.group===i+1).length;
      const row=el('div',undefined,'chapter-route');
      row.append(el('span',chapter),el('small',count+' câu'));
      const b=button(s?(s.finished?'Kết quả':'Tiếp tục'):'Luyện',()=>enter(slot));
      b.dataset.slot=slot;row.append(b);
      if(s?.finished)row.append(button('Lượt mới',()=>enter(slot,true),'text-button'));
      list.append(row);
    });
    body.append(list);
    const applied=button('Mở 4 bài thực hành tổng hợp',()=>{
      dialog.close();
      document.getElementById('open-practice').click();
    },'room-button');
    applied.id='review-open-practice';body.append(applied);
    if(!model.canPersist())body.append(el('p','Trình duyệt đang giữ lượt làm trong phiên hiện tại. Đóng trang có thể làm mất tiến độ.','hint'));
  }

  function question(focus=false) {
    const s=current, item=s.items[index], v=model.bank.get(item.id);
    body.replaceChildren(); title(name(s.slot),focus);
    const meta=el('p','Câu '+(index+1)+' / '+s.items.length+' · '+chapters[course[v.n-1].group-1], 'room-meta');
    const prog=el('progress');prog.max=s.items.length;prog.value=s.items.filter((_,i)=>model.answer(s,i)!==null).length;prog.setAttribute('aria-label','Số câu đã trả lời');
    body.append(meta,prog);
    const form=el('form');form.id='review-form';
    const fields=el('fieldset');fields.className='exam-field';
    const legend=el('legend',v.prompt);fields.append(legend);
    const answers=el('div',undefined,'choices');const saved=model.answer(s,index);
    const next=el('button',index===s.items.length-1?'Nộp và xem kết quả':'Câu tiếp →','cta');
    next.type='submit';next.disabled=saved===null;
    for(const opt of [...item.order,-1]){
      const label=el('label',undefined,'choice'+(opt===-1?' unknown-choice':''));
      const radio=el('input');radio.type='radio';radio.name='review-answer';radio.value=opt;radio.checked=saved===opt;
      label.append(radio,el('span',opt===-1?'Chưa biết':v.options[opt]));answers.append(label);
      radio.addEventListener('change',()=>{
        if(!model.select(s,index,opt)){home(true);return;}
        next.disabled=false;
        prog.value=s.items.filter((_,i)=>model.answer(s,i)!==null).length;
      });
    }
    fields.append(answers);form.append(fields);
    const controls=el('div',undefined,'room-controls');
    const back=button('← Câu trước',()=>{index--;model.cursor(s,index);question(true);});back.disabled=index===0;
    controls.append(back,next);form.append(controls);
    form.addEventListener('submit',e=>{
      e.preventDefault();if(model.answer(s,index)===null)return;
      if(index<s.items.length-1){index++;model.cursor(s,index);question(true);}
      else{
        const done=model.finish(s);
        if(done){current=done;results(true);}
        else{const missing=s.items.findIndex((_,i)=>model.answer(s,i)===null);if(missing>=0){index=missing;question(true);}else home(true);}
      }
    });
    body.append(form,button('Về lộ trình',()=>home(true),'text-button'));
    body.append(el('p',model.canPersist()?'Lựa chọn được lưu trên trình duyệt này. Bạn có thể đóng và làm tiếp.':'Lựa chọn chỉ được giữ trong phiên đang mở.','hint'));
  }

  function results(focus=false) {
    const s=current;
    body.replaceChildren();title('Kết quả · '+name(s.slot),focus);
    const rows=s.items.map((item,i)=>({variant:model.bank.get(item.id),answer:model.answer(s,i)}));
    const right=rows.filter(r=>r.answer===0).length, unknown=rows.filter(r=>r.answer===-1).length;
    const wrong=rows.length-right-unknown;
    body.append(el('p',right+' / '+rows.length+' câu đúng','score-total'),
      el('p',wrong+' câu sai · '+unknown+' câu chưa biết. Kết quả phản ánh lượt làm này.','room-meta'));
    const breakdown=el('div',undefined,'score-chapters');
    chapters.forEach((chapter,i)=>{
      const group=rows.filter(r=>course[r.variant.n-1].group===i+1);
      if(group.length)breakdown.append(el('span',chapter+'  '+group.filter(r=>r.answer===0).length+'/'+group.length));
    });
    body.append(breakdown);
    const gaps=rows.filter(r=>r.answer!==0).sort((a,b)=>a.variant.n-b.variant.n);
    if(gaps.length){
      const q=course[gaps[0].variant.n-1];
      const plan=el('section',undefined,'result-next');plan.append(el('h3','Bài nên học tiếp'),el('p',q.study.brief),
        button('Mở bài '+q.n+' · '+q.title,()=>openLesson(q.n),'cta'));
      body.append(plan);
    } else body.append(el('p','Bạn đã giải đúng toàn bộ lượt này. Hãy thử giải thích bằng lời và làm một lượt có dữ kiện khác.','room-intro'));
    body.append(el('h3','Đối chiếu từng câu'));
    rows.forEach((r,i)=>{
      const d=el('details',undefined,'sheet review-detail'),v=r.variant;
      d.dataset.question=v.id;
      const result=r.answer===0?'Đúng':r.answer===-1?'Chưa biết':'Sai';
      d.append(el('summary',(i+1)+'. '+result+' · Bài '+v.n+' · '+course[v.n-1].title));
      const explanation=el('div',undefined,'body-text');explanation.append(el('p',v.prompt));
      if(r.answer!==0)explanation.append(el('p','Bạn chọn: '+(r.answer===-1?'Chưa biết':v.options[r.answer])));
      const correct=el('p');correct.append(el('strong','Đáp án: '+v.options[0]));explanation.append(correct,el('p',v.why),button('Học lại bài '+v.n,()=>openLesson(v.n),'text-button'));
      d.append(explanation);body.append(d);
    });
    const controls=el('div',undefined,'room-controls');controls.append(button('Về lộ trình',()=>home(true)));
    if(model.mistakes().length)controls.append(button('Luyện các bài còn vướng',()=>enter('mistakes',true),'cta'));
    body.append(controls);
  }
  document.getElementById('open-review').addEventListener('click',()=>{
    document.getElementById('film').pause();home();dialog.showModal();heading.focus();
  });
  document.getElementById('close-review').addEventListener('click',()=>dialog.close());
})();
