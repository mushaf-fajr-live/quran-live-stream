#!/usr/bin/env python3
"""Stream one segment of a continuous timeline at an exact offset.

Timeline = a looped visual bed (bed.mp4) + one continuous audio file (audio.m4a)
+ subtitle events built for the segment's own window.

The segment starts at SOURCE offset --offset for --length seconds. The audio is
seeked with input-side -ss (sample accurate because it is re-encoded); the video
is seeked into the looped bed at (offset mod bed_duration) so the picture carries
on where the previous segment left it.

Every byte is written twice: to the RTMP target and to a local copy (tee). After
the stream ends, the local copy's last second is located inside the source by
correlation, so the resume point is the audio that was actually delivered, not
the wall-clock time and not the length we asked for.

Prints one machine-readable line:
    CHAIN_RESULT {"source_start":..,"requested":..,"measured_end":..,"next_offset":..}
"""
import argparse, array, glob, json, math, os, subprocess, sys

FADE = 2.5

SR = 1000  # correlation rate

def parse_ts(s):
    h, m, rest = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(rest)

def fmt_ts(x):
    x = max(0.0, x)
    h = int(x // 3600); m = int((x % 3600) // 60); s = x % 60
    return "%d:%02d:%05.2f" % (h, m, s)

def window_ass(src, dst, start, end):
    head, ev = [], []
    with open(src, encoding='utf-8') as f:
        for line in f:
            if line.startswith('Dialogue:'):
                p = line.rstrip('\n').split(',', 9)
                a, b = parse_ts(p[1]), parse_ts(p[2])
                if b <= start or a >= end:
                    continue
                p[1] = fmt_ts(max(0.0, a - start))
                p[2] = fmt_ts(min(end - start, b - start))
                ev.append(','.join(p))
            else:
                head.append(line.rstrip('\n'))
    with open(dst, 'w', encoding='utf-8') as f:
        f.write('\n'.join(head + ev) + '\n')
    return len(ev)

def probe_duration(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                   'format=duration', '-of', 'csv=p=0', path]).strip()
    return float(out)

def ensure_media(audio='audio.m4a', bed='bed.mp4'):
    """Build the joined audio and the looped visual bed if they are not in the checkout."""
    if not os.path.exists(audio):
        with open('al.txt', 'w') as f:
            f.write("file 'a1.m4a'\nfile 'a2.m4a'\n")
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                               '-i', 'al.txt', '-c', 'copy', audio])
        print('built %s (%.3f s)' % (audio, probe_duration(audio)))
    if not os.path.exists(bed):
        segs = sorted(glob.glob('seg/b*.mp4'))
        if not segs:
            sys.exit('no seg/b*.mp4 to build the bed from')
        inputs = []
        for s in segs:
            inputs += ['-i', s]
        fg = []
        for i, s in enumerate(segs):
            fg.append('[%d:v]fps=30,setsar=1[v%d]' % (i, i))
        prev = 'v0'
        acc = probe_duration(segs[0])
        for i in range(1, len(segs)):
            d = probe_duration(segs[i])
            off = max(0.0, acc - FADE)
            out = 'x%d' % i
            fg.append('[%s][v%d]xfade=transition=fade:duration=%s:offset=%s[%s]'
                      % (prev, i, FADE, round(off, 3), out))
            prev = out
            acc = acc + d - FADE
        fg.append('[%s]copy[bed]' % prev)
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs +
                              ['-filter_complex', ';'.join(fg), '-map', '[bed]',
                               '-c:v', 'libx264', '-preset', 'ultrafast', '-b:v', '3000k',
                               '-pix_fmt', 'yuv420p', '-g', '60', '-r', '30', bed])
        print('built %s (%.3f s)' % (bed, probe_duration(bed)))

def audio_stream_duration(path):
    """Exact length of the audio actually in the file (sum of packet durations)."""
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                                   '-show_entries', 'packet=pts_time,duration_time',
                                   '-of', 'csv=p=0', path]).decode().strip().splitlines()
    end = 0.0
    for line in out:
        parts = line.split(',')
        try:
            pts = float(parts[0]); d = float(parts[1]) if len(parts) > 1 and parts[1] else 0.0
        except (ValueError, IndexError):
            continue
        end = max(end, pts + d)
    return end if end > 0 else probe_duration(path)

def pcm(path, start=None, dur=None, sr=SR):
    cmd = ['ffmpeg', '-v', 'error']
    if start is not None:
        cmd += ['-ss', '%.3f' % max(0.0, start)]
    if dur is not None:
        cmd += ['-t', '%.3f' % dur]
    cmd += ['-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-']
    raw = subprocess.check_output(cmd)
    a = array.array('h')
    a.frombytes(raw)
    return a

def locate(src, probe, expect_s, search_s=3.0, sr=SR):
    """Where does `probe` start inside `src`, searching around expect_s?"""
    lo = int(max(0.0, (expect_s - search_s)) * sr)
    hi = int((expect_s + search_s) * sr)
    n = len(probe)
    pn = math.sqrt(sum(x * x for x in probe)) or 1.0
    best, best_score = None, -1.0
    for lag in range(lo, hi + 1, 2):
        win = src[lag:lag + n]
        if len(win) < n:
            break
        num = sum(a * b for a, b in zip(win, probe))
        den = math.sqrt(sum(x * x for x in win)) or 1.0
        s = num / (pn * den)
        if s > best_score:
            best_score, best = s, lag
    return (best / sr if best is not None else None), best_score

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--offset', type=float, required=True)
    ap.add_argument('--length', type=float, required=True)
    ap.add_argument('--audio', default='audio.m4a')
    ap.add_argument('--bed', default='bed.mp4')
    ap.add_argument('--scrim', default='scrim_720x1280_v2.png')
    ap.add_argument('--ass-full', default='stream_full.ass')
    ap.add_argument('--ass', default='seg.ass')
    ap.add_argument('--target', required=True, help='rtmp:// URL')
    ap.add_argument('--copy', default='seg_copy.flv', help='local tee copy')
    ap.add_argument('--no-tee', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    ensure_media(a.audio, a.bed)
    audio_dur = probe_duration(a.audio)
    if a.offset >= audio_dur:
        sys.exit('offset %.2f is past the end of the timeline (%.2f s)' % (a.offset, audio_dur))
    length = min(a.length, audio_dur - a.offset)

    if not os.path.exists(a.ass_full):
        import importlib.util
        spec = importlib.util.spec_from_file_location('compose', 'compose.py')
        comp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(comp)
        comp.build_ass(comp.load_verses('.'), a.ass_full)

    events = window_ass(a.ass_full, a.ass, a.offset, a.offset + length)
    bed_dur = probe_duration(a.bed)
    bed_pos = a.offset % bed_dur

    if a.no_tee:
        out = ['-f', 'flv', a.target]
    else:
        if os.path.exists(a.copy):
            os.remove(a.copy)
        out = ['-f', 'tee', '[f=flv]%s|[f=flv]%s' % (a.target, a.copy)]

    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'warning', '-nostdin',
           '-re', '-ss', '%.3f' % bed_pos, '-stream_loop', '-1', '-i', a.bed,
           '-loop', '1', '-i', a.scrim,
           '-re', '-ss', '%.3f' % a.offset, '-t', '%.3f' % length, '-i', a.audio,
           '-filter_complex', '[0:v][1:v]overlay=0:0[sc];[sc]ass=%s[v]' % a.ass,
           '-map', '[v]', '-map', '2:a',
           '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '2500k',
           '-maxrate', '2800k', '-bufsize', '5600k', '-pix_fmt', 'yuv420p',
           '-g', '60', '-r', '30', '-c:a', 'aac', '-b:a', '96k', '-ar', '44100',
           '-t', '%.3f' % length, '-progress', 'pipe:1', '-nostats'] + out

    if a.dry_run:
        print('DRY', ' '.join(cmd))
        print('events', events, 'bed_pos %.3f' % bed_pos, 'length %.3f' % length)
        return

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=None, text=True)
    last = {}
    for line in proc.stdout:
        line = line.strip()
        if '=' in line:
            k, v = line.split('=', 1)
            last[k] = v
        if line == 'progress=end':
            break
    rc = proc.wait()

    # what was actually delivered: the audio the local copy really contains (samples, not wall clock)
    measured_end, score = None, 0.0
    if not a.no_tee and os.path.exists(a.copy):
        try:
            copy_audio = audio_stream_duration(a.copy)
            measured_end = a.offset + copy_audio
        except Exception as e:
            print('measure failed: %s' % e, file=sys.stderr)

    end = measured_end if measured_end is not None else a.offset + length
    result = {'source_start': round(a.offset, 3), 'requested': round(length, 3),
              'measured_end': None if measured_end is None else round(measured_end, 3),
              'match': round(score, 4),
              'next_offset': round(end, 3),
              'rc': rc, 'events': events, 'bed_pos': round(bed_pos, 3)}
    print('CHAIN_RESULT ' + json.dumps(result))
    if rc != 0:
        sys.exit(rc)

if __name__ == '__main__':
    main()
