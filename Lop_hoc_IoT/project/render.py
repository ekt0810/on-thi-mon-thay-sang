"""Render the course videos. Run speak.ps1 for the requested part before this script."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, os, sys, math, json, wave, tempfile, shutil, argparse
import numpy as np
import lesson_charts
from PIL import Image, ImageFont, ImageDraw
import imageio_ffmpeg
from functools import lru_cache
P=Path(__file__).resolve().parent
OUT=P.parent/'videos'
CACHE=Path(tempfile.gettempdir())/'iot-class-narration-20261128'
FPS=25; SR=22050; W=1280; H=720
FG='#f6f4e7'; MUT='#b9c9c3'; GREEN='#b6f27a'; GOLD='#ffb36e'; GRID='#294640'; BG='#112e2a'
@lru_cache(75)
def font(size,bold=False):
    return ImageFont.truetype(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/('segoeuib.ttf' if bold else 'segoeui.ttf')),size)
def drawtxt(d,xy,t,sz=26,col=FG,bold=False,anchor='la'):
    d.text(xy,t,font=font(sz,bold),fill=col,anchor=anchor)
def wrap(d,t,f,w):
    rows=[];s=''
    for word in t.split():
        n=(s+' '+word).strip()
        if s and d.textlength(n,font=f)>w:rows.append(s);s=word
        else:s=n
    if s:rows.append(s)
    return rows
def lines(d,x,y,t,size,width,col=FG,bold=False,step=None):
    f=font(size,bold); ss=wrap(d,t,f,width)
    for i,line in enumerate(ss):drawtxt(d,(x,y+i*(step or size+8)),line,size,col,bold)
def clamp(x):return max(0,min(1,x))
def getgroup(n):return 1 if n<=8 else 2 if n<=16 else 3 if n<=21 else 4
def getdata(n):
    g=getgroup(n);j=n-[1,9,17,22][g-1]
    load=lambda key:json.loads((P/f'{key}{g}.json').read_text(encoding='utf-8'))[j]
    return load('visuals'),load('speech')
@lru_cache(1)
def background():
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    for x in range(0,W,40):d.line((x,0,x,557),fill='#193934')
    for y in range(0,558,40):d.line((0,y,W,y),fill='#193934')
    d.rectangle((0,558,W,H),fill='#102723')
    return im
def fmt(v):return f'{v:g}'.replace('.',',')
def chart(d,s,a):
    z=s[1][1:].split('|');top=float(z[1]);items=[l.rsplit('|',1) for l in s[2:]]
    drawtxt(d,(98,229),z[0],23,MUT)
    x0,x1=419,1105
    for k in range(5):
        xx=x0+(x1-x0)*k/4;d.line((xx,282,xx,499),fill=GRID,width=1)
    for i,(label,value) in enumerate(items):
        v=float(value);y=287+i*(177/max(1,len(items)-1))
        drawtxt(d,(97,y+13),label,24,FG,False,'lm');d.rounded_rectangle((x0,y,x1,y+26),radius=9,fill='#26483e')
        progress=clamp((a*len(items)-i)*1.28)
        end=x0+(x1-x0)*v/top*progress
        if end-x0>1:d.rounded_rectangle((x0,y,end,y+26),radius=7,fill=GREEN if i!=1 else GOLD)
        if progress>.83:drawtxt(d,(min(end+13,1148),y+13),fmt(v),24,FG,True,'lm')
def diagram(d,s,a):
    entries=[x.split('|',1) for x in s[1:]]
    count=len(entries);gap=34;width=(1112-(count-1)*gap)/count
    for i,(val,label) in enumerate(entries):
        x=84+i*(width+gap);y=276
        phase=clamp((a*count-i)*1.25)
        if phase<=0:continue
        if i:
            d.line((x-gap+3,355,x-6,355),fill='#72ab8c',width=4)
            d.polygon([(x-8,348),(x,355),(x-8,362)],fill='#72ab8c')
        col=GREEN if i==count-1 else FG
        d.rounded_rectangle((x,y,x+width,462),radius=15,fill='#183a32',outline=('#709b66' if i==count-1 else '#426057'),width=2)
        d.line((x+18,y+3,x+18+(width-36)*phase,y+3),fill=GREEN if i==count-1 else GOLD,width=3)
        size=42
        while d.textlength(val,font=font(size,True))>width-36 and size>24:size-=1
        if phase>.1:lines(d,x+18,302,val,size,width-32,col,True)
        if phase>.43:lines(d,x+18,383,label,24,width-32,MUT)
def ber(d,a):
    l,r,t,b=125,960,245,486
    xp=lambda v:l+(r-l)*v/20
    yp=lambda v:t+(-math.log10(v))*(b-t)/6
    for j in range(7):
        y=t+j*(b-t)/6;d.line((l,y,r,y),fill=GRID,width=2);drawtxt(d,(l-12,y),['1','0,1','10⁻²','10⁻³','10⁻⁴','10⁻⁵','10⁻⁶'][j],18,MUT,anchor='rm')
    for x in [0,5,10,15,20]:
        xx=xp(x);drawtxt(d,(xx,b+12),str(x),18,MUT,anchor='mt')
    for fn,col in [(lambda g:(1-math.sqrt(g/(1+g)))/2,GOLD),(lambda g:math.erfc(math.sqrt(g))/2,GREEN)]:
        pts=[]
        for i in range(int(321*a)):
            xx=i/16;v=fn(10**(xx/10))
            if v>=1e-6:pts.append((xp(xx),yp(v)))
        if len(pts)>1:d.line(pts,fill=col,width=5)
    drawtxt(d,(982,289),'Rayleigh',25,GOLD,True);drawtxt(d,(982,351),'AWGN',25,GREEN,True)
    drawtxt(d,(l,210),'BER trung bình · BPSK đồng bộ',21,MUT)
    drawtxt(d,(650,518),'Eb/N₀ trung bình (dB)',18,MUT)
def budget(d,a):
    ys=lambda db:258+(16-db)*1.55
    for n in [0,-40,-80,-120]:
        y=ys(n);d.line((135,y,1130,y),fill=GRID,width=1);drawtxt(d,(119,y),str(n),20,MUT,anchor='rm')
    drawtxt(d,(1200,209),'Mức công suất (dBm)',22,MUT,anchor='ra')
    pts=[(245,16,'EIRP phát'),(630,-106,'Sau suy hao'),(1010,-105,'Tại đầu thu')]
    for i,(x,v,name) in enumerate(pts):
        if a*3.2<i:continue
        if i:
            px,pv,_=pts[i-1];t=clamp((a*3.2-i)*1.5)
            d.line((px,ys(pv),px+t*(x-px),ys(pv)+t*(ys(v)-ys(pv))),fill=GOLD,width=6)
            if t<.75:continue
        d.ellipse((x-8,ys(v)-8,x+8,ys(v)+8),fill=GREEN)
        drawtxt(d,(x,ys(v)-19),str(v).replace('-','−')+' dBm',27,FG,True,'mb')
        drawtxt(d,(x,507),name,23,MUT,anchor='mt')
def frame(n,scene,vis,a,caption,poster=False):
    im=background().copy();d=ImageDraw.Draw(im);s=vis[scene+1]
    for i,h in enumerate([12,23,35,21,11]):d.rounded_rectangle((75+8*i,63-h/2,79+8*i,63+h/2),2,fill=GREEN)
    drawtxt(d,(134,63),'SÓNG    /    PHÒNG HỌC VÔ TUYẾN',20,MUT,True,'lm')
    drawtxt(d,(1205,62),f'BÀI {n:02}    ·    PHẦN {getgroup(n)}',20,GREEN,True,'rm')
    d.line((74,97,1205,97),fill='#47645a',width=2)
    title=vis[0] if poster else s[0];size=52
    while d.textlength(title,font=font(size,True))>1100:size-=1
    drawtxt(d,(75,125),title,size,FG,True)
    if n==1 and scene==0:budget(d,a)
    elif n==10 and scene==0:ber(d,a)
    elif n==6 and scene in (0,1):lesson_charts.waves(d,a,drawtxt,in_phase=scene==0)
    elif n==15 and scene in (0,1):lesson_charts.relay(d,a,drawtxt,direct=scene==1)
    elif n==19 and scene==0:lesson_charts.water(d,a,drawtxt)
    elif n==29 and scene==0:lesson_charts.thresholds(d,a,drawtxt)
    elif s[1].startswith('#'):chart(d,s,a)
    else:diagram(d,s,a)
    if poster:
        drawtxt(d,(81,607),s[0],34,FG,True);drawtxt(d,(81,662),'Bài giảng có lời đọc tiếng Việt',20,MUT)
    else:
        f=27
        while len(wrap(d,caption,font(f),1120))>3 and f>18:f-=1
        ll=wrap(d,caption,font(f),1120);height=len(ll)*(f+7)
        for j,line in enumerate(ll):drawtxt(d,(640,626-height/2+j*(f+7)),line,f,FG,False,'mt')
        for j in range(3):
            x=75+j*57;d.rounded_rectangle((x,685,x+47,690),3,fill=GREEN if j==scene else GRID)
        drawtxt(d,(1205,685),f'{scene+1}/3',16,MUT,anchor='rm')
    return im
def stamp(seconds):
    ms=round(seconds*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'
def render(n):
    vis,voice=getdata(n);OUT.mkdir(exist_ok=True)
    captions=json.loads((P/'captions.json').read_text(encoding='utf-8'))[n-1]
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix=f'iot-film-{n:02}-') as folder:
        tmp=Path(folder);listing=['ffconcat version 1.0'];clock=0;serial=0;vtt=['WEBVTT',''];timeline=[]
        wav=wave.open(str(tmp/'all.wav'),'wb');wav.setparams((1,2,SR,0,'NONE','not compressed'))
        for j,s in enumerate(voice):
            for line,_ in enumerate(s.split('|')):
                words=captions[j*2+line]
                with wave.open(str(CACHE/f'{n:02}-{j}-{line}.wav'),'rb') as fh:
                    assert fh.getframerate()==SR and fh.getnchannels()==1 and fh.getsampwidth()==2
                    sig=np.frombuffer(fh.readframes(fh.getnframes()),dtype='<i2')
                nz=np.flatnonzero(np.abs(sig.astype('int32'))>75)
                assert len(nz)>100
                sig=sig[max(0,nz[0]-1400):min(len(sig),nz[-1]+1900)]
                frames=math.ceil((len(sig)/SR+.19)*FPS);samples=round(frames*SR/FPS)
                wav.writeframes(np.pad(sig,(0,samples-len(sig))).astype('<i2').tobytes())
                start=clock/FPS;clock+=frames;end=clock/FPS
                vtt.extend([f'{stamp(start)} --> {stamp(end)}',words,''])
                timeline.append({'scene':j+1,'start':start,'end':end,'text':words})
                # Reveal the first part with the first clause, then finish the diagram with the conclusion.
                a0,a1=(.13,.63) if line==0 else (.63,1)
                transition=min(22,frames-1)
                for k in range(0,transition+1,2):
                    prog=min(k/transition,1);alpha=a0+(a1-a0)*(1-(1-prog)**2)
                    fn=f'f{serial:04}.jpg';serial+=1
                    frame(n,j,vis,alpha,words).save(tmp/fn,quality=93,subsampling=0)
                    dur=(2 if k+2<=transition else frames-k)/FPS
                    listing.extend([f"file '{fn}'",f'duration {dur:.4f}'])
        wav.close();listing.append(f"file '{fn}'")
        (tmp/'frames.txt').write_text('\n'.join(listing),encoding='ascii')
        key=f'bai-{n:02}'
        mp4=tmp/'out.mp4'
        command=[ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','frames.txt','-i','all.wav','-map','0:v:0','-map','1:a:0','-vf','fps=25,format=yuv420p','-t',f'{clock/FPS:.3f}','-c:v','libx264','-threads','3','-preset','veryfast','-crf','22','-c:a','aac','-b:a','96k','-movflags','+faststart',str(mp4)]
        subprocess.run(command,cwd=tmp,check=True)
        shutil.copyfile(mp4,OUT/(key+'.mp4'))
        frame(n,0,vis,1,'',True).save(OUT/(key+'.jpg'),quality=91)
        (OUT/(key+'.vtt')).write_text('\n'.join(vtt),encoding='utf8')
        (OUT/(key+'.json')).write_text(json.dumps(timeline,ensure_ascii=False),encoding='utf8')
        print(f'{key}: {clock/FPS:.2f}s, {mp4.stat().st_size:,} bytes',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('start',type=int);parser.add_argument('end',type=int);parser.add_argument('--jobs',type=int,default=3)
    a=parser.parse_args()
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:list(pool.map(render,range(a.start,a.end+1)))
