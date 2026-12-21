import numpy as np, sys, wave
from scipy.signal import lfilter, butter
SR = 44100; BPM = 72; B = 60 / BPM
DUR = float(sys.argv[2])
N = int((DUR + 0.5) * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(11)

def add(sig, t, gl=1.0, gr=None):
    gr = gl if gr is None else gr
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * gr

def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f): b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)

def piano(m, dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    s = np.zeros(n)
    for h, amp, dec in ((1, 1.0, 1.6), (2, 0.45, 2.4), (3, 0.2, 3.5), (4, 0.1, 5.0)):
        s += amp * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * dec)
    e = np.minimum(1, t / 0.006) * np.minimum(1, (dur - t) / 0.25).clip(0)
    return lp(s * e, 3000) * 0.11 * vel

def pad(ms, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for c in (-5, 5):
            s += np.sin(2 * np.pi * mtof(m) * 2 ** (c / 1200) * t + rng.random() * 6)
            s += 0.3 * (2 * ((t * mtof(m) * 2 ** (c / 1200) + rng.random()) % 1) - 1)
    s = lp(s, 900)
    e = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2).clip(0)
    return s * e * 0.018

# Am - F - C - G, 2 bars each (gentle, reflective)
prog = [([57, 60, 64], 45), ([53, 57, 60], 41), ([48, 55, 60, 64], 48), ([55, 59, 62], 43)]
arp = [0, 1, 2, 1, 2, 1]
bar_len = 4 * B
t = 0.0; k = 0
while t < DUR:
    ch, root = prog[k % 4]
    add(pad(ch + [ch[0] + 12], 2 * bar_len + 1.2), t, 0.9, 1.0)
    add(piano(root - 12, 2 * bar_len, 0.8), t)
    for b in range(2):
        for j, step in enumerate([0, 1, 1.5, 2, 3, 3.5]):
            note = ch[arp[j] % len(ch)] + 12
            st = t + b * bar_len + step * B
            add(piano(note, 1.6, 0.55 + 0.25 * (j == 0)), st, 1.0 if j % 2 else 0.75, 0.75 if j % 2 else 1.0)
    t += 2 * bar_len; k += 1

mix = np.stack([L, R], 1)
# small room reverb: a few decaying taps
rev = np.zeros_like(mix)
for d, g in ((0.031, 0.35), (0.047, 0.3), (0.071, 0.25), (0.113, 0.2), (0.167, 0.15)):
    s = int(d * SR); rev[s:] += mix[:-s] * g
mix = mix + lp(rev.T, 2500).T * 0.8
mix /= np.abs(mix).max() / 0.8
fi = int(1.5 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(2.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('bgm', N / SR)
