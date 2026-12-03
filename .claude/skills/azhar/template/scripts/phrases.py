# work/subs.json (от cut.py) + work/plan.json -> work/data.json для style.html
# Фраза 2–3 яруса: мелкие слова сверху/снизу, одно крупное (ключевое) посередине, одно — жёлтым курсивом.
import json
d = json.load(open('work/subs.json')); P = json.load(open('work/plan.json'))
KEY = set(k.lower() for k in P.get('keys', []))
STOP = set('и в на но а что как это они он она мы вы не то же ли бы да вот так там уже всё все его их им ему если когда потом почему потому чтобы тогда тоже может быть этот эта этой своей своём какие что-то какие-то через всегда соответственно'.split())
W = []
for s in d['subs']:
    for w, t in s['words']: W.append({'w': w, 's': t})
    W[-1]['end'] = s['end']
ph, cur = [], []
for i, w in enumerate(W):
    cur.append(w); nx = W[i + 1] if i + 1 < len(W) else None
    gap = nx['s'] - (w.get('end') or nx['s']) if nx else 9
    if not nx or gap > 0.3 or len(cur) >= 5 or sum(len(x['w']) for x in cur) >= 24 or (len(cur) >= 3 and nx['w'] in ('а', 'но', 'потому', 'когда', 'если', 'почему')):
        ph.append(cur); cur = []
subs = []
for n, p in enumerate(ph):
    ws = [x['w'] for x in p]
    cand = [i for i, w in enumerate(ws) if w.lower().strip('«»?') in KEY]
    big = cand[0] if cand else max(range(len(ws)), key=lambda i: len(ws[i]) if ws[i].lower() not in STOP else 0)
    if len(ws[big]) > 13: big = -1
    hand = -1
    if len(ws) >= 3 and n % 2 == 0:
        opts = [i for i in range(len(ws)) if i != big and ws[i].lower() not in STOP and len(ws[i]) >= 4]
        if opts: hand = opts[-1] if big >= 0 and opts[-1] < big else opts[0]
    st = ['b' if i == big else 'hd' if i == hand else 's' for i in range(len(ws))]
    lines = [list(range(0, big)), [big], list(range(big + 1, len(ws)))] if big >= 0 else [list(range((len(ws) + 1) // 2)), list(range((len(ws) + 1) // 2, len(ws)))]
    end = p[-1].get('end') or ph[n + 1][0]['s']
    if n + 1 < len(ph): end = min(end + 0.15, ph[n + 1][0]['s'])
    subs.append({'start': p[0]['s'], 'end': round(end, 2), 'lines': [[[ws[i], st[i], p[i]['s']] for i in l] for l in lines if l]})
D = d['duration']; END = P.get('end_len', 2.8)
ev = {'end': D, 'nums': P.get('nums', []), 'st': P.get('stickers', []), 'nick': P.get('nick'), 'card': P.get('card')}
json.dump({'duration': round(D + END, 2), 'subs': subs, 'head': P['head'], 'ev': ev}, open('work/data.json', 'w'), ensure_ascii=False)
print(len(subs), 'фраз;', 'длина', D, '+ карточка', END)
