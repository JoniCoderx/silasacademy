#!/usr/bin/env python3
"""Joins the two hosts' recordings into one MP3 per unit and writes aud.json.

Usage: python3 audio.py <folder with raw/*.mp3 and raw/*.json> <output folder>
Each raw JSON lists [unit_host, start, end] per spoken line, in order (host: f = teacher, m = student).
"""
import glob, json, os, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np
import build
SR = 24000
src, out = sys.argv[1:3]

def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)

clips = {}
for j in sorted(glob.glob(f'{src}/raw/*.json')):
    x = pcm(j[:-5] + '.mp3'); parts = [(k, x[max(0, int((a - .06) * SR)):int((b + .12) * SR)]) for k, a, b in json.load(open(j))]
    rms = np.sqrt(np.mean(np.concatenate([p for _, p in parts]) ** 2))
    for k, p in parts:
        p = p * (0.085 / rms); n = int(.012 * SR); ramp = np.linspace(0, 1, n); p = p.copy(); p[:n] *= ramp; p[-n:] *= ramp[::-1]
        clips.setdefault(k, []).append(p)
os.makedirs(out, exist_ok=True); aud = {}
for uid, t in build.load()['talk'].items():
    it = {h: iter(clips[f'{uid}_{h}']) for h in 'fm'}; seq = []; starts = []; at = 0
    for i, l in enumerate(t['lines']):
        if i: gap = np.zeros(int(.38 * SR), np.float32); seq.append(gap); at += len(gap)
        c = next(it['f' if l['s'] == 'חגית' else 'm']); starts.append(round(at / SR + .04, 2)); seq.append(c); at += len(c)
    if any(next(x, None) is not None for x in it.values()): sys.exit(f'{uid}: more clips than lines')
    a = np.clip(np.concatenate(seq + [np.zeros(int(.6 * SR), np.float32)]), -.97, .97).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=6dB,alimiter=limit=0.84:level=false', '-c:a', 'libmp3lame', '-b:a', '56k', '-metadata', f'title={t["title"]}', '-metadata', 'album=Silas Academy', f'{out}/{uid}.mp3'], input=a.tobytes(), check=True)
    aud[uid] = {'d': round(len(a) / SR), 's': starts}; print(uid, aud[uid]['d'], 's', len(starts), 'lines', os.path.getsize(f'{out}/{uid}.mp3') // 1024, 'KB')
json.dump(aud, open(os.path.join(build.HERE, 'aud.json'), 'w'), separators=(',', ':'))
