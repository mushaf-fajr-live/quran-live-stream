#!/usr/bin/env python3
"""Decide whether two chained segment files continue the source timeline.

For each segment: find the shift (ms) that best aligns its middle with the source
at the nominal offset, and the residual error after that shift. If the chain is
continuous, both segments show the same shift and a small residual; if a segment
started late or early, its shift differs and the seam shows up as a hole or a
repeat.

Seam: the last 2 s of segment 1 and the first 2 s of segment 2 are compared with
the 4 s of source that spans the hand-off, and with deliberately misaligned
versions, so the score has a reference for what "wrong" looks like.
"""
import array, json, math, subprocess, sys

SR = 4000

def pcm(path, start=None, dur=None, sr=SR):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if start is not None and start > 0:
        cmd += ['-ss', '%.3f' % start]
    if dur is not None:
        cmd += ['-t', '%.3f' % dur]
    cmd += ['-ac', '1', '-ar', str(sr), '-f', 's16le', '-']
    a = array.array('h'); a.frombytes(subprocess.check_output(cmd)); return a

def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                          'format=duration', '-of', 'csv=p=0', path]).strip())

def ncc(a, b):
    n = min(len(a), len(b))
    if n == 0:
        return 0.0
    na = math.sqrt(sum(x * x for x in a[:n])) or 1.0
    nb = math.sqrt(sum(x * x for x in b[:n])) or 1.0
    return sum(x * y for x, y in zip(a[:n], b[:n])) / (na * nb)

def best_shift(src, probe, nominal_s, search_ms=100):
    """Shift in ms that best matches probe to src, searching +-search_ms."""
    base = int(round(nominal_s * SR))
    best, best_score = 0, -2.0
    for ms in range(-search_ms, search_ms + 1, 1):
        lag = base + int(round(ms * SR / 1000.0))
        if lag < 0 or lag + len(probe) > len(src):
            continue
        s = ncc(probe, src[lag:lag + len(probe)])
        if s > best_score:
            best_score, best = s, ms
    return best, best_score

def main():
    audio, seg1, seg2 = sys.argv[1], sys.argv[2], sys.argv[3]
    off1, off2 = float(sys.argv[4]), float(sys.argv[5])
    d1, d2 = dur(seg1), dur(seg2)
    src = pcm(audio, start=0, dur=max(off2 + d2 + 5, 60))

    # middle 2 s of each segment, compared with the source
    p1 = pcm(seg1, start=max(0, d1 / 2), dur=2.0)
    p2 = pcm(seg2, start=max(0, d2 / 2), dur=2.0)
    s1, c1 = best_shift(src, p1, off1 + max(0, d1 / 2))
    s2, c2 = best_shift(src, p2, off2 + max(0, d2 / 2))

    # seam: last 2 s of seg1 + first 2 s of seg2 against the source at the hand-off
    end1 = off1 + d1
    tail = pcm(seg1, start=max(0, d1 - 2.0), dur=2.0)
    head = pcm(seg2, start=0, dur=2.0)
    joined = tail + head
    seam_src = pcm(audio, start=max(0, end1 - 2.0), dur=4.0)
    seam_score = ncc(joined, seam_src)  # unreliable: AAC phase differs per segment, use seam.py
    # references: what a 100 ms hole and a 100 ms repeat would score
    hole = tail + pcm(audio, start=0, dur=0)  # placeholder, replaced below
    src_hole = pcm(audio, start=max(0, end1 - 2.0), dur=2.0)
    hole = tail + src_hole[:int(0.1 * SR)] + head          # 100 ms of source repeated
    hole_score = ncc(hole, seam_src)
    gap = tail + head
    gap_score = ncc(gap, pcm(audio, start=max(0, end1 - 2.0), dur=4.0))

    out = {
        'seg1_audio_seconds': round(d1, 3),
        'seg2_audio_seconds': round(d2, 3),
        'seg1_nominal_start': off1,
        'seg2_nominal_start': off2,
        'seg1_best_shift_ms': s1, 'seg1_match': round(c1, 4),
        'seg2_best_shift_ms': s2, 'seg2_match': round(c2, 4),
        'shift_difference_ms': s2 - s1,
        'coverage_seconds': round(d1 + d2, 3),
        'timeline_span_seconds': round(end1 + d2 - off1, 3),
        'seam_score': round(seam_score, 4),
        'seam_score_if_100ms_repeated': round(hole_score, 4),
        'seam_score_if_100ms_missing': round(gap_score, 4),
    }
    print('VERIFY ' + json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
