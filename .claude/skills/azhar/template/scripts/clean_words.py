# work/words_raw.json -> work/words.json: склеивает «что -то», «5 -10», «wi -fi», убирает «—», нумерует подряд.
# Номера в words.json и есть номера для --keep в cut.py.
import json, sys
src = sys.argv[1] if len(sys.argv) > 1 else 'work/words_raw.json'
d = json.load(open(src)); out = []
for w in d['words']:
    t = w['w']
    if t in ('—', '-', '–'): continue
    if t.startswith('-') and out: out[-1]['w'] += t; out[-1]['e'] = w['e']; continue
    out.append(dict(w))
fix = {'wi-fi': 'Wi-Fi', '5-10': '5–10'}
for k, w in enumerate(out): w['i'] = k; w['w'] = fix.get(w['w'], w['w'])
json.dump({'duration': d['duration'], 'words': out}, open('work/words.json', 'w'), ensure_ascii=False)
print(' '.join(f"{w['i']}:{w['w']}@{w['s']}" for w in out))
