# usage: python3 scripts/build.py [c1 c2 …]  -> work/cN/overlay.json (хук, субтитры, вставки, финал)
# ПРИМЕР — данные из ролика Маржанай (6 клипов). Для нового ролика меняй RANGES, HOOK, OPT, INS.
# RANGES — номера слов из work/words_fixed.json (те же, что в --keep у cut.py).
# Вставки: (с какого слова, по какое, параметры). Типы:
#   list (mode side) — тёмная карточка справа, пункты с галочкой появляются по словам
#   chain (mode side) — шаги со стрелками ↓
#   big — полный экран: размытый фон + крупный текст (+icon: brain|warn|child)
#   strike — фраза зачёркивается красным в момент слова ts, ниже cap
#   vid (mode vid) — стоковое видео во весь кадр: video, ss (с какой секунды), cx (0..1 — куда кропать 9:16), title
#   igcard (mode side) — аватар + имя + @аккаунт (когда говорят о специалисте/центре)
#   brain — голова ребёнка, мозг растёт, нейроны, счётчик 0→5 жас
import json, re, sys
RANGES = {"c1":"5-44 46-74","c2":"76-193 199-236","c3":"241-246 249-293 295-323 325-344",
          "c4":"346-431 434-436 439-469","c5":"474-574","c6":"577-655"}
HOOK = {
 "c1": ("«Өсе келе қояды» деп күтпеңіз", "Сіздің күтуіңіз басқа балаға зиян"),
 "c2": ("«Қамшымен сабадым»", "деді ана. Ал баланың миында хаос еді…"),
 "c3": ("Балаңыз өтірік айта ма?", "Бұл еркелік емес — дабыл белгісі болуы мүмкін"),
 "c4": ("Диагноз айтпаймын", "Тіпті анық көрініп тұрса да. Неге?"),
 "c5": ("Балаңыз басқаны ұрса", "Жауапты — бала емес, СІЗ"),
 "c6": ("5 жасқа дейін үлгеріңіз", "Кейін баланың миы қатып қалады"),
}
# настройки по клипу: hook_end (сек, по умолчанию 3.0), soft (спокойные субтитры без «прыжка»)
OPT = {"c2": {"hook_end": 1.0, "soft": True}, "c6": {"hook_end": 2.1}}
# вставки: (from, to, dict)  — номера слов исходника
INS = {
 "c1": [(20,26,dict(type="list",mode="side",title="Бұзылыстар",items=[["Аутизм",21],["ЗРР",22],["ЗПР",23]])),
        (33,41,dict(type="list",mode="side",title="Қабылдау",items=[["Естіп қабылдау",34],["Көріп қабылдау",36],["Есте сақтау",38]])),
        (52,59,dict(type="strike",title="«Жарайды,<br>өтіп кетеді»",ts=59,cap="Немқұрайлы<br>қарамаңыз")),
        (68,74,dict(type="big",icon="child",title="Басқа бала<br>зардап шегеді"))],
 "c2": [(93,96,dict(type="strike",title="«Құр еркелік»",ts=96)),
        (121,124,dict(type="big",icon="brain",title="Миының жұмысы",cap="дұрыс болмай тұр")),
        (162,168,dict(type="big",title="«Қамшымен<br>сабадым»",cap="дейді ана…")),
        (199,209,dict(type="big",icon="brain",title="Миы — хаос",cap="ол бала кінәлі емес"))],
 "c3": [(255,301,dict(type="list",mode="side",title="Дабыл белгілері",items=[["Өтірік көп айтады",257],["Болмағанды «болды» дейді",262],["Өзінен өзі күледі",271],["Балаларға тиісіп ұрады",277],["Үнемі құлап-сүрінеді",283],["Шектен тыс назар қалайды",289],["«Жоқ» дегенді түсінбейді",298]])),
        (303,305,dict(type="big",icon="warn",title="Дабыл қағыңыз")),
        (306,323,dict(type="chain",mode="side",title="Кімге бару?",items=[["Психолог",308],["Невропатолог",321]])),
        (328,344,dict(type="list",mode="side",title="Маманды тексеріңіз",items=[["Дипломы бар ма?",330],["Опыты бар ма?",333]]))],
 "c4": [(369,376,dict(type="big",title="Диагноз<br>қоймаймын",cap="ешқашан, ешкімнің баласына")),
        (391,399,dict(type="igcard",mode="side",avatar="karlygash.png",title="Қарлығаш",cap="логопед-дефектолог",handle="@abdrakhmanova_logoped")),
        (400,410,dict(type="igcard",mode="side",title="Ерекше бала",cap="орталығы",handle="@erekshebala_ortalygy")),
        (459,464,dict(type="big",title="Ақшаны<br>аямаймын",cap="арнайы мамандарға жүгінем"))],
 "c5": [(478,484,dict(type="list",mode="side",title="Немқұрайлы қарамаңыз",items=[["Денсаулығына",477],["Іс-әрекетіне",479],["Қоғамға бейімделуіне",482]])),
        (492,499,dict(type="vid",mode="vid",video="broll/11472.mp4",ss=1.0,cx=0.36,title="Жай ғана еркелік<br>деп қарамаңыз")),
        (537,543,dict(type="vid",mode="vid",video="broll/5883.mp4",ss=2.0,cx=0.3,title="Жауапкершілік —<br>сізде")),
        (562,574,dict(type="chain",mode="side",title="Не істеу керек?",items=[["Байқау",563],["Мойындау",564],["Маманға бару",566],["Жағдайын реттеу",571]]))],
 "c6": [(581,588,dict(type="strike",title="Қойып кетеді",ts=583,cap="деп созбаңыздар!")),
        (605,613,dict(type="brain",title="",cap="5 жасқа дейін баланың миы<br>ең қарқынды дамиды")),
        (614,622,dict(type="vid",mode="vid",video="broll/32085.mp4",ss=1.0,cx=0.5,title="Кез келген формаға<br>келтіруге болады")),
        (623,633,dict(type="big",title="5 жастан кейін",cap="ми қатып қалады")),
        (639,641,dict(type="big",icon="warn",title="Психикасы<br>бұзылады"))],
}
for n in sys.argv[1:] or RANGES:
    order=[]
    for r in RANGES[n].split():
        lo,hi=map(int,r.split('-')); order+=list(range(lo,hi+1))
    sj=json.load(open(f'work/{n}/subs.json'))
    flat=[w for s in sj['subs'] for w in s['words']]
    assert len(flat)==len(order),(n,len(flat),len(order))
    T={i:flat[k][1] for k,i in enumerate(order)}; W={i:flat[k][0] for k,i in enumerate(order)}
    dur=sj['duration']
    def tn(i):  # время следующего слова после i
        k=order.index(i); return T[order[k+1]] if k+1<len(order) else dur
    # чанки
    words=[(W[i],T[i],tn(i)) for i in order if W[i].strip()]
    chunks=[];cur=[]
    for k,(w,s,nx) in enumerate(words):
        cur.append((w,s))
        nxt=words[k+1][1] if k+1<len(words) else dur
        if re.search(r'[.,!?:—»…]$',w) or len(cur)==3 or nxt-s>1.0 or k==len(words)-1:
            last=cur[-1]
            STOP={'немесе','және','ол','бұл','деп','мен','ғой','сол','егер','бірақ','болса','деген','кезде','бар','да','ма','өте','бір','сіз','оның','мысалы','жоқ','тұр','керек','дейді','деді','болып','жатыр','біз','сіздің','менде','барып','арнайы'}
            norm=lambda w: re.sub(r'[^\w-]','',w.lower())
            good=[x for x in cur if norm(x[0]) not in STOP and len(norm(x[0]))>4]
            big = last if last in good or not good else max(good,key=lambda x:len(x[0]))
            bi=cur.index(big)
            chunks.append({"t":cur[0][1],"small":cur[:bi],"after":cur[bi+1:],"big":[re.sub(r'[,.:…]+$','',big[0]),big[1]],"end":round(min(nxt,s+2.5)-0.02,2)})
            cur=[]
    ins=[]
    for a,b,d in INS[n]:
        d=dict(d); d["t0"]=round(T[a]-0.1,2); d["t1"]=round(max(T[a]+1.6,tn(b)+0.3),2)
        if "items" in d: d["items"]=[[x,round(T[i],2)] for x,i in d["items"]]
        if "ts" in d: d["ts"]=round(T[d["ts"]],2)
        ins.append(d)
    o=OPT.get(n,{})
    ov={"soft": o.get("soft",False), "hookOneLine": o.get("one_line",True), "duration":round(dur+4.0,2),"endAt":dur,"hook":{"big":HOOK[n][0],"small":HOOK[n][1],"end":o.get("hook_end",3.0)},"chunks":chunks,"inserts":ins}
    json.dump(ov,open(f'work/{n}/overlay.json','w'),ensure_ascii=False,indent=1)
    print(n,dur,len(chunks),'chunks',[(x['t0'],x['t1']) for x in ins])
