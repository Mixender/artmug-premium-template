"""Turns the per-step transcription (raw3.json: the analysis scripts separate the original song into vocal, bass and drum stems and read each one)
into the chiptune note data the game plays: tools/bgm.json. Also renders a preview WAV.

Tracks, one symbol per sixteenth note at 140 BPM: lead (square), bass (triangle, per eighth),
arpeggio built from the bass root (quiet square), drums (kick / snare / hat).
Usage: python3 bgm_build.py raw2.json [onsets.npy] preview.wav
"""
import re, json, sys, os, collections
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(sys.argv[1]))
SCALE = {1, 3, 4, 6, 8, 9, 11}                       # C# natural minor
BAR0, BAR1 = 1, 91                                   # bars kept (drops the silent lead-in and the fade tail)


def snap(m):
    if not m or m % 12 in SCALE: return m
    return m - 1 if (m - 1) % 12 in SCALE else m + 1


lead = [snap(x) for x in raw['lead']]
for i in range(1, len(lead) - 1):                    # close one-step holes, drop one-step blips
    if not lead[i] and lead[i - 1] and lead[i - 1] == lead[i + 1]: lead[i] = lead[i - 1]
for i in range(1, len(lead) - 1):                    # a one-step wobble inside a held note is not a new note
    if lead[i] and lead[i - 1] and lead[i - 1] == lead[i + 1] and abs(lead[i] - lead[i - 1]) <= 2: lead[i] = lead[i - 1]
on = np.array(raw.get('on', [0] * len(lead)))
bass = []
for b in raw['bass']:
    b = snap(b)
    while b and b > 40: b -= 12
    while b and b < 28: b += 12
    bass.append(b)
for i in range(1, len(bass) - 1):
    if bass[i - 1] == bass[i + 1] and bass[i] != bass[i - 1]: bass[i] = bass[i - 1]
k, s, h = raw['k'], raw['s'], raw['h']
drum = ['K' if k[i] > 0.5 else 'S' if s[i] > 0.5 else 'h' if h[i] > 0.5 else '.' for i in range(len(lead))]
a, b = BAR0 * 16, BAR1 * 16
lead, drum, on = lead[a:b], drum[a:b], on[a:b]; bass = bass[a // 2:b // 2]
# lead symbols: '.' rest, '-' hold, otherwise a letter for the pitch (A = MIDI 52)
sym = []
for i, m in enumerate(lead):
    if not m: sym.append('.')
    elif i and lead[i - 1] == m and not (on[i] > 0.5): sym.append('-')
    else: sym.append(chr(65 + m - 52))
# no silence at all: a note rings until the next one; in long vocal rests (over a bar) the lead sustains the bass root instead
txt = ''.join(sym); sym = list(txt)
for m in re.finditer(r'\.+', txt):
    a0, b0 = m.span(); prev = None
    if b0 - a0 <= 16 and a0 > 0:
        for q in range(a0, b0): sym[q] = '-'
        continue
    for q in range(a0, b0):
        r = bass[q // 2] if q // 2 < len(bass) else 0
        note = (r % 12 + 60 if r % 12 + 60 <= 68 else r % 12 + 48) if r else prev
        if note is None: note = 61
        sym[q] = '-' if note == prev or (prev is None and a0 > 0 and False) else chr(65 + note - 52); prev = note
bsym = []
for i, m in enumerate(bass):
    bsym.append('.' if not m else '-' if i and bass[i - 1] == m and i % 4 else chr(65 + m - 24))
out = dict(bpm=140, lead=''.join(sym), bass=''.join(bsym), drum=''.join(drum))
json.dump(out, open(os.path.join(ROOT, 'bgm.json'), 'w'))
print('steps', len(sym), 'bars', len(sym) // 16, 'lead notes', sum(1 for c in sym if c not in '.-'), 'bass notes', sum(1 for c in bsym if c not in '.-'), 'drum hits', sum(1 for c in drum if c != '.'))

# ── preview render (mirrors the in-game synth) ──
if len(sys.argv) > 2:
    import soundfile as sf
    sr = 22050; ST = 60 / 140 / 4; n = len(sym); y = np.zeros(int((n * ST + 1) * sr))
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(t, sig): i = int(t * sr); y[i:i + len(sig)] += sig[:max(0, len(y) - i)]
    def sq(f, d, v, duty=0.5): t = np.arange(int(d * sr)) / sr; return v * np.where((t * f) % 1 < duty, 1.0, -1.0) * np.minimum(1, (d - t) / 0.02) * np.exp(-t * 1.2)
    def tri(f, d, v): t = np.arange(int(d * sr)) / sr; return v * (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * np.minimum(1, (d - t) / 0.02)
    TRIAD = {1: (0, 3, 7), 3: (0, 3, 6), 4: (0, 4, 7), 6: (0, 3, 7), 8: (0, 3, 7), 9: (0, 4, 7), 11: (0, 4, 7)}
    i = 0
    while i < n:
        c = sym[i]
        if c not in '.-':
            j = i + 1
            while j < n and sym[j] == '-': j += 1
            d = (j - i) * ST + 0.07; t = np.arange(int(d * sr)) / sr; f = hz(ord(c) - 65 + 52)
            add(i * ST, 0.16 * np.where((t * f) % 1 < 0.5, 1.0, -1.0) * np.minimum(1, t / 0.008) * np.minimum(1, (d - t) / 0.07) * (1 - 0.25 * t / d))
        i += 1
    cur = 0
    for i, c in enumerate(bsym):
        if c not in '.-':
            j = i + 1
            while j < len(bsym) and bsym[j] == '-': j += 1
            cur = ord(c) - 65 + 24; add(i * 2 * ST, tri(hz(cur), (j - i) * 2 * ST * 1.0, 0.3))
        elif c == '.': cur = 0
        if cur:
            tr = TRIAD.get(cur % 12, (0, 3, 7))
            for q in range(2):
                st = i * 2 + q; m = cur + 36 + (tr + (12,))[st % 4]
                add(st * ST, sq(hz(m), ST * 1.0, 0.035 if any(ch != '.' for ch in sym[st // 16 * 16:st // 16 * 16 + 16]) else 0.075))
    rng = np.random.default_rng(1)
    for i, c in enumerate(drum):
        if c == 'K': t = np.arange(int(0.12 * sr)) / sr; add(i * ST, 0.5 * np.sin(2 * np.pi * (50 * t + 100 * 0.04 * (1 - np.exp(-t / 0.04)))) * np.exp(-t * 22))
        elif c == 'S': t = np.arange(int(0.1 * sr)) / sr; add(i * ST, 0.22 * rng.uniform(-1, 1, len(t)) * np.exp(-t * 28))
        elif c == 'h': t = np.arange(int(0.03 * sr)) / sr; nz = rng.uniform(-1, 1, len(t)); add(i * ST, 0.08 * np.diff(nz, prepend=0) * np.exp(-t * 90))
    sf.write(sys.argv[2], (y / max(1, np.abs(y).max()) * 0.9).astype(np.float32), sr)
