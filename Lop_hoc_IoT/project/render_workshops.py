"""Build narrated worked cases, captions, playable chapter points and the offline JS index."""
from pathlib import Path
import argparse,json,os,sys,tempfile,math,subprocess,wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg

P=Path(__file__).resolve().parent
FPS=25;SR=22050
BG='#132e2b';INK='#f5f2e5';MUT='#b8cec5';GREEN='#b2e787';BLUE='#88dbe1';GOLD='#ffc48b';RULE='#38574c'
from functools import lru_cache
@lru_cache(60)
def face(size,bold=False):
    return ImageFont.truetype(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/('segoeuib.ttf' if bold else 'segoeui.ttf')),size)
def fit(d,text,width,start,end=16,bold=False):
    sz=start
    while sz>end and d.textlength(text,font=face(sz,bold))>width:sz-=1
    assert d.textlength(text,font=face(sz,bold))<=width,(text,width)
    return face(sz,bold)
def wrap(d,text,width,size):
    out=[];line=''
    for word in text.split():
        candidate=(line+' '+word).strip()
        if line and d.textlength(candidate,font=face(size))>width:out.append(line);line=word
        else:line=candidate
    if line:out.append(line)
    return out
def frame(case,j,seen,cap):
    scene=case['scenes'][j]
    im=Image.new('RGB',(1280,720),BG);d=ImageDraw.Draw(im)
    def put(x,y,s,sz=24,fill=INK,bold=False,anchor='lm'):d.text((x,y),s,font=face(sz,bold),fill=fill,anchor=anchor)
    put(69,48,'SÓNG  /  BÀI THỰC HÀNH',19,GREEN,True)
    d.text((1211,48),case['name'],font=fit(d,case['name'],600,21),fill=MUT,anchor='rm')
    d.line((68,80,1212,80),fill=RULE,width=2)
    d.text((68,113),scene['title'],font=fit(d,scene['title'],1140,43,bold=True),fill=INK,anchor='lt')
    put(70,196,scene['caption'],26,BLUE)
    for i,(label,value) in enumerate(scene['rows']):
        y=251+90*i
        d.line((70,y-11,1208,y-11),fill=RULE,width=1)
        d.text((72,y+21),label,font=fit(d,label,345,24,bold=True),fill=MUT,anchor='lm')
        if i<seen:
            d.rounded_rectangle((438,y+4,443,y+40),2,fill=GREEN if i==2 else BLUE)
            d.text((463,y+22),value,font=fit(d,value,722,35,20,True),fill=GREEN if i==2 else INK,anchor='lm')
        else:d.line((461,y+25,538,y+25),fill=RULE,width=3)
    d.rectangle((0,535,1280,720),fill='#0c2421')
    for sz in range(32,19,-1):
        lines=wrap(d,cap,1120,sz)
        if len(lines)<=3:break
    assert len(lines)<=3,cap
    cy=606
    for i,line in enumerate(lines):put(640,cy+(i-(len(lines)-1)/2)*(sz+9),line,sz,INK,False,'mm')
    for i in range(5):
        x=70+61*i;d.rounded_rectangle((x,678,x+48,684),3,fill=GREEN if i==j else RULE)
    put(1211,679,f'{j+1} / 5',18,MUT,False,'rm');return im
def stamp(t):
    ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'
def build(case,out,cache):
    key=case['key'];cursor=0;timeline=[];chapters=[];manifest=['ffconcat version 1.0']
    with tempfile.TemporaryDirectory(prefix='iot-workshop-') as t:
        folder=Path(t);ff=imageio_ffmpeg.get_ffmpeg_exe()
        with wave.open(str(folder/'voice.wav'),'wb') as voice:
            voice.setparams((1,2,SR,0,'NONE','not compressed'))
            for j,scene in enumerate(case['scenes']):
                chapters.append(dict(start=cursor/FPS,title=scene['title']))
                for i,clause in enumerate(scene['audio']):
                    with wave.open(str(cache/(clause['id']+'.wav')),'rb') as f:
                        assert f.getnchannels()==1 and f.getframerate()==SR and f.getsampwidth()==2
                        samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
                    active=np.flatnonzero(np.abs(samples.astype(np.int32))>75)
                    assert len(active)>100,clause['id']
                    samples=samples[max(0,active[0]-1100):min(len(samples),active[-1]+2100)]
                    pause=.43 if clause['text'].endswith('?') or i==len(scene['audio'])-1 else .19
                    frames=math.ceil((len(samples)/SR+pause)*FPS)
                    voice.writeframes(np.pad(samples,(0,round(frames*SR/FPS)-len(samples))).astype('<i2').tobytes())
                    start=cursor/FPS;cursor+=frames
                    entry=dict(start=start,end=cursor/FPS,text=clause['text'],scene=j+1);timeline.append(entry)
                    seen=min(3,1+(i*3//max(1,len(scene['audio'])-1)))
                    img=frame(case,j,seen,clause['text']);name=f'frame-{len(timeline)}.png';img.save(folder/name)
                    manifest.extend([f"file '{name}'",f'duration {frames/FPS:.3f}'])
        manifest.append(f"file '{name}'")
        (folder/'frames.txt').write_text('\n'.join(manifest),encoding='ascii')
        temp=folder/(key+'.mp4')
        subprocess.run([ff,'-nostdin','-v','error','-y','-f','concat','-safe','0','-i','frames.txt','-i','voice.wav','-map','0:v:0','-map','1:a:0',
                        '-t',f'{cursor/FPS:.3f}','-vf','fps=25,format=yuv420p','-c:v','libx264','-threads','2','-crf','22','-preset','veryfast','-c:a','aac','-b:a','96k','-movflags','+faststart',str(temp)],cwd=folder,check=True)
        import shutil
        shutil.copyfile(temp,out/(key+'.mp4'))
        frame(case,0,3,'Đọc dữ kiện, tự làm rồi đối chiếu từng bước.').save(out/(key+'.jpg'),quality=90)
    vtt=['WEBVTT','']
    for c in timeline:vtt.extend([f"{stamp(c['start'])} --> {stamp(c['end'])}",c['text'],''])
    (out/(key+'.vtt')).write_text('\n'.join(vtt),encoding='utf8')
    print(f'{key} {cursor/FPS:.2f}s {len(timeline)} cues',flush=True)
    return dict(key=key,title=case['name'],duration=cursor/FPS,chapters=chapters,cues=timeline)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=P.parent/'ateliers')
    parser.add_argument('--cache',type=Path,default=Path(tempfile.gettempdir())/'song-workshop-voices')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--prepare-voice',type=Path)
    args=parser.parse_args();data=json.loads((P/'workshops.json').read_text(encoding='utf8'))
    if args.prepare_voice:
        cues=[c for case in data for scene in case['scenes'] for c in scene['audio']]
        args.prepare_voice.write_text(json.dumps(cues,ensure_ascii=False),encoding='utf8')
    else:
        args.out.mkdir(parents=True,exist_ok=True)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            result=list(pool.map(lambda c:build(c,args.out,args.cache),data))
        (args.out/'chapters.js').write_text('window.SONG_WORKSHOPS = '+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
