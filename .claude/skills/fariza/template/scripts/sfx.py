# work/base.mp4 + work/data.json -> work/mix.wav: голос + тихие звуки (на ~10 дБ ниже голоса), громкость под Reels
import json, subprocess
d = json.load(open('work/data.json')); ev = d['ev']; P = json.load(open('work/plan.json'))
K = set(k.lower() for k in P.get('keys', []))
G = {'pop': -33, 'thud': -31, 'whoosh': -28, 'boom': -36, 'cin1': -33, 'crunch1': -25, 'crunch2': -25, 'crunch3': -27, 'wipe': -30, 'ding': -32}
L = [(0.05, 'whoosh')]
if P.get('bw') and P['bw'][0][0] == 0: L.append((P['bw'][0][1] - 0.05, 'wipe'))
L += [(n['a'], 'thud') for n in ev['nums']]
for s in ev['st']: L += [(s['a'] - 0.08, 'whoosh'), (s['a'] + 0.12, 'pop')]
for a, b in P.get('bw', [])[1:]: L += [(a - 0.05, 'boom')]
L += [(ev['end'] - 0.05, 'wipe'), (ev['end'] + 0.35, 'ding')]
busy = [t for t, _ in L]; c = 0
for s in d['subs']:
    for l in s['lines']:
        for w, st, t in l:
            if st == 'b' and w.lower() in K and all(abs(t - b) > 0.5 for b in busy): L.append((t, 'crunch%d' % (c % 3 + 1))); c += 1
inp, fc = ['-i', 'work/base.mp4'], []
for i, (t, f) in enumerate(sorted(L)):
    ms = int(max(0, t) * 1000); inp += ['-i', f'a/sfx/{f}.wav']
    fc.append(f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={G[f]}dB,adelay={ms}|{ms}[s{i}]")
fc.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=280:t=q:w=1.2:g=-3,equalizer=f=3500:t=q:w=1.5:g=1.5,agate=threshold=0.015:ratio=2.5:range=0.32:attack=4:release=160:knee=4[v]")
fc.append("[v]" + "".join(f"[s{i}]" for i in range(len(L))) + f"amix=inputs={len(L)+1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', '48000', 'work/mix.wav'], check=True)
print(len(L), 'звуков -> work/mix.wav')
