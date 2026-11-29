# Video 19's narration timing (CLAUDE.md 6.2 Step 6): steps-timing.py (pauses 0.15 s, the beats kept, step beats where a clip
# needs longer than 1.6 s from its landing to the next: --gaps), then 1.0 s of silence after "This is a tree shaker.", where
# the shake plays (W3_S) under its own sound and the label. Gate C played the version with no --gaps (narr_gateC).
#   python3 19-narr.py <work dir> <gaps.json or -> <out>   ->  <work>/audio/narr_<out>.wav/.mp3, words_<out>.json
import json, os, subprocess, sys, wave
import numpy as np
WORK, GAPS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__)); INS = 1.0
args = [sys.executable, f'{HERE}/steps-timing.py', WORK, f'{HERE}/19-script.txt', '--out', f'{OUT}_t']
if GAPS != '-': args += ['--gaps', GAPS]
print(subprocess.run(args, capture_output=True, text=True).stdout[-1800:])
A = f'{WORK}/audio'; W = json.load(open(f'{A}/words_{OUT}_t.json'))
i = [k for k, w in enumerate(W) if w['w'].startswith('shaker.')][0]; cut = (W[i]['b'] + W[i + 1]['a']) / 2
with wave.open(f'{A}/narr_{OUT}_t.wav', 'rb') as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2')
n = int(round(cut * sr)); y = np.concatenate([x[:n], np.zeros(int(INS * sr), '<i2'), x[n:]])
with wave.open(f'{A}/narr_{OUT}.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(y.tobytes())
for w in W:
    if w['a'] >= cut: w['a'] = round(w['a'] + INS, 3); w['b'] = round(w['b'] + INS, 3)
z = np.abs(y.astype(np.float32)) < 7; runs = []; i = 0                       # digital silences of 0.2 s or more
while i < len(z):
    if z[i]:
        j = i
        while j < len(z) and z[j]: j += 1
        if (j - i) / sr >= 0.2: runs.append((i / sr, j / sr))
        i = j
    else: i += 1
for w in W:                                       # a word stretched back over a pause starts where the pause ends
    for s0, s1 in runs:
        if w['a'] - 0.02 <= s0 < w['b'] and s1 < w['b'] - 0.05: w['a'] = round(s1, 3)
json.dump(W, open(f'{A}/words_{OUT}.json', 'w'), indent=0)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{A}/narr_{OUT}.wav', '-ac', '2', '-b:a', '192k', f'{A}/narr_{OUT}.mp3'], check=True)
L = [w for w in W if w.get('land')]
print(f'{OUT}: {len(y) / sr:.2f} s; the shake beat at {cut:.2f} s')
print('landings and the gap to the next:', [(w['w'].strip('.,'), round(w['a'], 2), round(L[j + 1]['a'] - w['a'], 2) if j + 1 < len(L) else None) for j, w in enumerate(L)])
print('Buts:', [round(w['a'], 2) for w in W if w['w'].lower().startswith('but')])
