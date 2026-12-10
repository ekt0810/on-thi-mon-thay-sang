(function(){
 const field=(label,initial,min,max,step=1)=>({label,initial,min,max,step});
 const show=x=>new Intl.NumberFormat('vi-VN',Math.abs(x)>0 && Math.abs(x)<.001?{maximumSignificantDigits:3}:{maximumFractionDigits:3}).format(x===0?0:x);
 const labs={
  1:{title:'Thử đóng cửa trên tuyến thu',fields:[field('Suy hao thêm (dB)',6,0,40,.5)],explain:'Dự trữ = công suất thu − độ nhạy. Độ nhạy −118 dBm, dự trữ yêu cầu 10 dB.',calc:([loss])=>`Công suất thu ${show(-105-loss)} dBm · Dự trữ ${show(13-loss)} dB · ${13-loss>=10?'Đạt':'Chưa đạt'} mục tiêu.`},
  2:{title:'Đổi công suất từ dBm sang mW',fields:[field('Công suất (dBm)',4,-150,50,.5)],explain:'Công suất theo mW = 10 mũ (mức dBm chia 10).',calc:([db])=>`${show(db)} dBm tương đương ${(10**(db/10)).toLocaleString('vi-VN',{maximumSignificantDigits:4})} mW.`},
  4:{title:'Đổi khoảng cách và môi trường',fields:[field('Tỷ số khoảng cách',2,.1,100,.1),field('Hệ số n',3,1,6,.1)],explain:'Suy hao tăng thêm = 10 × n × log₁₀(d₂/d₁).',calc:([r,n])=>`Thay đổi suy hao trung vị ${show(10*n*Math.log10(r))} dB.`},
  8:{title:'Cận BER khi chưa thấy lỗi',fields:[field('Phép thử độc lập',10000,1,10000000)],explain:'Cận trên nhị thức một phía 95% chính xác cho 0 lỗi bằng 1 − 0,05^(1/N).',calc:([n])=>`BER có cận trên ${(-Math.expm1(Math.log(.05)/n)).toLocaleString('vi-VN',{maximumSignificantDigits:3})} ở mức tin cậy 95%.`},
  12:{title:'So ba cách kết hợp',fields:[field('SNR A (tuyến tính)',9,0,100,.1),field('SNR B (tuyến tính)',1,0,100,.1)],explain:'Giả sử các nhánh đã đồng pha, cùng phương sai tạp âm và tạp âm độc lập.',calc:([a,b])=>`SC = ${show(Math.max(a,b))} · EGC = ${show((Math.sqrt(a)+Math.sqrt(b))**2/2)} · MRC = ${show(a+b)} (SNR tuyến tính).`},
  13:{
    title:'Outage hai nhánh khi biết hoặc chưa biết tương quan',
    fields:[field('Outage A (%)',5,0,100,.1),field('Outage B (%)',10,0,100,.1),
      {label:'Quan hệ hai nhánh',initial:0,options:[[0,'Độc lập'],[1,'Chưa có số đo đồng thời'],[2,'Mọi lần hỏng của nhánh ít hỏng đều trùng']]}],
    explain:'Bộ chọn mất liên lạc khi cả hai nhánh cùng dưới ngưỡng. Nếu chỉ biết hai tỷ lệ riêng, cận dưới là max(0, A + B − 100) và cận trên là min(A, B), tính theo phần trăm.',
    calc:([a,b,mode])=>{
      const low=Math.max(0,a+b-100),high=Math.min(a,b);
      if(mode===1)return `Cả hai dưới ngưỡng trong khoảng ${show(low)}% đến ${show(high)}%. Đo cặp nhánh cùng thời điểm để thu hẹp khoảng.`;
      const joint=mode===0?a*b/100:high;
      return `Cả hai dưới ngưỡng ${show(joint)}% · Còn ít nhất một nhánh ${show(100-joint)}%.`;
    }
  },
  15:{title:'Thêm một đường tới đích',fields:[field('Hỏng chặng 1 (%)',10,0,100,.1),field('Hỏng chặng 2 (%)',10,0,100,.1),field('Hỏng trực tiếp (%)',10,0,100,.1)],explain:'Các chặng và đường trực tiếp độc lập. Đích dùng bất kỳ bản nào nhận đúng.',calc:([a,b,c])=>{const f=1-(1-a/100)*(1-b/100);return `Hỏng tuyến nối tiếp ${show(f*100)}% · Hỏng cả hai đường ${show(f*c)}%.`;}},
  17:{title:'Tính dung lượng AWGN',fields:[field('Băng thông (MHz)',1,.1,100,.1),field('SNR (tuyến tính)',3,0,1000,.1)],explain:'C = B × log₂(1 + SNR). SNR nhập theo thang tuyến tính.',calc:([b,s])=>`Dung lượng lý thuyết ${show(b*Math.log2(1+s))} Mbit/s.`},
  19:{title:'Phân bổ cho hai kênh con',fields:[field('Tổng công suất',2,0,20,.1)],explain:'Hai kênh có băng thông bằng nhau, đáy tương đương 1 và 4. Tổng công suất cố định.',calc:([p])=>{const a=p<=3?p:(p+3)/2,b=p-a;return `Công suất kênh 1 = ${show(a)} · Kênh 2 = ${show(b)} · Tổng tốc độ chuẩn hóa ${show(Math.log2(1+a)+Math.log2(1+b/4))}.`;}},
  23:{title:'Chi phí một gói giao thành công',fields:[field('Thời gian TX (s)',.08,.01,30,.01),field('PDR mỗi lượt (%)',50,1,100,1)],explain:'Các lần thử độc lập, thử tới khi thành công. Chỉ tính thời gian TX.',calc:([t,p])=>`Trung bình ${show(100/p)} lượt phát · ${show(t*100/p)} giây TX mỗi gói giao được.`},
  25:{title:'Thay thời gian nghe chờ',fields:[field('Chờ mỗi phút (s)',1.9,0,59.9,.1),field('Pin (mAh)',2000,1,20000,1)],explain:'TX 120 mA trong 0,1 s. Chờ 40 mA, thời gian còn lại ngủ ở 0,02 mA. Chưa tính tổn hao nguồn.',calc:([wait,cap])=>{const avg=(12+wait*40+(59.9-wait)*.02)/60;return `Dòng trung bình ${show(avg)} mA · Tuổi pin lý tưởng ${show(cap/avg/24)} ngày.`;}},
  27:{title:'Lịch nghe và hạn nhận lệnh',fields:[field('Chu kỳ nghe (phút)',30,.5,240,.5),field('Hạn chờ (phút)',5,.5,240,.5)],explain:'Lệnh đến đều theo thời gian, chưa tính mất gói, xử lý hoặc truyền lại.',calc:([c,l])=>`Trung bình ${show(c/2)} phút · Xấu nhất gần ${show(c)} phút · ${c<=l?'Đạt':'Vượt'} hạn do riêng lịch ngủ.`},
 };

 Object.assign(labs,window.extraIoTLabs(field,show));
 labs[8].fields[0].integer=true;
 function readLabValue(input, field) {
   let text=input.value.trim().replace('−','-');
   const wholeGroups=/^[+-]?[1-9]\d{0,2}(?:\.\d{3})+$/;
   const spacedGroups=/^[+-]?\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?:,\d+)?$/;
   const decimalGroups=/^[+-]?\d{1,3}(?:\.\d{3})+,\d+$/;
   if(spacedGroups.test(text)) text=text.replace(/[ \u00a0\u202f]/g,'');
   else if(decimalGroups.test(text)) text=text.replace(/\./g,'');
   else if(wholeGroups.test(text)) {
     if(field.integer || text.split('.').length>2) text=text.replace(/\./g,'');
     else return {value:NaN, message:'Dấu chấm có thể được hiểu theo hai cách. Dùng dấu phẩy cho phần thập phân hoặc bỏ dấu phân nhóm để nhập số nguyên.'};
   }
   text=text.replace(',','.');
   const numeric=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(text);
   return {value:numeric?Number(text):NaN};
 }
 window.makeLab=function(n){
   const lab=labs[n];if(!lab)return null;
   const box=document.createElement('section');box.className='lab';
   const title=document.createElement('h3');title.textContent=lab.title;box.append(title);
   const row=document.createElement('div');row.className='fieldrow';box.append(row);
   const inputs=lab.fields.map(f=>{
     const label=document.createElement('label');label.textContent=f.label;
     const input=document.createElement(f.options?'select':'input');
     if(f.options) {
       for(const [value,text] of f.options){const opt=document.createElement('option');opt.value=value;opt.textContent=text;input.append(opt);}
     } else {
       input.type='text';input.inputMode=f.integer?'numeric':'decimal';
       input.autocomplete='off';input.spellcheck=false;
     }
     input.value=String(f.initial).replace('.',',');label.append(input);row.append(label);return input;
   });
   const output=document.createElement('output');output.setAttribute('aria-live','polite');box.append(output);
   const hint=document.createElement('p');hint.className='formula';hint.textContent=lab.explain;box.append(hint);
   function refresh(){
     const parsed=inputs.map((input,i)=>readLabValue(input,lab.fields[i]));
     const values=parsed.map(item=>item.value);let error='';
     for(const [i,f] of lab.fields.entries()){
       const v=values[i];
       const invalid=!Number.isFinite(v)||(f.options?!f.options.some(([x])=>x===v):v<f.min||v>f.max||(f.integer&&!Number.isInteger(v)));
       inputs[i].setAttribute('aria-invalid',String(invalid));
       if(invalid&&!error)error=parsed[i].message||(f.options?'Chọn một giá trị trong danh sách.':f.label+': nhập '+(f.integer?'số nguyên':'số')+' từ '+show(f.min)+' đến '+show(f.max)+'.');
     }
     if(!error && lab.error)error=lab.error(values);
     output.classList.toggle('invalid',!!error);output.textContent=error||lab.calc(values);
   }
   row.addEventListener('input',refresh);row.addEventListener('change',refresh);refresh();return box;
 };
})();
