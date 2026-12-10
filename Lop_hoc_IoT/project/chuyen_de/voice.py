"""Create cue IDs and a pronounceable narration script from the typeset Vietnamese."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGITS = 'không một hai ba bốn năm sáu bảy tám chín'.split()
def number(n):
    if n < 10:
        return DIGITS[n]
    if n < 100:
        tens, unit = divmod(n, 10)
        tail = {1:'mốt', 5:'lăm'}.get(unit, DIGITS[unit]) if tens > 1 else ('lăm' if unit == 5 else DIGITS[unit])
        return ('mười' if tens == 1 else DIGITS[tens]+' mươi') + (' '+tail if unit else '')
    factor, name = (1000, ' nghìn') if n >= 1000 else (100, ' trăm')
    whole, remainder = divmod(n, factor)
    return number(whole)+name+((' lẻ ' if factor==100 and remainder<10 else ' ')+number(remainder) if remainder else '')

TERMS = {
    'LiteRT for Microcontrollers':'lai tờ rờ ti cho vi điều khiển','Arm Cortex-M':'am coóc tếch em',
    'CMSIS-NN':'xi em xít en en','water-filling':'phân bổ kiểu đổ nước','ESP-NOW':'e ét pê nao',
    'Send-on-Delta':'gửi theo độ thay đổi','Deep Sleep':'ngủ sâu','K-means':'kây min',
    'log-distance':'suy hao lô ga theo khoảng cách','float32':'số thực ba mươi hai bít','int8':'số nguyên tám bít',
    'Deep Sleep':'ngủ sâu','heartbeat':'bản tin nhịp tim','miliwatt':'mi li oát','kilobyte':'ki lô bai',
    'miliampe':'mi li am pe','hertz':'héc','outage':'ao tịch','fading':'phây đinh','pilot':'pai lợt',
    'gateway':'gết uây','router':'ru tơ','relay':'ri lây','LoRaWAN':'lô ra oan','LoRa':'lô ra',
    'Wi-Fi':'oai phai','Thread':'thờ rét','Gaussian':'Gao xơ','Rayleigh':'Rây li','Rice':'Rai xơ',
    'Nakagami':'Na ka ga mi','Fresnel':'Phre nen','TinyML':'tai ni em eo','CSI':'xê ét i',
    'AWGN':'a vê giê en','BPSK':'bê pê ét ca','Monte Carlo':'Môn tê Các lô','Shannon':'Sa nơn',
    'NB-IoT':'en bê ai ô ti','LTE-M':'eo ti i em','eDRX':'i đê e rờ ích','WPA2':'vê kép pê a hai',
    'WPA3':'vê kép pê a ba','Class A':'lớp A','BER':'bê e rờ','PDR':'pê đê e rờ','RSSI':'e rờ ét ét i',
    'SNR':'tỷ số tín hiệu trên tạp âm','EIRP':'công suất bức xạ đẳng hướng tương đương',
    'MRC':'em e rờ xê','EGC':'e giê xê','SC':'ét xê','DF':'đê ép','AF':'a ép','PSO':'pê ét ô',
    'PSM':'pê ét em','BLE':'bê eo e','Recall':'ri con','Precision':'pri xi giần','chirp':'chớp',
    'dBm':'đê bê em','dBi':'đê bê i','dB':'đê bê','Mbit/s':'mê ga bít mỗi giây','MHz':'mê ga héc',
    'kHz':'ki lô héc','mA':'mi li am pe','ms':'mi li giây','RAM':'ram','flash':'phờ lát',
}
def spoken(text):
    text = re.sub(r'SF(\d+)',lambda m:'hệ số trải phổ '+number(int(m[1])),text)
    text = re.sub(r'\bSF\b','hệ số trải phổ',text)
    for key in sorted(TERMS,key=len,reverse=True):
        text=re.sub(r'(?<!\w)'+re.escape(key)+r'(?!\w)',TERMS[key],text,flags=re.I)
    def numeric(m):
        sign, whole, fraction=m.groups()
        return ('âm ' if sign else '')+number(int(whole.replace('.','')))+(' phẩy '+' '.join(DIGITS[int(i)] for i in fraction) if fraction else '')
    text=re.sub(r'(−?)(\d+(?:\.\d{3})*)(?:,(\d+))?',numeric,text)
    return text.replace('%',' phần trăm').replace(';',',').replace('8-bit','tám bít')

def films():
    output=[]
    for f in sorted(HERE.glob('[0-9][0-9].json')):
        film=json.loads(f.read_text(encoding='utf8'))
        for section in film['parts']:
            cues=[]
            for group,line in enumerate(section['lines']):
                ask=line.startswith('?')
                for sentence in re.split(r'(?<=[.!?])\s+',line.lstrip('?')):
                    cue={'id':f"q{section['n']:02}-{len(cues):02}",'text':sentence,'spoken':spoken(sentence),'group':group,'ask':ask}
                    cues.append(cue)
            section['cues']=cues
        output.append(film)
    return output

if __name__=='__main__':
    import sys
    bank=films()
    assert [s['n'] for f in bank for s in f['parts']]==list(range(1,32))
    cues=[c for f in bank for s in f['parts'] for c in s['cues']]
    Path(sys.argv[1]).write_text(json.dumps(cues,ensure_ascii=False),encoding='utf8')
    print(f"{len(bank)} films, {len(cues)} spoken sentences, {sum(len(c['text'].split()) for c in cues)} words")
