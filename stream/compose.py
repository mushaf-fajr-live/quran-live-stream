#!/usr/bin/env python3
"""Compose the مصحف الفجر portrait stream: build the subtitle file, the background bed,
and the final one-file render. Runs anywhere ffmpeg + python3 + the Noto Naskh font exist."""
import json, math, os, subprocess, sys, argparse, glob

CH1 = 532.0      # الرحمن -> يس
CH2 = 1484.3     # يس -> الكهف
CLOSE = 3586.6
END = 3599.6
W, H = 720, 1280
CUR_Y = 710
TITLE_SZ = 136
CRED_Y = 1268
CRED_SZ = 22
TITLE_LEN = 3.4
FADE = 2.5

def cl(s): return s.replace('{','(').replace('}',')')
def fsize(t): return max(44, min(140, int(round(1387/math.sqrt(max(len(t),1))))))
def block(t):
    f=fsize(t); L=len(t); lines=max(1,int(math.ceil(L*f/4806.0)))
    return f, lines, lines*f*1.35
def fmt(x):
    x=max(0.0,x); h=int(x//3600); m=int((x%3600)//60); s=x%60
    return "%d:%02d:%05.2f"%(h,m,s)

def load_verses(root):
    r=json.load(open(os.path.join(root,'t55_full.json')))
    y=json.load(open(os.path.join(root,'t36_full.json')))
    k=json.load(open(os.path.join(root,'t18_full.json')))
    v=[]
    for x in r: v.append((x['start'], x['end'], x['text']))
    for x in y: v.append((CH1+x['start'], CH1+x['end'], x['text']))
    for x in k: v.append((CH2+x['start'], CH2+x['end'], x['text']))
    v.sort(key=lambda z:z[0]); return v

def build_ass(verses, out):
    titles=[(0.0,'سورة الرحمن'),(CH1,'سورة يس'),(CH2,'سورة الكهف')]
    ev=[(0,END,'Credit',r'{\an2\pos(%d,%d)\fad(600,0)}تلاوة الشيخ محمد صديقي المنشاوي — ملكية عامة (Wikimedia Commons)'%(W//2,CRED_Y))]
    for (ts,name) in titles:
        ev.append((ts,ts+TITLE_LEN,'Title',r'{\an5\fs%d\pos(%d,%d)\fad(450,600)}%s'%(TITLE_SZ,W//2,CUR_Y,name)))
    ev.append((CLOSE,END,'Title',r'{\an5\fs92\pos(%d,%d)\fad(600,0)}اللهم صلِّ وسلِّم على نبينا محمد ﷺ'%(W//2,CUR_Y-40)))
    ev.append((CLOSE,END,'Prev1',r'{\an5\fs46\pos(%d,%d)\fad(900,0)}مصحف الفجر — تلاوة مرتلة'%(W//2,CUR_Y+120)))
    def in_title(a,b):
        out=[]
        for (ts,_) in titles:
            t0,t1=ts,ts+TITLE_LEN
            if b<=t0 or a>=t1: out.append((a,b))
            else:
                if a<t0: out.append((a,t0))
                if b>t1: out.append((t1,b))
        return out
    for i,(s,e,txt) in enumerate(verses):
        f,lines,bh=block(txt); top=CUR_Y-bh/2.0
        for (x1,x2) in in_title(s,e):
            if x2-x1>0.05:
                ev.append((x1,x2,'Verse',r'{\an5\fs%d\move(%d,%d,%d,%d,0,320)\fad(300,220)}%s'%(f,W//2,int(CUR_Y+14),W//2,int(CUR_Y),cl(txt))))
        for j,stylen in ((1,'Prev1'),(2,'Prev2')):
            if i-j<0: continue
            _,_,ptxt = verses[i-j]
            s1=max(30,int(round(f*0.40))) if stylen=='Prev1' else max(26,int(round(f*0.34)))
            y=top-50-(0 if stylen=='Prev1' else (max(30,int(round(f*0.40)))*1.45+26))
            if y<150: y=150
            nxt=verses[i][0]; nxt2=verses[i+1][0] if i+1<len(verses) else END
            for (x1,x2) in in_title(nxt,nxt2):
                if x2-x1>0.05:
                    ev.append((x1,x2,stylen,r'{\an5\fs%d\pos(%d,%d)\fad(280,280)}%s'%(s1,W//2,int(y),cl(ptxt))))
    ev.sort(key=lambda z:z[0])
    head='''[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Verse,Noto Naskh Arabic,90,&H00D2EDF7,&H00D2EDF7,&H00201810,&H00000000,0,0,0,0,100,100,0,0,1,3,0,5,40,40,0,1
Style: Prev1,Noto Naskh Arabic,44,&H66D2EDF7,&H66D2EDF7,&H00201810,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: Prev2,Noto Naskh Arabic,38,&H50D2EDF7,&H50D2EDF7,&H00201810,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,80,80,0,1
Style: Title,Noto Naskh Arabic,136,&H00D2EDF7,&H00D2EDF7,&H00201810,&H00000000,0,0,0,0,100,100,0,0,1,3,0,5,60,60,0,1
Style: Credit,Noto Naskh Arabic,%d,&H00FFFFFF,&H00FFFFFF,&H99000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''%(W,H,CRED_SZ)
    lines=["Dialogue: 0,%s,%s,%s,,0,0,0,,%s"%(fmt(a),fmt(b),st,tx) for a,b,st,tx in ev]
    open(out,'w').write(head+"\n".join(lines)+"\n")
    print('ass events', len(lines))

def run(cmd):
    print('+', ' '.join(cmd[:6]), '...', flush=True)
    r=subprocess.run(cmd)
    if r.returncode!=0: sys.exit('failed: %s'%cmd[0])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--dir', default='.')
    ap.add_argument('--duration', type=float, default=END)
    ap.add_argument('--bed', default='bed.mp4')
    ap.add_argument('--out', default='live.mp4')
    ap.add_argument('--ass', default='stream.ass')
    ap.add_argument('--stream', action='store_true')
    a=ap.parse_args()
    os.chdir(a.dir)
    verses=load_verses('.')
    build_ass(verses, a.ass)
    # bed: the portrait segments, crossfaded, concatenated into one loopable file
    segs=sorted(glob.glob('seg/b*.mp4'))
    if not segs: sys.exit('no seg/b*.mp4')
    inputs=[]
    for s in segs: inputs += ['-i', s]
    fg=[]
    for i,s in enumerate(segs):
        fg.append('[%d:v]fps=30,setsar=1[v%d]'%(i,i))
    prev='v0'; acc=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',segs[0]]).strip())
    for i in range(1,len(segs)):
        d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',segs[i]]).strip())
        off=max(0.0, acc-FADE); out='x%d'%i
        fg.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[%s]'%(prev,i,FADE,round(off,3),out))
        prev=out; acc=acc+d-FADE
    fg.append('[%s]copy[bed]'%prev)
    run(['ffmpeg','-y','-v','error']+inputs+['-filter_complex',';'.join(fg),'-map','[bed]',
         '-c:v','libx264','-preset','ultrafast','-b:v','700k','-pix_fmt','yuv420p','-g','60','-r','30',a.bed])
    # audio: the two recitation parts joined
    if not os.path.exists('audio.m4a'):
        open('al.txt','w').write("file 'a1.m4a'\nfile 'a2.m4a'\n")
        run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','al.txt','-c','copy','audio.m4a'])
    run(['ffmpeg','-y','-v','error','-stream_loop','-1','-i',a.bed,'-loop','1','-i','scrim_720x1280_v2.png',
         '-i','audio.m4a','-filter_complex','[0:v][1:v]overlay=0:0[sc];[sc]ass=%s[v]'%a.ass,
         '-map','[v]','-map','2:a','-c:v','libx264','-preset','veryfast','-b:v','600k','-maxrate','700k',
         '-bufsize','1400k','-pix_fmt','yuv420p','-g','60','-r','30','-c:a','aac','-b:a','96k',
         '-t',str(a.duration),a.out])
    if a.stream:
        key=os.environ.get('FB_STREAM_KEY','')
        if not key: sys.exit('FB_STREAM_KEY missing')
        run(['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-re','-t',str(a.duration),'-i',a.out,
             '-c','copy','-f','flv','rtmps://live-api-s.facebook.com:443/rtmp/%s'%key])

if __name__=='__main__': main()
