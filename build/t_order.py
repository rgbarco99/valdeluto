"""t_order.py - Plays random nights and listens to every line: Vera never says, asks or writes something before she can know it."""
import sys, json, random, os
from t import Run
r = Run(quiet=True, port=int(os.environ.get('PORT', 8131)))
r.js(r"""()=>{ View.map=()=>true; View.scene=()=>{}; View.post=()=>{}; View.upload=()=>null; Sound.init=()=>{}; const G=Game, A=G.API, has=A.has, F=A.F; window.G=G;
 // [what is said, when she can say it]
 const R=[
  [/montacargas/i, ()=>has('montacargas')||F('lift')||F('hora_celso')||G.S.seen['o.lift.cocina']||G.S.seen['celso.vio']],
  [/cloral/i, ()=>has('cloral')||has('panuelo')||F('k_sedado')],
  [/Juli[aá]n|Roca\b/, ()=>has('capataz')||F('k_julian')],
  [/Blanca/, ()=>F('sabe_mellizos')||has('nueve')||F('iniciales')],
  [/Mateo/, ()=>F('sabe_mellizos')||has('nueve')||has('foto')],
  [/actriz|Montes/i, ()=>F('programa_teatro')||has('recibo')||F('candela_media')||F('k_actriz')||G.S.seen['o.cajon']],
  [/bañera/i, ()=>F('vio_banera')||has('reloj')||F('k_reme')||F('k_como')],
  [/22:41|once menos veinte/i, ()=>has('reloj')||F('irene_subio')],
  [/candado/i, ()=>F('carta_quemada')||F('k_cadena')||has('cadena')||G.S.seen['b.puerta']||G.S.seen['cr.eladio']],
  [/cadena/i, ()=>F('k_cadena')||has('cadena')||G.S.seen['o.cuerpo.manos']||G.S.seen['cr.eladio']],
  [/cabra/i, ()=>F('reme_marca')||F('mateo1')||F('media_luna')||G.S.seen['o.mateo1']],
  [/la presa.*(llam|agua)|llam\w+ a la presa/i, ()=>F('sabe_llamada')||has('tira')||F('k_orden')],
  [/trescientas doce|312/i, ()=>has('libreta')||has('escritura')],
  [/camisa/i, ()=>has('neg_lerma')||F('camisa_quemada')||F('celso_vio')],
  [/\bpipa\b/i, ()=>has('capataz')||F('pipa')||has('anillo')||G.S.seen['o.pagina']||G.S.seen['o.despacho.puerta']||F('irene_recuerdo')],
  [/hermano/i, ()=>F('k_yo')],
  [/no llevaba reloj|su reloj se paró/i, ()=>has('reloj')],
  [/retrato \(1 bombilla\)/i, ()=>G.S.act>=1],
  [/Lo ahogó usted|usted lo ahogó/i, ()=>has('agua')||F('k_reme')||F('knows_calzo')],
  [/los encerraron|encerrados/i, ()=>F('k_encierro')||F('carta_quemada')||F('la_oimos')||F('has_brasa')],
  [/llamó.*sargento|Fuentes/i, ()=>true],
 ];
 const mBad={}, SEE=new Set(['o.pagina','o.maleta','o.chimenea','o.capataz','o.cubos','o.cajon','lerma.nueve']);   // there she is looking at the very thing she names
 G.onSay((kind,who,text)=>{ if(who!=='vera') return; const t=text.replace(/\*/g,''); R.forEach(([re,ok])=>{ if(re.test(t)&&!ok()&&!SEE.has(Object.keys(G.S.seen).slice(-1)[0])) { const k='LINE '+t.slice(0,110); mBad[k]=mBad[k]||Object.keys(G.S.seen).slice(-1)[0]; } }); });
 const heed=(list)=>list.forEach(o=>{ const t=(o.text||'').replace(/\*/g,''); R.forEach(([re,ok])=>{ if(re.test(t)&&!ok()) mBad['MENU '+t.slice(0,110)]=1; }); if(o.aux==='photo'&&G.S.act<1) mBad['PHOTO before midnight']=1; });
 // What each clue needs to have been lived through
 const SRC={ recuerdo:['o.mateo3.si','lerma.cafe','jun.bodega'], lamina:['o.lamina'], brasa:['o.chimenea'], cadena:['b.puerta'], cuerpos:['b.bancos'], cinta:['o.caja.bien'], panuelo:['lerma.finge'], anillo:['b.sacristia'] };
 const audit=()=>{ const S=G.S; Object.entries(SRC).forEach(([k,l])=>{ if(has(k)&&!l.some(n=>S.seen[n])) mBad['CLUE '+k+' without its scene']=1; }); if(S.act===0){ if(S.bulbs!==12) mBad['BULB spent in act 0']=1; if(S.clues.some(k=>/^neg_/.test(k))) mBad['NEGATIVE in act 0']=1; if(G.questions().some(b=>b.list.length)) mBad['QUESTION in act 0']=1; }
  S.clues.filter(k=>/^neg_/.test(k)).forEach(k=>{ if(!S.f['ret_'+k.slice(4)]) mBad['NEGATIVE '+k+' without a portrait']=1; });
  // An answer that nobody could have in mind yet
  const opt=(id,k)=>{ const q=G.questions().flatMap(b=>b.list).find(q=>q.id===id); return q&&!q.bDone&&q.opts.some(o=>o[0]===k); };
  if(opt('donde','banera')&&!S.seen['o.banera']) mBad['ANSWER bath without seeing it']=1; if(opt('hora','2241')&&!has('reloj')) mBad['ANSWER 22:41 without the watch']=1; if(opt('puerta','lift')&&!has('montacargas')) mBad['ANSWER lift unseen']=1; if(opt('butaca','cap')&&!has('capataz')) mBad['ANSWER Roca unseen']=1; if(opt('blanca','vera')&&!(A.knows('tejido')||has('recuerdo')||F('foto_entera'))) mBad['ANSWER me']=1; if(opt('zapatos','reme')&&!has('nudo')) mBad['ANSWER shoes']=1; };
 const nights=[];
 window.night=async(cfg)=>{ let ended=null; const first={}; G.bot((list)=>{ heed(list); const a=list.map((o,i)=>i).filter(i=>list[i].aux!=='show'||Math.random()<.5).filter(i=>list[i].aux!=='bye'||Math.random()<.35); const b=a.length?a:list.map((o,i)=>i); return b[Math.floor(Math.random()*b.length)]; },(k)=>{ended=k;});
  G.S.seen={}; G.start(); const until=async(f,ms=9000)=>{ const t=performance.now(); while(!f()){ if(performance.now()-t>ms) throw new Error('timeout at act '+G.S.act+' t '+G.S.t+' '+Object.keys(G.S.seen).slice(-3)); await new Promise(q=>setTimeout(q,3)); } };
  await until(()=>G.S.seen.inicio&&!G.busy); audit();
  const idle=async()=>{ await new Promise(q=>setTimeout(q,12)); await until(()=>!G.busy||ended); await new Promise(q=>setTimeout(q,12)); await until(()=>!G.busy||ended); };
  for(const s of cfg.steps){ if(ended) break; await idle(); if(ended) break; if(s[0]==='!'){ G.S.t=Math.max(G.S.t,+s.slice(1)); G.checkEvent(); await idle(); audit(); continue; }
   const w=Object.entries(G.ROOMS).filter(([k,q])=>q.spots.some(z=>z[0]===s)); if(w.length){ const on=w.find(([k,q])=>{ const i=q.spots.findIndex(z=>z[0]===s), c=G.STORY.conds[k+'.s'+i]; return !c||c(); }); if(!on||(G.S.f.camara_quitada&&on[1].spots.find(z=>z[0]===s)[5])) continue; if(G.S.act<2&&on[1].under) continue; }
   else if(G.API.vive(s)===false) continue; const act=G.S.act, id=act===0?'p.'+s:s; if(!G.N[id]) continue; if(/^b\./.test(s)&&!G.S.f.buceo) continue; G.talk(id); await idle(); audit();
   if(cfg.think&&G.S.act>=1){ const a=G.S.clues; for(let k=0;k<3&&a.length>1;k++) G.Notebook.combine(a[Math.floor(Math.random()*a.length)],a[Math.floor(Math.random()*a.length)]); G.questions().flatMap(b=>b.list).forEach(q=>{ if(!q.bDone&&G.Notebook.solve(q.id)==='ok') first[q.id]=Math.round(G.S.t); }); await idle(); audit(); } }
  return JSON.stringify({ended,first,act:G.S.act}); };
 window.bad=()=>JSON.stringify(mBad); }""")
aSpots = r.js("()=>[...new Set(Object.values(G.ROOMS).flatMap(q=>q.spots.map(s=>s[0])).filter(s=>s[0]!=='$'))]"); aWho = 'reme lerma eladio celso irene tomas candela'.split()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1); cnt = {}; first = {}; bExc = False
for i in range(N):
    pool = aSpots + aWho * 3; q = lambda n: random.sample(pool, n)
    st = random.sample(aWho, 7) + q(5) + ['anselmo'] + q(30) + ['!91'] + q(30) + ['!196'] + q(26) + ['!301']
    try: o = json.loads(r.js(f"()=>night({json.dumps(dict(steps=st, think=i % 2 == 0))})")); cnt[o['ended']] = cnt.get(o['ended'], 0) + 1; [first.setdefault(k, []).append(v) for k, v in o['first'].items()]
    except Exception as e: bExc = True; print('EXC', i, str(e)[:300])
mBad = json.loads(r.js('()=>bad()')); print('endings', cnt); print('minute at which each question was first settled:', {k: (min(v), sorted(v)[len(v) // 2], len(v)) for k, v in sorted(first.items())})
for k, v in mBad.items(): print('EARLY', k, '|', v)
print('ORDER OK' if not mBad and not bExc and not r.err else 'PROBLEMS', r.err[:3]); r.close()
