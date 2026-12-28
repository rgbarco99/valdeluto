"""t_paths.py - Plays scripted nights to prove that every ending can be reached, then random ones to catch dead ends."""
import sys, json
from t import Run
import os
r = Run(quiet=True, port=int(os.environ.get('PORT', 8123)))
r.js("""()=>{ View.map=()=>true; View.scene=()=>{}; View.post=()=>{}; View.upload=()=>null; Sound.init=()=>{}; const G=Game; window.G=G;
 window.play=async(cfg)=>{ const log=[]; let ended=null; let miss=[];
  const pick=(list)=>{ for(const p of cfg.prefs){ const i=list.findIndex(o=>o.text&&o.text.includes(p)&&!(cfg.used&&cfg.used.has(p+o.go))); if(i>=0){ return i;} } if(cfg.random){ const a=list.map((o,i)=>i).filter(i=>list[i].aux!=='show'||Math.random()<.4); return a[Math.floor(Math.random()*a.length)]; } const b=list.findIndex(o=>o.aux==='bye'||/Dejar|Seguir buscando|Todavía no/.test(o.text)); return b>=0?b:0; };
  G.bot(pick,(k)=>{ended=k;}); G.setFaceStub&&0; G.S.seen={}; G.start(); const until=async(f,ms=9000)=>{const t=performance.now(); while(!f()){ if(performance.now()-t>ms) throw new Error('timeout '+cfg.name+' at '+log.slice(-4).join(' ')+' act '+G.S.act+' t '+G.S.t); await new Promise(r=>setTimeout(r,4));}};
  await until(()=>G.S.seen.inicio&&!G.busy); 
  for(const s of cfg.steps){ if(ended)break; await until(()=>!G.busy||ended); if(ended)break; await new Promise(r=>setTimeout(r,30)); await until(()=>!G.busy||ended); if(ended)break;
   if(s.startsWith('+')){ const [a,b]=s.slice(1).split('+'); if(!G.API.has(a)) miss.push('no '+a); if(!G.API.has(b)) miss.push('no '+b); if(G.API.has(a)&&G.API.has(b)&&!G.Notebook.combine(a,b)) miss.push('pair not ready '+a+'+'+b); continue; }
   if(s.startsWith('#')){ await G.enterRoom(s.slice(1),0,2); continue; }
   if(s.startsWith('!')){ const m=s.slice(1).split('='); if(m[0]==='rev'){ G.S.f['rev_'+m[1]]=true; continue; } if(m[0]==='ans'){ const h=[]; for(let k=0;k<3;k++) G.questions().flatMap(b=>b.list).forEach(q=>{ const z=G.Notebook.solve(q.id); if(k===2&&z!=='done') h.push(q.id+': '+z); }); if(m[1]) miss.push('questions '+h.join(', ')); await new Promise(r=>setTimeout(r,20)); await until(()=>!G.busy||ended); continue; } if(m[0]==='until'){ G.S.t=+m[1]; G.checkEvent(); await new Promise(r=>setTimeout(r,30)); await until(()=>!G.busy||ended); } continue; }
   if(s.startsWith('*')){ cfg.prefs=s.slice(1).split('|'); continue; }
   log.push(s); const aW=Object.entries(G.ROOMS).filter(([k,q])=>q.spots.some(z=>z[0]===s)), on=([k,q])=>{ const c=G.STORY.conds[k+'.s'+q.spots.findIndex(z=>z[0]===s)]; return !c||c(); }, w=aW.find(on)||aW[0]; if(w&&!cfg.random){ const i=w[1].spots.findIndex(z=>z[0]===s); if(G.S.room!==w[0]) await G.enterRoom(w[0],0,2); if(!G.spotOn(i)) miss.push('spot off '+s); }
   G.talk(s); await new Promise(r=>setTimeout(r,2)); await until(()=>!G.busy||ended); }
  await new Promise(r=>setTimeout(r,50)); await until(()=>!G.busy||ended); const S=G.S; return JSON.stringify({name:cfg.name,ended,act:S.act,t:S.t,clues:S.clues.length,deds:S.deds,dead:S.dead,trust:S.trust,miss,know:G.STORY.facts.filter(q=>q[3]()&&q[4].some(z=>z[0]())).length,f:Object.keys(S.f).filter(k=>/^q_/.test(k)).map(k=>k.slice(2)).concat(['cena_entera','r_reme'].filter(k=>S.f[k])),bulbs:S.bulbs,cl:S.clues,preso:S.f.preso}); }; }""")
PRO = ['p.anselmo_no', 'p.irene', 'p.lerma', 'p.celso', 'p.reme', 'p.tomas', 'p.eladio', 'p.anselmo_no']
C = {}
C['FAMILIA'] = dict(prefs=['Llamar a la puerta', 'Guardarlo', 'cartas', 'Esperar a estar sola', 'boca', 'zapatos', 'manos', 'Meter la mano', 'A nadie', 'Fingir', 'Abrir su maletín', 'Escóndete', 'El vaso', 'Tú no eres', 'Te has tocado', '¿Qué tenías', 'Vamos', 'Dársela', 'Pedirle a Tomás', 'No preguntar', 'Esa canción', 'zapatos de don Anselmo', 'Sentarme a su lado', 'Tiene que decirlo', 'Tengo que enseñarle', 'Póngase de pie', '¿Por qué lo hizo', 'No la suelte, madre', 'Lo ahogaron en el sótano', 'Remedios.', 'Alguien la engañó', 'Reme. Una madre'],
    steps=PRO + ['o.cuerpo', 'o.cuerpo', 'o.cuerpo', 'o.vaso', '!rev=o.estanteria', 'o.estanteria', 'o.banera', 'o.cubos', 'o.hatillo', 'o.caldera', 'o.camara', 'o.sobre', 'o.costurero', 'o.libromuertos', 'reme', 'candela', 'o.maleta', '!rev=o.mateo1', 'o.mateo1', '+lazo+nudo', '+montacargas+agua', '+labor+correa', '!ans', '!until=95',
        'lerma', 'candela', 'candela', 'candela', '+panuelo+tonico', 'o.mateo2', 'tomas:nueve', 'tomas', 'b.puerta', 'b.aranazos', 'b.marcas', 'b.lata', 'b.bancos', 'b.sube', '+cuerpos+lata', '+correa+cuerpos', '!ans', '!until=200', 'reme', 'reme', 'eladio', 'o.mateo3', 'o.compuerta', '!until=305'])
C['VERDAD'] = dict(C['FAMILIA'], steps=[s for s in C['FAMILIA']['steps'] if s != 'o.compuerta'])
C['AGUA'] = dict(C['FAMILIA'], prefs=['Suéltela'] + C['FAMILIA']['prefs'])
C['SILENCIO'] = dict(C['FAMILIA'], prefs=['Usted. Usted solo', 'El doctor Lerma.'] + C['FAMILIA']['prefs'])
C['MANO'] = dict(prefs=['Llamar a la puerta', 'Guardarlo', 'Sola.', 'Esperar a estar sola', 'A Candela', 'Darle la llave', 'Tirar', '¿Por qué lo hizo', 'Fue ella'], steps=PRO + ['o.cuerpo', '!until=95', '!until=200', '!until=305'])
C['OVEJA'] = dict(prefs=['Llamar a la puerta', 'Guardarlo', 'Sola.', 'Esperar a estar sola', 'A Irene', 'Ponerme', '¿Por qué lo hizo', 'Lo ha matado alguien', 'Lo ahogaron. Tiene', 'Irene.'], steps=PRO + ['!until=95', '!until=200', '!until=305'])
C['NATURAL'] = dict(prefs=['Llamar a la puerta', 'Abrirlo ahora', 'Con Irene', 'A Tomás', 'Correr', '¿Quién soltó', 'De lo que diga'], steps=PRO + ['!until=95', '!until=200', '!until=305'])
C['SILLA'] = dict(prefs=['Llamar a la puerta', 'Devolv', 'padre Celso', 'boca', 'zapatos', 'Buscar el libro', 'Enciérreme', 'Beberme'], steps=PRO + ['o.cuerpo', 'o.cuerpo', 'o.cuerpo', 'o.vaso', 'o.nota', 'lerma:lazo', 'lerma:tonico', 'lerma:foto', 'lerma:nota', '!until=95', 'lerma.cafe'])
C['SILLA2'] = dict(prefs=['Llamar a la puerta', 'Guardarlo', 'Sola.', 'Esperar a estar sola', 'A Tomás', '(No puedes', '¿Por qué lo hizo', 'Lo ha matado alguien', 'Lo ahogaron. Tiene', 'El doctor Lerma.'], steps=PRO + ['!until=95', '!until=200', '!until=305'])
# The seven portraits, the four strips and the questions
C['RETRATOS'] = dict(prefs=['Hacerle un retrato', 'cuando paró', 'Hábleme de Mateo', 'Llamar a la puerta', 'Guardarlo', 'Con Irene', 'Esperar a estar sola', 'Revelar los retratos', 'Probar la llave', 'A nadie', '¿Por qué lo hizo', '¿De quién es la silla', 'De lo que diga'], steps=PRO + ['o.bombillas', 'reme', 'lerma', 'eladio', 'celso', 'irene', 'tomas', 'candela', 'o.revelar', '!rev=o.calendario', 'o.calendario', 'o.costurero', 'o.misal', 'o.chimenea', 'o.despacho.puerta', 'o.anonimo', 'o.bombillas2', '!until=95', 'reme', 'reme', 'o.caja', 'o.parte', '+cena+parte', '!ans=1', '!until=200', '!until=305'], ends='NATURAL')
# A careful night: every question of the notebook can be settled in one go
C['DETECTIVE'] = dict(prefs=['Hacerle un retrato', 'Llamar a la puerta', 'Guardarlo', 'padre Celso', 'Empiece', 'Esperar a estar sola', 'boca', 'zapatos', 'manos', 'Meter la mano', 'Revelar los retratos', 'A nadie', 'Quién soltó', 'Fingir', 'Irme antes', 'Escóndete', 'Hábleme de Mateo', 'Quiere usted mucho', 'Vamos', '«Tú el primero', 'montacargas que sonó', '¿Qué hay entre', 'Eso que lleva', 'En el vestíbulo', 'zapatos de don Anselmo', 'Sentarme a su lado', 'No.', 'De lo que diga'], steps=PRO + ['o.cuerpo', 'o.cuerpo', 'o.cuerpo', 'o.vaso', 'o.nota', '!rev=o.estanteria', 'o.estanteria', 'o.banera', 'o.cubos', 'o.caldera', 'o.hatillo', '!ans', 'o.chimenea', 'eladio', 'reme', 'o.revelar', '!ans', '!rev=o.calendario', 'o.calendario', 'o.costurero', 'o.camara', 'o.despacho.puerta', 'o.libreta', 'o.testamento', '!ans', '!until=90',
    'lerma', 'o.escritura', 'o.capataz', '!rev=o.firmas', 'o.firmas', 'irene:firmas', 'celso', 'celso:correa', 'reme', 'o.parte', 'o.libromuertos', '+nueve+testamento', '+correa+nueve', '+labor+correa', '!ans', '!until=195', 'o.cajon', 'reme', 'reme', '!ans=1', '!until=300'], ends='NATURAL')
ok = True; want = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else list(C)
for n in want:
    if n not in C: continue
    try: o = json.loads(r.js(f"()=>play({json.dumps(dict(C[n], name=n))})")); good = o['ended'] == C[n].get('ends', n.replace('SILLA2', 'SILLA')); ok &= good; print('OK ' if good else 'BAD', n, '->', o['ended'], 'deds', o['deds'], 'dead', o['dead'], 'miss', o['miss'], 'facts', o['know'], o['f'], 'bulbs', o['bulbs'], 'clues', len(o['cl']), 'trust', o['trust'] if not good else '')
    except Exception as e: ok = False; print('EXC', n, str(e)[:400])
N = int(sys.argv[2]) if len(sys.argv) > 2 else 0; cnt = {}; know = []
import random
alln = r.js("()=>Object.keys(G.N).filter(k=>/^(o\\.[a-z0-9]+|reme|lerma|eladio|celso|irene|tomas|candela)$/.test(k))")
for i in range(N):
    a1 = random.sample(alln, 16); a2 = random.sample(alln, 14); a3 = random.sample(alln, 14); st = PRO[1:7] + ['p.anselmo'] + a1 + ['!until=95'] + a2 + ['!until=200'] + a3 + ['!until=305']
    try: o = json.loads(r.js(f"()=>play({json.dumps(dict(name='rnd%d' % i, prefs=[], random=True, steps=st))})")); cnt[o['ended']] = cnt.get(o['ended'], 0) + 1; know.append(o['know'])
    except Exception as e: ok = False; print('EXC rnd', i, str(e)[:400])
if N: print('random endings', cnt, 'facts known', sorted(know))
print('ALL OK' if ok else 'PROBLEMS', r.err[:3]); r.close()
