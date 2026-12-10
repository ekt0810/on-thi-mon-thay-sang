"""Shared typography, mathematical axes and a small set of reusable lecture boards."""
from functools import lru_cache
import math, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H=1280,720
BG='#f6f2e7'; INK='#142e37'; MUT='#405963'; BLUE='#176381'; TEAL='#147367'
ORANGE='#af4a27'; RULE='#bac9c4'; PALE='#e5ece5'; WHITE='#fffdf7'; DARK='#132f39'
@lru_cache(160)
def font(size,bold=False):
    return ImageFont.truetype(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/('segoeuib.ttf' if bold else 'segoeui.ttf')),size)
def txt(d,x,y,s,size=26,color=INK,bold=False,anchor='lm',width=None):
    if width:
        while size>16 and d.textlength(s,font=font(size,bold))>width:size-=1
    d.text((round(x),round(y)),s,font=font(size,bold),fill=color,anchor=anchor)
def wrap(d,s,size,width,bold=False):
    lines=[];line=''
    for word in s.split():
        candidate=(line+' '+word).strip()
        if line and d.textlength(candidate,font=font(size,bold))>width:lines.append(line);line=word
        else:line=candidate
    return lines+([line] if line else [])
def block(d,x,y,s,size,width,color=INK,bold=False):
    for i,line in enumerate(wrap(d,s,size,width,bold)):txt(d,x,y+(size+9)*i,line,size,color,bold,'lt')
def line(d,pts,color=RULE,w=3):d.line(pts,fill=color,width=w)
def dot(d,x,y,r,color):d.ellipse((x-r,y-r,x+r,y+r),fill=color)
def arrow(d,x,y,X,Y,color=BLUE,w=4):
    line(d,[(x,y),(X,Y)],color,w);ang=math.atan2(Y-y,X-x)
    d.polygon([(X,Y),(X-14*math.cos(ang-.45),Y-14*math.sin(ang-.45)),(X-14*math.cos(ang+.45),Y-14*math.sin(ang+.45))],fill=color)
def frac(x):return max(0,min(1,x))
def fmt(x):return f'{x:g}'.replace('.',',')
def basic(d,s,p):
    data=[v.split('|') for v in s['labels']]
    if s['graph']=='bars':
        top=max(float(v[1]) for v in data)
        for i,(label,num,desc) in enumerate(data):
            y=246+i*76;v=float(num)
            txt(d,76,y,label,23,INK,True,width=354)
            d.rounded_rectangle((453,y-13,986,y+13),8,fill=PALE)
            a=frac(p*len(data)-i)
            if a>0:
                d.rounded_rectangle((453,y-13,453+max(2,533*v/top*a),y+13),5,fill=[BLUE,TEAL,ORANGE][i%3])
                txt(d,1003,y,desc,25,INK,True,width=210)
        return
    for i,row in enumerate(data):
        y=239+i*77
        d.line((78,y+39,1200,y+39),fill=RULE,width=1)
        txt(d,79,y,row[0],25,MUT,True,width=342)
        if p*len(data)>=i:
            d.rounded_rectangle((433,y-15,439,y+16),2,fill=TEAL)
            txt(d,461,y,row[1],29,INK,True,width=714)
            if len(row)>2:txt(d,463,y+25,row[2],18,MUT,width=720)
def question(d,s,ask,remaining):
    d.rounded_rectangle((69,200,1211,470),18,fill='#fffaf0',outline='#bccac3',width=2)
    txt(d,100,235,'DỪNG VÀ TỰ GIẢI',21,ORANGE,True)
    sz=36
    while len(wrap(d,ask,sz,1055,True))>3 and sz>23:sz-=1
    block(d,101,272,ask,sz,1050,INK,True)
    txt(d,101,439,'Tạm dừng phim nếu bạn muốn viết lời giải.',21,MUT)
    if remaining is not None:txt(d,1167,440,str(remaining)+' s',23,TEAL,True,'rm')
def frame(f,s,index,p,caption,ask=None,remaining=None,poster=False):
    from figures import FIGURES
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,70),fill=DARK)
    txt(d,65,35,'SÓNG  /  BÀI GIẢNG',20,'#c0e6d2',True)
    txt(d,1210,35,f['name'],22,'#ffffff',False,'rm',800)
    txt(d,70,103,'CÂU '+str(s['n']).zfill(2)+'  /  ĐỀ ÔN TẬP',19,TEAL,True)
    txt(d,68,155,s['title'],43,INK,True,width=1140)
    if ask:question(d,s,ask,remaining)
    else:
        FIGURES.get(s['graph'],basic)(d,s,p)
        if p>=.78 or poster:
            d.rounded_rectangle((68,477,1212,528),9,fill=PALE)
            txt(d,88,502,s['math'],24,INK,True,width=1107)
    d.rectangle((0,548,W,H),fill=DARK)
    if poster:
        txt(d,70,611,'Chuyên đề '+f['slug'][:2]+'  ·  Câu '+f['range'],30,'#c0e6d2',True)
    else:
        size=29
        while len(wrap(d,caption,size,1110))>3 and size>20:size-=1
        ls=wrap(d,caption,size,1110)
        for j,l in enumerate(ls):txt(d,640,614+(j-(len(ls)-1)/2)*(size+8),l,size,'#ffffff',anchor='mm')
    step=min(70,590/len(f['parts']))
    for i in range(len(f['parts'])):
        x=70+i*step;d.rounded_rectangle((x,683,x+step-8,689),3,fill='#9edcc0' if i==index else '#46606a')
    txt(d,1207,685,str(index+1)+' / '+str(len(f['parts'])),17,'#cbd8d7',False,'rm')
    return im
