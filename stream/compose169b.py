#!/usr/bin/env python3
"""1920x1080 hour-B composition for the مصحف الفجر live: الكهف, then الرحمن, then يس.
Fills the player, and keeps every verse inside the central 9:16 band (x 656-1264)
so a vertical crop of this render would still show the text."""
import json, math, os, subprocess, sys, argparse, glob

W, H = 1920, 1080
CUR_Y = 540
TITLE_SZ = 138
CRED_Y = 983
CRED_SZ = 31
TITLE_LEN = 3.4
FADE = 2.5
MARGIN = 61
SCRIM = 'scrim_1920x1080.png'

def cl(s): return s.replace('{', '(').replace('}', ')')
def fsize(t): return max(44, min(118, int(round(1166 / math.sqrt(max(len(t), 1))))))
def block(t):
    f = fsize(t); L = len(t)
    lines = max(1, int(math.ceil(L * f / 2362.0)))
    return f, lines, lines * f * 1.35
def fmt(x):
    x = max(0.0, x); h = int(x // 3600); m = int((x % 3600) // 60); s = x % 60
    return "%d:%02d:%05.2f" % (h, m, s)

# Hour B order: الكهف (a2, 2115.34 s) then الرحمن + يس (a1, 1484.77 s).
OFF_KAHF = 0.0
OFF_RAHMAN = 2115.344
OFF_YASIN = 2647.344

def load_verses(root):
    v = []
    for idx, (f, off) in enumerate([('t18_full.json', OFF_KAHF),
                                    ('t55_full.json', OFF_RAHMAN),
                                    ('t36_full.json', OFF_YASIN)]):
        for x in json.load(open(os.path.join(root, f))):
            v.append((x['start'] + off, x['end'] + off, x['text'], idx))
    v.sort(key=lambda z: z[0]); return v

def build_ass(verses, out):
    titles = [(OFF_KAHF, 'سورة الكهف'), (OFF_RAHMAN, 'سورة الرحمن'), (OFF_YASIN, 'سورة يس')]
    ev = [(0, 10**6, 'Credit', r'{\an2\pos(%d,%d)\fad(600,0)}تلاوة الشيخ محمد صديقي المنشاوي — ملكية عامة (Wikimedia Commons)' % (W//2, CRED_Y))]
    for (ts, name) in titles:
        ev.append((ts, ts + TITLE_LEN, 'Title', r'{\an5\fs%d\pos(%d,%d)\fad(450,600)}%s' % (TITLE_SZ, W//2, CUR_Y, name)))
    def in_title(a, b):
        out = []
        for (ts, _) in titles:
            t0, t1 = ts, ts + TITLE_LEN
            if b <= t0 or a >= t1: out.append((a, b))
            else:
                if a < t0: out.append((a, t0))
                if b > t1: out.append((t1, b))
        return out
    for i, (s, e, txt, su) in enumerate(verses):
        f, lines, bh = block(txt); top = CUR_Y - bh / 2.0
        for (x1, x2) in in_title(s, e):
            if x2 - x1 > 0.05:
                ev.append((x1, x2, 'Verse', r'{\an5\fs%d\move(%d,%d,%d,%d,0,320)\fad(300,220)}%s'
                           % (f, W//2, int(CUR_Y+14), W//2, int(CUR_Y), cl(txt))))
        for j, stylen in ((1, 'Prev1'), (2, 'Prev2')):
            if i - j < 0: continue
            _, _, ptxt, psu = verses[i-j]
            if psu != su: continue
            s1 = max(40, int(round(f*0.40))) if stylen == 'Prev1' else max(34, int(round(f*0.34)))
            y = top - 45 - (0 if stylen == 'Prev1' else (max(40, int(round(f*0.40)))*1.45 + 22))
            if y < 135: y = 135
            nxt = verses[i][0]; nxt2 = verses[i+1][0] if i+1 < len(verses) else 10**6
            for (x1, x2) in in_title(nxt, nxt2):
                if x2 - x1 > 0.05:
                    ev.append((x1, x2, stylen, r'{\an5\fs%d\pos(%d,%d)\fad(280,280)}%s' % (s1, W//2, int(y), cl(ptxt))))
    ev.sort(key=lambda z: z[0])
    head = '''[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Verse,Noto Naskh Arabic,170,&H00EAF7FD,&H00EAF7FD,&H00140F0A,&H00000000,0,0,0,0,100,100,0,0,1,6,1,5,%d,%d,0,1
Style: Prev1,Noto Naskh Arabic,52,&H00EAF7FD,&H00EAF7FD,&H00140F0A,&H00000000,0,0,0,0,100,100,0,0,1,3,1,5,120,120,0,1
Style: Prev2,Noto Naskh Arabic,44,&H26EAF7FD,&H26EAF7FD,&H00140F0A,&H00000000,0,0,0,0,100,100,0,0,1,3,1,5,150,150,0,1
Style: Title,Noto Naskh Arabic,204,&H00EAF7FD,&H00EAF7FD,&H00140F0A,&H00000000,0,0,0,0,100,100,0,0,1,6,1,5,120,120,0,1
Style: Credit,Noto Naskh Arabic,%d,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' % (W, H, MARGIN, MARGIN, CRED_SZ)
    lines = ["Dialogue: 0,%s,%s,%s,,0,0,0,,%s" % (fmt(a), fmt(b), st, tx) for a, b, st, tx in ev]
    open(out, 'w').write(head + "\n".join(lines) + "\n")
    print('ass events', len(lines))

def run(cmd):
    print('+', ' '.join(cmd[:8]), '...', flush=True)
    if subprocess.run(cmd).returncode != 0: sys.exit('failed: %s' % cmd[0])

def probe(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def build_bed(out='bed169.mp4'):
    segs = sorted(glob.glob('seg169/b*.mp4'))
    inputs = []
    for s in segs: inputs += ['-i', s]
    fg = []; prev = 'v0'; acc = probe(segs[0])
    for i, s in enumerate(segs):
        fg.append('[%d:v]fps=30,setsar=1[v%d]' % (i, i))
    for i in range(1, len(segs)):
        d = probe(segs[i]); off = max(0.0, acc - FADE); o = 'x%d' % i
        fg.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[%s]' % (prev, i, FADE, round(off,3), o))
        prev = o; acc = acc + d - FADE
    fg.append('[%s]copy[bed]' % prev)
    run(['ffmpeg','-y','-v','error'] + inputs + ['-filter_complex',';'.join(fg),'-map','[bed]',
        '-c:v','libx264','-preset','ultrafast','-b:v','5M','-pix_fmt','yuv420p','-g','60','-r','30',out])
    print('bed', probe(out))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='.')
    ap.add_argument('--duration', type=float, default=40)
    ap.add_argument('--out', default='live.mp4')
    ap.add_argument('--ass', default='streamB169.ass')
    ap.add_argument('--bed', default='bed169.mp4')
    a = ap.parse_args()
    if a.dir and a.dir != '.':
        os.chdir(a.dir)
    build_ass(load_verses('.'), a.ass)
    if not os.path.exists(a.bed): build_bed(a.bed)
    if not os.path.exists('audioB.m4a'):
        open('alB.txt','w').write("file 'a2.m4a'\nfile 'a1.m4a'\n")
        run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','alB.txt','-c','copy','audioB.m4a'])
    run(['ffmpeg','-y','-v','error','-stream_loop','-1','-i',a.bed,'-loop','1','-i',SCRIM,'-i','audioB.m4a',
        '-filter_complex','[0:v]format=rgba[bg];[bg][1:v]overlay=0:0[sc];[sc]ass=%s[v]' % a.ass,
        '-map','[v]','-map','2:a','-c:v','libx264','-preset','veryfast','-b:v','2500k','-maxrate','2800k',
        '-bufsize','5600k','-pix_fmt','yuv420p','-g','60','-r','30','-c:a','aac','-b:a','128k','-t',str(a.duration),a.out])
    print('wrote', a.out, probe(a.out))

if __name__ == '__main__':
    main()
