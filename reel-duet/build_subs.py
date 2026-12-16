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
chunks=[];cur=[]
def flush():
    global cur
    if cur: chunks.append(cur); cur=[]
for i,w in enumerate(words):
    if cur and (len(' '.join(x['w'] for x in cur+[w]))>16 or w['f'] or w['s']-cur[-1]['e']>0.35): flush()
    cur.append(w)
    if w['w'][-1] in '.,:?' : flush()
flush()
# fusionar bloques de 1 palabra corta con el siguiente si entra
out=[]
for i,c in enumerate(chunks):
    nxt=chunks[i+1][0]['s'] if i+1<len(chunks) else c[-1]['e']+0.4
    out.append({'s':c[0]['s'],'e':min(nxt,c[-1]['e']+0.5),'w':c})
open('work/subs.js','w').write('window.SUBS='+json.dumps(out,ensure_ascii=False)+';')
for c in out: print(f"{c['s']:6.2f} {c['e']:6.2f}  "+' '.join(x['w'] for x in c['w']))
