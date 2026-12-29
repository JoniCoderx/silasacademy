#!/usr/bin/env python3
"""Joins the checked narration lines into one MP3 per unit and writes aud.json.

Usage: python3 audio.py <folder with raw/*.wav> <picks.json> <output folder>
picks.json: {"n1_00": ["n1_00_1", end second of the last word], ...} - the take that passed the transcription check.
"""
import json, os, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np
import build, say
SR = 24000
src, picks, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]

def clip(name, end):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{src}/raw/{name}.wav', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    x = x[:int((end + .22) * SR)].copy()
    on = np.flatnonzero(np.abs(x) > .02); x = x[max(0, on[0] - int(.05 * SR)):]
    x *= .085 / np.sqrt(np.mean(x ** 2)); n = int(.012 * SR); m = int(.09 * SR)
    x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x

os.makedirs(out, exist_ok=True); aud = {}
for n in range(1, build.UNITS + 1):
    seq, starts, at = [], [], 0
    for i, _ in enumerate(say.lines(n)):
        c = clip(*picks[f'n{n}_{i:02d}'])
        if i: g = np.zeros(int(.45 * SR), np.float32); seq.append(g); at += len(g)
        starts.append(round(at / SR + .04, 2)); seq.append(c); at += len(c)
    a = np.clip(np.concatenate(seq + [np.zeros(int(.6 * SR), np.float32)]), -.97, .97).astype(np.float32)
    title = build.unit(n)[0]['title']
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=6dB,alimiter=limit=0.84:level=false', '-c:a', 'libmp3lame', '-b:a', '56k', '-metadata', f'title={title}', '-metadata', 'album=Silas Academy', f'{out}/n{n}.mp3'], input=a.tobytes(), check=True)
    aud[f'n{n}'] = {'d': round(len(a) / SR), 's': starts}; print(f'n{n}', aud[f'n{n}']['d'], 's', len(starts), 'lines')
json.dump(aud, open(os.path.join(build.HERE, 'aud.json'), 'w'), separators=(',', ':'))
