# Genera work/subs.js: subtítulos en bloques cortos a partir de work/words.json (Whisper)
import json
W=[]
for s in json.load(open('work/words.json')):
    for j,w in enumerate(s['words']): w['first']=(j==0); W.append(w)
fix={'Antropic':'Anthropic','trabajas':'trabaja','pones':'ponés','Avísame':'Avisame','venda.':'venta.',
     'onboard.':'onboarding.','Puedes':'Puede','vendés.':'vendés.'}
byTime={7.88:'Lee',24.38:'hacés',42.56:'y',62.7:'Un',62.76:'agente',74.7:'qué',17.28:'Uno:',21.62:'Dos:',25.94:'Tres:'}
words=[]
for w in W:
    t=w['w'].strip(); t=byTime.get(round(w['s'],2),fix.get(t,t))
    words.append({'w':t,'s':round(w['s'],2),'e':round(w['e'],2),'f':w['first']})
# 1) frases: se corta en puntuación o pausas > 0,35 s
phrases=[];cur=[]
for w in words:
    if cur and w['s']-cur[-1]['e']>0.35: phrases.append(cur); cur=[]
    cur.append(w)
    if w['w'][-1] in '.,:?': phrases.append(cur); cur=[]
if cur: phrases.append(cur)
# 2) cada frase en bloques parejos de hasta MAX caracteres
MAX=22
L=lambda ws: len(' '.join(x['w'] for x in ws))
chunks=[]
for p in phrases:
    n=1
    while True:
        # partir p en n bloques lo más parejos posible (por caracteres)
        tot=L(p); parts=[];c=[]
        for w in p:
            if c and L(c+[w])>tot/n+4 and len(parts)<n-1: parts.append(c); c=[]
            c.append(w)
        parts.append(c)
        if all(L(x)<=MAX for x in parts) or n>6: break
        n+=1
    chunks+=parts
# fusionar bloques de 1 palabra corta con el siguiente si entra
out=[]
for i,c in enumerate(chunks):
    nxt=chunks[i+1][0]['s'] if i+1<len(chunks) else c[-1]['e']+0.4
    out.append({'s':c[0]['s'],'e':min(nxt,c[-1]['e']+0.5),'w':c})
open('work/subs.js','w').write('window.SUBS='+json.dumps(out,ensure_ascii=False)+';')
for c in out: print(f"{c['s']:6.2f} {c['e']:6.2f}  "+' '.join(x['w'] for x in c['w']))
