/* Small, auditable calculations attached to their corresponding exam question. */
window.extraIoTLabs = function (field, show) {
  const integer = (label, value, min, max) => ({...field(label,value,min,max), integer:true});
  return {
    3: {
      title:'Thử độ nhạy theo băng thông',
      fields:[field('Băng thông (kHz)',125,1,160000),field('Hệ số tạp âm (dB)',6,0,30),field('SNR yêu cầu (dB)',-10,-30,50)],
      explain:'Ước tính ở 290 K, với mật độ tạp âm nhiệt −174 dBm/Hz. Đổi kHz sang Hz trước khi lấy log.',
      calc:([b,n,s])=>{const floor=-174+10*Math.log10(b*1000)+n;return 'Nền tạp âm '+show(floor)+' dBm · Độ nhạy xấp xỉ '+show(floor+s)+' dBm.';}
    },
    5: {
      title:'Tính tỷ lệ giao gói trong một lượt đo',
      fields:[integer('Gói duy nhất đã phát',500,1,10000000),integer('Gói duy nhất nhận được',480,0,10000000)],
      explain:'So cùng khoảng thời gian, cùng nút và loại các bản ghi trùng trước khi đếm.',
      error:([s,r])=>r>s?'Số gói nhận duy nhất phải nhỏ hơn hoặc bằng số đã phát.':'',
      calc:([s,r])=>'PDR = '+show(100*r/s)+'% · Mất '+show(s-r)+' gói trong lượt đo.'
    },
    6: {
      title:'Cộng hai tia có pha',
      fields:[field('Biên độ tia 1',1,0,10),field('Biên độ tia 2',.8,0,10),field('Chênh pha (độ)',180,-360,360)],
      explain:'Hai biên độ cùng đơn vị. Công suất tương đối bằng a² + b² + 2ab cos(φ) khi dùng cùng chuẩn công suất.',
      calc:([a,b,f])=>{const power=Math.max(0,a*a+b*b+2*a*b*Math.cos(f*Math.PI/180));return 'Biên độ tổng '+show(Math.sqrt(power))+' · Công suất chuẩn hóa '+show(power)+'.';}
    },
    7: {
      title:'Ước lượng m từ công suất',
      fields:[field('Trung bình công suất',1,.001,1000),field('Phương sai công suất',.25,0,1000000)],
      explain:'Dùng mômen của công suất tức thời X, không dùng mômen biên độ. m = E[X]² / Var(X).',
      calc:([mean,v])=>{if(!v)return 'Phương sai bằng 0: công suất cố định trong mẫu, tương ứng giới hạn m tăng vô hạn.';
        const m=mean*mean/v;return 'm ước tính = '+show(m)+(m<.5?' · Ngoài miền m ≥ 0,5 của Nakagami chuẩn; kiểm tra mẫu hoặc chọn mô hình khác.':'.');}
    },
    9: {
      title:'Từ xác suất lỗi bit tới xác suất lỗi gói',
      fields:[field('BER (%)',1,0,100),integer('Độ dài gói (bit)',100,1,10000000)],
      explain:'Giả sử lỗi bit độc lập, gói hỏng nếu sai ít nhất một bit. PER = 1 − (1−BER) mũ L. Với lỗi thành cụm, cần đo PER riêng.',
      calc:([percent,bits])=>{const p=percent/100;const per=p===1?1:-Math.expm1(bits*Math.log1p(-p));return 'Xác suất hỏng gói ước tính '+show(100*per)+'%.';}
    },
    10: {
      title:'Đọc BER trên kênh Rayleigh một nhánh',
      fields:[field('Eb/N₀ trung bình (dB)',10,-15,45)],
      explain:'BPSK đồng bộ, không mã hóa, Rayleigh phẳng, bộ thu biết kênh. Khi tính công thức, γ = 10^(dB/10).',
      calc:([db])=>{const g=10**(db/10);const ber=1/(2*(1+g)*(1+Math.sqrt(g/(1+g))));return 'BER lý thuyết '+ber.toLocaleString('vi-VN',{maximumSignificantDigits:4})+' · Khoảng '+show(ber*100000)+' lỗi trung bình trên 100.000 bit.';}
    },
    11: {
      title:'Chọn thời điểm lặp gói',
      fields:[field('Khoảng cách hai lượt (ms)',100,.1,10000),field('Thời gian tương quan (ms)',30,.1,10000),field('Hạn chờ cho phép (ms)',20,.1,10000)],
      explain:'Thời gian tương quan là thang tham chiếu, không phải ranh giới độc lập tuyệt đối. Phép so chỉ xét thời gian chờ lượt lặp.',
      calc:([dt,tc,limit])=>'Chờ '+show(dt/tc)+' lần thời gian tương quan · '+(dt<=limit?'Còn trong hạn chờ.':'Vượt hạn chờ.')+' '+(dt<=tc?'Hai lượt có thể còn tương quan mạnh.':'Kênh có cơ hội thay đổi; nên kiểm tra tương quan bằng số đo.')
    },
    14: {
      title:'Theo gói qua relay DF',
      fields:[integer('Gói nguồn đã phát',100,1,1000000),integer('Gói relay giải đúng và gửi',90,0,1000000),integer('Gói đích nhận đúng',81,0,1000000)],
      explain:'Một lượt gửi cho mỗi gói, không có đường trực tiếp. Theo cùng một lô gói qua các chặng.',
      error:([s,r,d])=>r>s||d>r?'Số gói ở bước sau không thể lớn hơn số gói ở bước trước.':'',
      calc:([s,r,d])=>'Chặng đầu '+show(r/s*100)+'% · Chặng sau '+(r?show(d/r*100)+'%':'chưa có gói để đo')+' · PDR đầu cuối '+show(d/s*100)+'%.'
    },
    16: {
      title:'Cộng độ trễ qua hai chặng',
      fields:[field('Chặng 1 (ms)',25,0,10000),field('Chặng 2 (ms)',25,0,10000),field('Xử lý và hàng đợi (ms)',10,0,10000),field('Hạn đầu cuối (ms)',100,0,50000)],
      explain:'Cộng các khoảng thời gian không chồng lấn. Khi nghiệm thu, cần đo cả lúc tải cao.',
      calc:([a,b,q,limit])=>{const total=a+b+q;return 'Tổng '+show(total)+' ms · '+(total<=limit?'Còn '+show(limit-total)+' ms so với hạn.':'Vượt hạn '+show(total-limit)+' ms.');}
    },
    18: {
      title:'Thử bù pha từ CSI',
      fields:[field('Pha xoay thật của kênh (°)',90,-360,360),field('Pha kênh ước lượng (°)',90,-360,360)],
      explain:'Máy thu xoay ngược pha ước lượng. Sai số pha còn lại được quy về [−180°, 180°). Giả sử cùng một ký hiệu.',
      calc:([actual,estimated])=>{const residual=((actual-estimated+180)%360+360)%360-180;return 'Góc bù '+show(-estimated)+'° · Pha còn lệch '+show(residual)+'°.';}
    },
    20: {
      title:'Hai dấu vết CSI cùng tổng công suất',
      fields:[field('Mức dịch chuyển công suất',.6,-1,1)],
      explain:'Mô hình minh họa hai sóng mang, công suất tuyến tính đã chuẩn hóa. Chỉ số RSSI phần cứng còn phụ thuộc cách đo.',
      calc:([d])=>'Trạng thái A ('+show(1+d)+'; '+show(1-d)+') · Trạng thái B ('+show(1-d)+'; '+show(1+d)+') · Cả hai có tổng 2.'
    },
    21: {
      title:'Đo chất lượng nhận dạng một cử chỉ',
      fields:[integer('Nhận đúng cử chỉ (TP)',18,0,1000000),integer('Báo nhầm cử chỉ (FP)',6,0,1000000),integer('Bỏ sót cử chỉ (FN)',2,0,1000000)],
      explain:'Precision xét các lần mô hình báo cử chỉ. Recall xét các cử chỉ thật. Tách người, phòng hoặc buổi ghi trước khi đánh giá.',
      calc:([t,f,m])=>'Precision '+(t+f?show(100*t/(t+f))+'%':'chưa xác định (không có lần báo)')+' · Recall '+(t+m?show(100*t/(t+m))+'%':'chưa xác định (không có cử chỉ thật)')+'.'
    },
    22: {
      title:'Ước lượng nhu cầu của cảm biến',
      fields:[integer('Dữ liệu mỗi gói (byte)',20,1,1000000),field('Chu kỳ gửi (phút)',15,.01,1440)],
      explain:'Chỉ tính tải ứng dụng trung bình, chưa cộng tiêu đề, báo hiệu và gửi lại. Phải kiểm tra riêng yêu cầu đường xuống.',
      calc:([bytes,minutes])=>'Tải ứng dụng trung bình '+(8*bytes/(60*minutes)).toLocaleString('vi-VN',{maximumSignificantDigits:4})+' bit/s.'
    },
    24: {
      title:'Loại bản trùng giữa hai gateway',
      fields:[integer('Gói duy nhất phát',100,1,1000000),integer('A nhận',80,0,1000000),integer('B nhận',70,0,1000000),integer('Cả A và B cùng nhận',58,0,1000000)],
      explain:'Số gói duy nhất nhận được = số A nhận + số B nhận − số cả hai nhận. Đếm cùng một lô gói.',
      error:([n,a,b,c])=>a>n||b>n||c>Math.min(a,b)||a+b-c>n?'Số liệu không nhất quán: kiểm tra phần giao và tổng số gói duy nhất.':'',
      calc:([n,a,b,c])=>'Máy chủ nhận '+show(a+b-c)+' gói duy nhất · PDR '+show((a+b-c)/n*100)+'%.'
    },
    26: {
      title:'Quyết định gửi theo độ thay đổi',
      fields:[field('Mốc đã xác nhận (°C)',25,-100,250),field('Số đo mới (°C)',25.6,-100,250),field('Ngưỡng Δ (°C)',.5,.01,100)],
      explain:'Gửi khi độ lệch tuyệt đối đạt ngưỡng, giả sử chưa đến hạn heartbeat. Trong ví dụ yêu cầu ACK ứng dụng trước khi cập nhật mốc.',
      calc:([ref,value,threshold])=>{const delta=Math.abs(value-ref);return 'Độ lệch '+show(delta)+' °C · '+(delta+1e-12>=threshold?'Gửi bản tin.':'Chưa cần gửi do thay đổi.');}
    },
    28: {
      title:'Kiểm tra độ mới của số đo từ xa',
      fields:[field('Tuổi bản tin cuối (phút)',12,0,1440),field('Tuổi tối đa theo ứng dụng (phút)',3,.1,1440)],
      explain:'So thời điểm hiện tại với thời điểm lấy mẫu, giả sử đồng hồ đã đồng bộ. Đây là quy tắc giám sát minh họa.',
      calc:([age,limit])=>age>limit?'Bản tin đã cũ. Chưa biết trạng thái hiện tại từ số đo này.':'Bản tin còn trong cửa sổ độ mới; vẫn cần kiểm tra cảm biến và chức năng bảo vệ tại chỗ.'
    },
    29: {
      title:'Thử hai ngưỡng bật và xóa',
      fields:[{label:'Trạng thái trước',initial:1,options:[[0,'Tắt'],[1,'Bật']]},field('Chỉ số hiện tại',78,0,100)],
      explain:'Chỉ số vô thứ nguyên minh họa. Bật khi ≥ 80, xóa khi ≤ 70. Trong khoảng giữa, giữ trạng thái trước.',
      calc:([prev,x])=>{const after=x>=80?1:x<=70?0:prev;return 'Trạng thái sau: '+(after?'bật':'tắt')+' · '+(after===prev?'Không phát sinh sự kiện đổi trạng thái.':'Có một sự kiện đổi trạng thái.');}
    },
    30: {
      title:'Đếm thời gian từ đo tới quyết định',
      fields:[field('Cửa sổ mẫu mới (s)',2,.001,60),field('Tiền xử lý (ms)',0,0,60000),field('Suy luận (ms)',40,0,60000)],
      explain:'Bài toán giả định phải thu đủ cửa sổ mới, xử lý nối tiếp. Nếu có bộ đệm liên tục hoặc xử lý gối, cần lập lại dòng thời gian.',
      calc:([window,prep,infer])=>'Trễ từ lúc bắt đầu lấy mẫu đến quyết định '+show(window+(prep+infer)/1000)+' giây, chưa tính chờ thức và gửi cảnh báo.'
    },
    31: {
      title:'Kiểm tra flash và RAM riêng',
      fields:[integer('Số trọng số',100000,1,10000000),{label:'Biểu diễn',initial:8,options:[[8,'int8 · 8 bit'],[16,'16 bit'],[32,'float32 · 32 bit']]},field('Flash dành cho trọng số (kB)',256,1,100000),field('RAM cần (kB)',80,0,100000),field('RAM có (kB)',64,0,100000)],
      explain:'Dùng kB thập phân. Phần flash ở đây chỉ tính trọng số, còn chương trình thật có cấu trúc mô hình và mã thực thi.',
      calc:([n,bits,flash,ram,available])=>{const weights=n*bits/8000;return 'Trọng số '+show(weights)+' kB '+(weights<=flash?'vừa flash':'vượt flash')+' · '+(ram<=available?'RAM vừa đủ.':'Thiếu '+show(ram-available)+' kB RAM.');}
    }
  };
};
