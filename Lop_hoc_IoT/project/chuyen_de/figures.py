"""Data illustrations for RF propagation, reliability, channel knowledge and IoT design."""
from board import *
def budget(d,s,p):
    ypos=lambda db:250+(15-db)*1.26
    knots=[(148,ypos(14),'14 dBm','Cổng phát'),(412,ypos(15),'15 dBm','EIRP'),(769,ypos(-98),'−98 dBm','Sau suy hao'),(1090,ypos(-97),'−97 dBm','Đầu thu')]
    threshold=ypos(-106);line(d,[(90,threshold),(1180,threshold)],ORANGE,2);txt(d,1180,threshold+22,'Độ nhạy −106 dBm',20,ORANGE,anchor='rm')
    for i,(x,y,v,l) in enumerate(knots):
        if i and p*3.5>=i-1:
            X,Y,*_=knots[i-1];a=frac(p*3.5-i+1);line(d,[(X,Y),(X+(x-X)*a,Y+(y-Y)*a)],BLUE,5)
        if i==0 or p*3.5>=i-.15:
            dot(d,x,y,7,TEAL);txt(d,x,y-20,v,25,INK,True,'mb');txt(d,x,457,l,19,MUT,anchor='mm')
def models(d,s,p):
    for i,title in enumerate(['Không gian tự do','Hai tia','Log-distance']):
        x=85+395*i;right=x+332;txt(d,x,225,title,25,INK,True)
        if i>p*3:continue
        if i<2:
            dot(d,x+22,322,7,TEAL);dot(d,right-19,304,7,BLUE);line(d,[(x+22,322),(right-19,304)],BLUE,4)
            line(d,[(x,382),(right,382)],RULE,2)
            if i:line(d,[(x+22,322),(x+170,381),(right-19,304)],ORANGE,4)
        else:
            for j,err in enumerate([0,-11,15,-9,7,18,-15,7,0]):
                X=x+15+j*36;Y=373-j*9
                dot(d,X,Y+err,5,TEAL)
            line(d,[(x+12,375),(x+309,300)],BLUE,3)
        txt(d,x,430,s['labels'][i].split('|')[1],18,MUT,width=341)
def fresnel(d,s,p):
    l,r,c=133,1126,631;cy=318
    radius=72*max(.05,p)
    d.ellipse((l,cy-radius,r,cy+radius),fill='#d8e9df',outline=TEAL,width=3)
    line(d,[(l,cy),(r,cy)],BLUE,3);line(d,[(l,cy),(l,420)],INK,5);line(d,[(r,cy),(r,420)],INK,5)
    line(d,[(c,cy),(c,cy-radius)],ORANGE,4)
    txt(d,c+16,cy-radius/2,'r₁ ≈ 6,6 m',22,ORANGE,True)
    for x,t in [(l,'0 m'),(c,'250 m'),(r,'500 m')]:txt(d,x,446,t,21,MUT,anchor='mm')
    txt(d,105,210,'Mặt cắt dọc'+' · chiều cao được phóng đại',18,MUT)
def waves(d,s,p):
    angle=math.pi*frac((p-.12)/.65);left,right=254,918
    for j,label in enumerate(['Tia 1','Tia 2','Tổng']):
        y=249+77*j;color=[BLUE,ORANGE,TEAL][j];txt(d,85,y,label,24,color,True)
        line(d,[(left,y),(right,y)],RULE,2);pts=[]
        for k in range(185):
            t=k/184;u=math.sin(4*math.pi*t);v=math.sin(4*math.pi*t+angle)
            pts.append((left+(right-left)*t,y-18*[u,v,u+v][j]))
        line(d,pts,color,4)
    txt(d,967,291,'Chênh pha',19,MUT);txt(d,968,335,f'{round(math.degrees(angle))}°',36,INK,True)
def decision(d,s,p):
    x=lambda v:655+400*v;y=350
    arrow(d,174,y,1135,y,MUT);line(d,[(x(0),252),(x(0),390)],ORANGE,3)
    txt(d,x(0),410,'0 · ngưỡng',20,ORANGE,True,'mm')
    for v,name,col in [(-1,'Bit 0',MUT),(1,'Bit 1',MUT)]:dot(d,x(v),y,6,col);txt(d,x(v),410,name,21,col,anchor='mm')
    for v,h,t,color in [(.7,269,'Kênh tốt · +0,70',TEAL),(-.1,304,'Kênh yếu · −0,10',ORANGE)]:
        if v<0 and p<.45:continue
        line(d,[(x(v),h+12),(x(v),y)],color,3);dot(d,x(v),y,8,color);txt(d,x(v),h,t,21,color,True,'mm')
def ber(d,s,p):
    l,r,t,b=145,914,226,425
    for j in range(7):
        Y=t+j*(b-t)/6;line(d,[(l,Y),(r,Y)],RULE,1);txt(d,l-15,Y,['1','10⁻¹','10⁻²','10⁻³','10⁻⁴','10⁻⁵','10⁻⁶'][j],17,MUT,anchor='rm')
    for v in [0,5,10,15,20]:txt(d,l+(r-l)*v/20,b+16,str(v),17,MUT,anchor='mt')
    for mode,color in [(0,BLUE),(1,ORANGE)]:
        pts=[]
        for k in range(max(2,round(241*p))):
            db=k/12;g=10**(db/10)
            prob=.5*(1-math.sqrt(g/(1+g))) if mode else .5*math.erfc(math.sqrt(g))
            if prob>=1e-6:pts.append((l+(r-l)*db/20,t-math.log10(prob)*(b-t)/6))
        if len(pts)>1:line(d,pts,color,4)
    txt(d,965,267,'Rayleigh',25,ORANGE,True);txt(d,965,310,'AWGN',25,BLUE,True);txt(d,965,377,'Eb/N₀ (dB)',19,MUT)
def timeline(d,s,p):
    data=[v.split('|') for v in s['labels']];last=int(data[-1][0].split()[0]);l=116;r=1105;axis=353
    arrow(d,l,axis,r+50,axis,MUT,3)
    for i,(n,cap) in enumerate(data):
        if i>p*len(data):continue
        v=int(n.split()[0]);x=l+(r-l)*v/last
        y=[252,293,241,298][i];col=[BLUE,ORANGE,TEAL,BLUE][i]
        line(d,[(x,axis),(x,y+16)],col,3);dot(d,x,axis,7,col)
        align='lm' if i==0 or (v/last<.18) else 'rm' if i==len(data)-1 else 'mm'
        txt(d,x,y,n,23,col,True,align);txt(d,x,y-26,cap,18,MUT,False,align,300)
    txt(d,116,424,'Thời gian →',20,MUT)
def sets(d,s,p):
    for i in range(100):
        x=112+(i%20)*27;y=260+(i//20)*32
        color=([ORANGE]*6+[BLUE]*4+[TEAL]*14+[RULE]*76)[i]
        d.rounded_rectangle((x,y,x+19,y+22),3,fill=color if i<max(1,p*100) else PALE)
    for j,(name,count) in enumerate(v.split('|') for v in s['labels']):
        y=242+j*54;color=[ORANGE,BLUE,TEAL,RULE][j];dot(d,763,y,8,color);txt(d,786,y,name,23,INK);txt(d,1133,y,count,25,color if j<3 else MUT,True,'rm')
def relay(d,s,p):
    pts=[(210,364),(629,249),(1048,364)]
    for i,j,color,v in [(0,1,BLUE,'80%'),(1,2,BLUE,'90%'),(0,2,ORANGE,'Hỏng 25%')]:
        if i==0 and j==2 and p<.52:continue
        x,y=pts[i];X,Y=pts[j];dist=math.hypot(X-x,Y-y);ux=(X-x)/dist;uy=(Y-y)/dist
        arrow(d,x+38*ux,y+38*uy,X-40*ux,Y-40*uy,color)
        txt(d,(X+x)/2,(Y+y)/2-22 if j-i==1 else y+32,v,22,color,True,'mm')
    for (x,y),name in zip(pts,['S','R','D']):
        d.ellipse((x-35,y-35,x+35,y+35),fill=WHITE,outline=INK,width=3);txt(d,x,y,name,25,INK,True,'mm')
    txt(d,207,435,'Nguồn',19,MUT,anchor='mm');txt(d,1049,435,'Đích',19,MUT,anchor='mm')
def phasor(d,s,p):
    X,Y=392,365
    arrow(d,170,Y,653,Y,MUT,2);arrow(d,X,450,X,204,MUT,2)
    arrow(d,X,Y,X+200,Y,BLUE,5);theta=math.pi/3*frac(p/.55);length=200-100*frac(p/.55)
    arrow(d,X,Y,X+length*math.cos(theta),Y-length*math.sin(theta),ORANGE,5)
    txt(d,722,257,'Pilot phát',24,BLUE,True);txt(d,722,295,'Biên độ 1 · pha 0°',24)
    txt(d,722,351,'Sau khi qua kênh',24,ORANGE,True);txt(d,722,390,'Biên độ 0,5 · pha +60°',24)
def water(d,s,p):
    yy=lambda v:430-26*v;P=6*frac(p/.78);a=P if P<=4 else (P+4)/2;b=P-a
    for i,(x,base,powr) in enumerate([(215,2,a),(513,6,b)]):
        d.rectangle((x,yy(base),x+152,yy(0)),fill='#81948e')
        if powr>0:d.rectangle((x,yy(base+powr),x+152,yy(base)),fill='#68b8c3')
        txt(d,x+76,yy(base/2),'Đáy '+str(base),21,WHITE,True,'mm');txt(d,x+76,453,'Kênh '+str(i+1),20,MUT,anchor='mm')
    txt(d,815,269,'Công suất đang cấp',24,MUT);txt(d,815,326,'p₁ = '+fmt(round(a,1)),33,BLUE,True);txt(d,815,385,'p₂ = '+fmt(round(b,1)),33,TEAL,True)
def spectrum(d,s,p):
    for j,(x,values,name) in enumerate([(157,[1.8,.7,.5],'Quét sang phải'),(693,[.5,.7,1.8],'Quét sang trái')]):
        txt(d,x,211,name,24,INK,True)
        for i,v in enumerate(values):
            a=frac(p*2-j);left=x+i*100;height=70*v*a
            d.rectangle((left,414-height,left+56,414),fill=[BLUE,TEAL,ORANGE][i])
            if a>.1:txt(d,left+28,404-height,fmt(v),20,INK,True,'mb')
            txt(d,left+25,438,'f'+str(i+1),18,MUT,anchor='mm')
def sites(d,s,p):
    for i,(x,y) in enumerate([(322,307),(785,348)]):
        for j in range(14):
            angle=2.4*j;distance=16+8*(j%8);dot(d,x+1.5*math.cos(angle)*distance,y+math.sin(angle)*distance,6,TEAL if i else BLUE)
        line(d,[(x-12,y),(x+12,y)],INK,3);line(d,[(x,y-12),(x,y+12)],INK,3)
        if p>.4:
            nx=x+82;ny=y-54;arrow(d,x+8,y-8,nx-10,ny+7,ORANGE,3);d.rectangle((nx-8,ny-8,nx+8,ny+8),fill=ORANGE)
    txt(d,130,441,'● Nút cảm biến',20,BLUE,True);txt(d,470,441,'+ Tâm cụm',20,INK,True);txt(d,775,441,'■ Điểm lắp khả thi',20,ORANGE,True)
def sampleplot(d,s,p):
    delta=s['graph']=='delta'
    if delta:vals=[20,20.2,20.5,20.6];lim=(19.9,20.75);thresholds=[(20,'Mốc 20,0'),(20.4,'Gửi ≥ 20,4')];states=['Mốc','Chờ','Gửi','Thử lại']
    else:vals=[76,82,79,74,68];lim=(65,85);thresholds=[(70,'Xóa ≤ 70'),(80,'Bật ≥ 80')];states=['Tắt','Bật','Giữ bật','Giữ bật','Xóa']
    Y=lambda v:410-170*(v-lim[0])/(lim[1]-lim[0]);xs=[319+i*760/(len(vals)-1) for i in range(len(vals))]
    for v,name in thresholds:
        y=Y(v);line(d,[(254,y),(1147,y)],RULE,2);txt(d,226,y,name,22,MUT,False,'rm')
    N=max(1,min(len(vals),1+int(p*len(vals))));coords=[(xs[i],Y(vals[i])) for i in range(N)]
    if N>1:line(d,coords,TEAL,4)
    for i,(x,y) in enumerate(coords):dot(d,x,y,7,ORANGE);txt(d,x,y-12,fmt(vals[i]),21,INK,True,'mb');txt(d,x,448,states[i],20,INK,True,'mm')
def memory(d,s,p):
    for j,(label,items,limit) in enumerate([('Flash · trọng số',[('float32',480),('int8',120)],480),('RAM lúc suy luận',[('Cần',88),('Có',80)],100)]):
        x=96+585*j;txt(d,x,238,label,25,INK,True)
        for k,(name,v) in enumerate(items):
            y=297+k*71;txt(d,x,y,name,21,MUT);a=frac(p*3-k*.5)
            d.rounded_rectangle((x+115,y-10,x+406,y+10),5,fill=PALE)
            if a>0:d.rounded_rectangle((x+115,y-10,x+115+290*v/limit*a,y+10),4,fill=ORANGE if j and k==0 else BLUE)
            txt(d,x+418,y,f'{v} kB',20,INK,True)
FIGURES={'budget':budget,'models':models,'fresnel':fresnel,'waves':waves,'decision':decision,'ber':ber,'timeline':timeline,'sets':sets,'relay':relay,'phasor':phasor,'water':water,'spectrum':spectrum,'sites':sites,'delta':sampleplot,'hysteresis':sampleplot,'memory':memory}
