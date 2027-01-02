#!/usr/bin/env python3
"""1920x1080 hour C: عاقب عزيز's CC0 recitation (not registered with YouTube Content ID),
الكهف then الرحمن then يس, with a surah title card at each change and no verse text.

The verse timings we have are aligned to the Minshawi recording, so they cannot be used here."""
import os, sys, glob, json, subprocess, argparse, math

W, H = 1920, 1080
CUR_Y = 540
CRED_Y, CRED_SZ = 983, 31
TITLE_SZ = 138
TITLE_LEN = 4.5
FADE = 2.5
SCRIM = 'scrim_1920x1080.png'

# The three surahs, in hour C's order: الكهف, الرحمن, يس
SOURCES = [
    ('الكهف', 'https://upload.wikimedia.org/wikipedia/commons/2/2d/Chapter_18%2C_Al-Kahf_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3'),
    ('الرحمن', 'https://upload.wikimedia.org/wikipedia/commons/d/d9/Chapter_55%2C_Ar-Rahman_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3'),
    ('يس', 'https://upload.wikimedia.org/wikipedia/commons/5/5b/Chapter_36%2C_Ya-Sin_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3'),
]

def run(cmd):
    print('+', ' '.join(cmd[:8]), '...', flush=True)
    if subprocess.run(cmd).returncode != 0: sys.exit('failed: %s' % cmd[0])

def probe(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())

def fmt(x):
    x = max(0.0, x); h = int(x // 3600); m = int((x % 3600) // 60); s = x % 60
    return "%d:%02d:%05.2f" % (h, m, s)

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

def build_ass(offsets, out='streamC169.ass'):
    head = '''[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Noto Naskh Arabic,204,&H00EAF7FD,&H00EAF7FD,&H00140F0A,&H00000000,0,0,0,0,100,100,0,0,1,6,1,5,120,120,0,1
Style: Credit,Noto Naskh Arabic,%d,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' % (W, H, CRED_SZ)
    ev = [(0, 10**6, 'Credit', r'{\an2\pos(%d,%d)\fad(600,0)}تلاوة عاقب عزيز — ملكية عامة (CC0, Wikimedia Commons)' % (W//2, CRED_Y))]
    for name, off in offsets:
        ev.append((off, off + TITLE_LEN, 'Title',
                   r'{\an5\fs%d\pos(%d,%d)\fad(450,700)}سورة %s' % (TITLE_SZ, W//2, CUR_Y, name)))
    lines = ["Dialogue: 0,%s,%s,%s,,0,0,0,,%s" % (fmt(a), fmt(b), st, tx) for a, b, st, tx in sorted(ev)]
    open(out,'w').write(head + "\n".join(lines) + "\n")
    print('ass events', len(lines))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='.')
    ap.add_argument('--duration', type=float, default=3600)
    ap.add_argument('--out', default='live.mp4')
    a = ap.parse_args()
    if a.dir and a.dir != '.': os.chdir(a.dir)

    parts = []
    for i, (name, url) in enumerate(SOURCES, start=1):
        p = 'c%d.mp3' % i
        if not os.path.exists(p):
            run(['curl','-fL','--retry','3','--retry-delay','2','-o',p,url])
        print(name, probe(p))
        parts.append((name, p))

    if not os.path.exists('audioC.m4a'):
        with open('alC.txt','w') as f:
            for _, p in parts: f.write("file '%s'\n" % p)
        run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','alC.txt','-c','copy','audioC.m4a'])

    offsets = []
    acc = 0.0
    for name, p in parts:
        offsets.append((name, acc))
        acc += probe(p)
    print('offsets', offsets, 'total', acc)

    build_ass(offsets)
    if not os.path.exists('bed169.mp4'): build_bed('bed169.mp4')
    run(['ffmpeg','-y','-v','error','-stream_loop','-1','-i','bed169.mp4','-loop','1','-i',SCRIM,'-i','audioC.m4a',
        '-filter_complex','[0:v]format=rgba[bg];[bg][1:v]overlay=0:0[sc];[sc]ass=streamC169.ass[v]',
        '-map','[v]','-map','2:a','-c:v','libx264','-preset','veryfast','-b:v','2500k','-maxrate','2800k',
        '-bufsize','5600k','-pix_fmt','yuv420p','-g','60','-r','30','-c:a','aac','-b:a','128k','-t',str(a.duration),a.out])
    print('wrote', a.out, probe(a.out))

if __name__ == '__main__':
    main()
