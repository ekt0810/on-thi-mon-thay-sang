"""Four diagrams for which the topology or relative position carries the explanation."""
import math

INK = '#f6f4e7'
SOFT = '#c0d0ca'
GREEN = '#b6f27a'
GOLD = '#ffb36e'
BLUE = '#8adce1'
GRID = '#426057'

def waves(d, progress, label, in_phase=False):
    x0, x1 = 248, 880
    phase = 0 if in_phase else math.pi * min(1, progress / .62)
    label(d, (91, 215), 'Hai tia có cùng biên độ · đường trắng là tổng tức thời', 23, SOFT)
    for row, (caption, color) in enumerate([('Tia 1', GREEN), ('Tia 2', GOLD), ('Tổng', INK)]):
        center = 290 + row * 89
        label(d, (94, center), caption, 25, color, True, 'lm')
        d.line((x0, center, x1, center), fill=GRID, width=2)
        points = []
        for j in range(241):
            u = j / 240
            first = math.sin(4 * math.pi * u)
            other = math.sin(4 * math.pi * u + phase)
            y = (first, other, first + other)[row]
            points.append((x0 + u*(x1-x0), center-22*y))
        d.line(points, fill=color, width=4)
    label(d,(945,295),'Chênh pha',21,SOFT)
    label(d,(945,326),f'{round(math.degrees(phase))}°',35,GOLD,True)
    label(d,(945,403),'Biên độ tổng',21,SOFT)
    amplitude=2*math.cos(phase/2)
    value=f'{amplitude:.2f}'.rstrip('0').rstrip('.').replace('.',',')
    label(d,(945,433),value,35,INK,True)

def arrow(d, start, end, color):
    x,y=start;u,v=end;theta=math.atan2(v-y,u-x)
    h=14; spread=.48
    d.line((x,y,u,v),fill=color,width=5)
    d.polygon([(u,v),(u-h*math.cos(theta-spread),v-h*math.sin(theta-spread)),
               (u-h*math.cos(theta+spread),v-h*math.sin(theta+spread))],fill=color)

def relay(d, progress, label, direct):
    pts=[(210,412),(616,282),(1026,412)]
    # Terminate lines just outside each node so the arrowheads remain visible.
    for i,j,minimum in [(0,1,0),(1,2,.28)]+([(0,2,.10)] if direct else []):
        if progress < minimum: continue
        x,y=pts[i];u,v=pts[j];length=math.hypot(u-x,v-y);dx=(u-x)/length;dy=(v-y)/length
        arrow(d,(x+47*dx,y+47*dy),(u-48*dx,v-48*dy), BLUE if (i,j)==(0,2) else GREEN)
    for (x,y),name in zip(pts,['S','R','D']):
        d.ellipse((x-43,y-43,x+43,y+43),fill='#1a3b33',outline=INK,width=3)
        label(d,(x,y),name,32,INK,True,'mm')
    label(d,(210,472),'Nguồn',22,SOFT,False,'mt')
    label(d,(616,216),'Relay',22,SOFT,False,'mt')
    label(d,(1026,472),'Đích',22,SOFT,False,'mt')
    label(d,(388,302),'90%',25,GREEN,True,'mm')
    if progress>=.28:label(d,(833,301),'90%',25,GREEN,True,'mm')
    if direct:
        label(d,(616,386),'Đường trực tiếp · thành công 90%',22,BLUE,True,'mm')
    if progress>.6:
        footer='Hỏng cả hai đường = 0,19 × 0,10 = 1,9%' if direct else 'Thành công qua relay = 0,90 × 0,90 = 81%'
        label(d,(616,518), footer,24,INK,True,'mm')

def water(d, progress, label):
    label(d,(91,218),'Hai kênh cùng băng thông · tổng công suất P = 2',23,SOFT)
    y=lambda level: 484-44*level
    for level in range(6):
        z=y(level);d.line((151,z,803,z),fill=GRID,width=1);label(d,(130,z),str(level),20,SOFT,False,'rm')
    displayed=min(1,progress/.85)*2
    for x,base,power in [(264,1,displayed),(549,4,0)]:
        d.rectangle((x,y(base),x+159,y(0)),fill='#60766d',outline=SOFT,width=2)
        if power>0:
            d.rectangle((x+1,y(base+power),x+158,y(base)),fill='#35868b')
            d.line((x,y(base+power),x+159,y(base+power)),fill=BLUE,width=4)
        label(d,(x+79,y(base/2)),f'Đáy {base}',20,INK,True,'mm')
    label(d,(344,500),'Kênh 1',22,SOFT,False,'mt')
    label(d,(630,500),'Kênh 2',22,SOFT,False,'mt')
    label(d,(864,321),'Công suất cấp',23,SOFT)
    value=f'{displayed:.1f}'.rstrip('0').rstrip('.').replace('.',',')
    label(d,(864,365),f'P₁ = {value}',32,BLUE,True)
    label(d,(864,415),'P₂ = 0',32,INK,True)

def thresholds(d, progress, label):
    values=[79,81,78,72,69]; states=['Tắt','Bật','Giữ bật','Giữ bật','Xóa']
    x=[270,450,630,810,990]
    y=lambda v: 453-(v-66)*10.5
    label(d,(90,216),'Chỉ số mẫu · trạng thái ban đầu tắt',23,SOFT)
    for threshold,text in [(80,'Bật ≥ 80'),(70,'Xóa ≤ 70')]:
        z=y(threshold)
        for left in range(235,1090,20):d.line((left,z,left+11,z),fill=GRID,width=2)
        label(d,(211,z),text,20,SOFT,False,'rm')
    last=max(1,min(5,1+int(progress*4.999)))
    points=[(u,y(v)) for u,v in zip(x[:last],values[:last])]
    if last>1:d.line(points,fill=BLUE,width=4)
    for k,((u,v),val,state) in enumerate(zip(points,values,states)):
        color=GOLD if k in (1,4) else GREEN
        d.ellipse((u-6,v-6,u+6,v+6),fill=color)
        label(d,(u,v-13),str(val),23,INK,True,'mb')
        label(d,(u,481),state,23,color,True,'mt')
    label(d,(1080,520),'Thứ tự mẫu →',17,SOFT,False,'ra')
