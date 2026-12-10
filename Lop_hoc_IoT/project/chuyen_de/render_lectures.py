"""Render four chaptered MP4 lectures using the recorded Windows Vietnamese narration."""
import argparse,json,math,os,shutil,subprocess,tempfile,wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import imageio_ffmpeg
import numpy as np
from board import frame
from voice import HERE, films
FPS=25; SR=22050
def timestamp(t):
    m=round(1000*t);return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02}.{m%1000:03}'
def samples_at(f):
    return round(f*SR/FPS)
def append_frame(directory,listing,counter,image,frames):
    if frames<=0:return counter
    name=f'{counter:05}.jpg';image.save(directory/name,quality=92,subsampling=0)
    listing.extend([f"file '{name}'",f'duration {frames/FPS:.3f}'])
    return counter+1
def render(film,out,cache):
    key=film['slug']; chapters=[];subtitles=[];playhead=0;counter=0
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix=key+'-') as scratch:
        tmp=Path(scratch);listing=['ffconcat version 1.0']
        with wave.open(str(tmp/'voice.wav'),'wb') as voice:
            voice.setparams((1,2,SR,0,'NONE','not compressed'))
            for j,s in enumerate(film['parts']):
                chapters.append(dict(n=s['n'],title=s['title'],start=playhead/FPS))
                last_p=0
                for i,cue in enumerate(s['cues']):
                    with wave.open(str(cache/(cue['id']+'.wav')),'rb') as wav:
                        assert wav.getframerate()==SR and wav.getnchannels()==1 and wav.getsampwidth()==2
                        samples=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2')
                    nz=np.flatnonzero(np.abs(samples.astype('int32'))>75)
                    if len(nz)<100:raise ValueError('Missing speech: '+cue['id'])
                    samples=samples[max(0,nz[0]-1100):min(len(samples),nz[-1]+1800)]
                    gap=.38 if i+1==len(s['cues']) or s['cues'][i+1]['group']!=cue['group'] else .17
                    frames=math.ceil((len(samples)/SR+gap)*FPS)
                    count=samples_at(playhead+frames)-samples_at(playhead)
                    voice.writeframes(np.pad(samples,(0,count-len(samples))).astype('<i2').tobytes())
                    subtitles.append((playhead/FPS,(playhead+frames)/FPS,cue['text']))
                    goal=min(1,(i+1)/max(1,len(s['cues'])-2));ask=s['lines'][cue['group']][1:] if cue['ask'] else None
                    # Time the physical change to the sentence that introduces it, then hold the result.
                    if s['n']==6:
                        goal=0 if cue['group']==0 else min(1,.68+.15*(i+1)) if cue['group']==1 else 1
                    elif s['n']==18:
                        goal=min(1,(i+1)/4)
                    elif s['n']==19:
                        goal=.08 if cue['group']==0 else min(1,.4+.13*i)
                    anim=s['graph'] in {'budget','waves','water','phasor','ber','fresnel','spectrum','bars','sites','delta','hysteresis','sets'}
                    anim_frames=min(frames,16) if anim and not ask and goal>last_p else 0
                    for k in range(0,anim_frames,3):
                        run=min(3,anim_frames-k);p=last_p+(goal-last_p)*(k+run)/anim_frames
                        counter=append_frame(tmp,listing,counter,frame(film,s,j,p,cue['text'],ask),run)
                    counter=append_frame(tmp,listing,counter,frame(film,s,j,goal,cue['text'],ask),frames-anim_frames)
                    playhead+=frames;last_p=goal
                    if ask and (i==len(s['cues'])-1 or not s['cues'][i+1]['ask']):
                        msg='Tự giải trước khi nghe lời giải.'
                        subtitles.append((playhead/FPS,playhead/FPS+7,msg))
                        for sec in range(7,0,-1):
                            counter=append_frame(tmp,listing,counter,frame(film,s,j,goal,msg,ask,sec),FPS)
                        voice.writeframes(bytes(2*(samples_at(playhead+7*FPS)-samples_at(playhead))))
                        playhead+=7*FPS
        listing.append(f"file '{counter-1:05}.jpg'")
        (tmp/'frames.txt').write_text('\n'.join(listing),encoding='ascii')
        meta=[';FFMETADATA1','title='+film['name'],'artist=Lớp học Sóng','language=vie']
        end=playhead/FPS
        for i,ch in enumerate(chapters):
            ch_end=chapters[i+1]['start'] if i+1<len(chapters) else end
            meta.extend(['[CHAPTER]','TIMEBASE=1/1000',f"START={round(ch['start']*1000)}",f'END={round(ch_end*1000)}',"title=Câu "+str(ch['n'])+' · '+ch['title']])
        (tmp/'metadata.txt').write_text('\n'.join(meta),encoding='utf8')
        target=out/(key+'.mp4')
        subprocess.run([ff,'-nostdin','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i','frames.txt','-i','voice.wav','-f','ffmetadata','-i','metadata.txt','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-t',f'{end:.3f}','-vf','fps=25,format=yuv420p','-c:v','libx264','-threads','3','-crf','22','-preset','veryfast','-c:a','aac','-b:a','96k','-metadata:s:a:0','language=vie','-movflags','+faststart',str(tmp/'film.mp4')],cwd=tmp,check=True)
        shutil.copyfile(tmp/'film.mp4',target)
    frame(film,film['parts'][0],0,1,'',poster=True).save(out/(key+'.jpg'),quality=92)
    vtt=['WEBVTT','']
    for start,stop,cap in subtitles:vtt.extend([f'{timestamp(start)} --> {timestamp(stop)}',cap,''])
    (out/(key+'.vtt')).write_text('\n'.join(vtt),encoding='utf8')
    print(f'{key}  {end:.2f} s | {len(chapters)} markers | {len(subtitles)} captions',flush=True)
    return dict(slug=key,title=film['name'],range=film['range'],duration=end,chapters=chapters)
if __name__=='__main__':
    par=argparse.ArgumentParser();par.add_argument('--cache',type=Path,required=True);par.add_argument('--out',type=Path,default=HERE.parents[1]/'chuyen-de');par.add_argument('--jobs',type=int,default=2)
    a=par.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:bank=list(pool.map(lambda f:render(f,a.out,a.cache),films()))
    (a.out/'lectures.js').write_text('window.SONG_LECTURES = '+json.dumps(bank,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
