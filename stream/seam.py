#!/usr/bin/env python3
"""Where does a segment's audio start and end inside the source?

Envelope matching (10 ms bins) rather than waveform correlation, because each
segment is AAC-encoded separately: the waveform phase differs, the loudness
contour does not. Reports the seam gap = (start of the second segment) -
(end of the first segment), in milliseconds.
"""
import array, math, subprocess, sys, json

SR = 4000
BIN = 40          # 10 ms

def pcm(path, start=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if start and start > 0:
        cmd += ['-ss', '%.3f' % start]
    if dur:
        cmd += ['-t', '%.3f' % dur]
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    a = array.array('h'); a.frombytes(subprocess.check_output(cmd)); return a

def env(a):
    return [math.sqrt(sum(x * x for x in a[i:i + BIN]) / BIN) for i in range(0, len(a) - BIN, BIN)]

def ncc(a, b):
    n = min(len(a), len(b))
    if n == 0: return 0.0
    na = math.sqrt(sum(x * x for x in a[:n])) or 1.0
    nb = math.sqrt(sum(x * x for x in b[:n])) or 1.0
    return sum(x * y for x, y in zip(a[:n], b[:n])) / (na * nb)

def locate(src_env, probe_env, lo_s, hi_s, step_s=0.01):
    """best (seconds, score) for probe inside src between lo_s and hi_s"""
    n = len(probe_env)
    best, best_s = None, -2.0
    lo = int(lo_s / step_s); hi = int(hi_s / step_s)
    for i in range(lo, hi):
        j = i * BIN // BIN  # env bins are 10 ms apart at SR=4000, BIN=40
        if j < 0 or j + n > len(src_env):
            continue
        s = ncc(probe_env, src_env[j:j + n])
        if s > best_s:
            best_s, best = s, i * step_s
    return best, best_s

def main():
    audio, seg1, seg2 = sys.argv[1], sys.argv[2], sys.argv[3]
    src = env(pcm(audio, dur=90))
    d1 = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                        '-of', 'csv=p=0', seg1]).strip())
    d2 = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                        '-of', 'csv=p=0', seg2]).strip())
    # 2 s of content, taken clear of the priming at the head and the padding at the tail
    head = env(pcm(seg2, start=0.30, dur=2.0))
    tail = env(pcm(seg1, start=max(0.0, d1 - 2.30), dur=2.0))
    t_start, s_start = locate(src, head, 0.0, 89.0)
    t_end, s_end = locate(src, tail, 0.0, 89.0)
    out = {
        'seg1_file_seconds': round(d1, 3), 'seg2_file_seconds': round(d2, 3),
        'seg1_tail_2s_starts_at_source': t_end, 'seg1_tail_match': round(s_end, 3),
        'seg2_head_2s_starts_at_source': t_start, 'seg2_head_match': round(s_start, 3),
        # the 2 s probes start 0.30 s inside each file, so undo that to get the file edges
        'seg1_content_ends_at_source': None if t_end is None else round(t_end + 2.0 + 0.30, 3),
        'seg2_content_starts_at_source': None if t_start is None else round(t_start - 0.30, 3),
        'seam_gap_ms': None if (t_end is None or t_start is None) else round(((t_start - 0.30) - (t_end + 2.30)) * 1000, 1),
    }
    print('SEAM ' + json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
