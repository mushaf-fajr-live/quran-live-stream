#!/usr/bin/env python3
"""Short private test render: nature bed + a supplied audio file, no verse text.

Used to check whether a candidate recitation clears YouTube's Content ID before it
goes anywhere near the public channel."""
import os, sys, glob, subprocess, argparse

W, H = 1920, 1080
CRED_Y, CRED_SZ = 983, 31
FADE = 2.5
SCRIM = 'scrim_1920x1080.png'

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

def build_ass(out='test.ass'):
    head = '''[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Credit,Noto Naskh Arabic,%d,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' % (W, H, CRED_SZ)
    ev = "Dialogue: 0,0:00:00.00,9:59:59.00,Credit,,0,0,0,,{\\an2\\pos(%d,%d)}تلاوة عاقب عزيز — ملكية عامة (CC0, Wikimedia Commons)" % (W//2, CRED_Y)
    open(out,'w').write(head + ev + "\n")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='.')
    ap.add_argument('--duration', type=float, default=200)
    ap.add_argument('--audio', default='test_audio.mp3')
    ap.add_argument('--out', default='live.mp4')
    a = ap.parse_args()
    if a.dir and a.dir != '.': os.chdir(a.dir)
    build_ass('test.ass')
    if not os.path.exists('bed169.mp4'): build_bed('bed169.mp4')
    run(['ffmpeg','-y','-v','error','-stream_loop','-1','-i','bed169.mp4','-loop','1','-i',SCRIM,'-i',a.audio,
        '-filter_complex','[0:v]format=rgba[bg];[bg][1:v]overlay=0:0[sc];[sc]ass=test.ass[v]',
        '-map','[v]','-map','2:a','-c:v','libx264','-preset','veryfast','-b:v','2500k','-maxrate','2800k',
        '-bufsize','5600k','-pix_fmt','yuv420p','-g','60','-r','30','-c:a','aac','-b:a','128k','-t',str(a.duration),a.out])
    print('wrote', a.out, probe(a.out))

if __name__ == '__main__':
    main()
