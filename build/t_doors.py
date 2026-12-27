"""t_doors.py - Walks into every door of the house, off-centre on both sides, with real key presses."""
import sys
from t import Run
r = Run(quiet=True, port=8790); pg = r.pg; pg.wait_for_timeout(800)
r.js("(()=>{Game.bot(()=>0,()=>{});Game.start();})()"); pg.wait_for_timeout(1500)
for i in range(150):
    if not r.js("Game.busy") and r.js("!!Game.S.seen.inicio"): break
    pg.wait_for_timeout(100)
r.js("Game.bot(null,null)"); r.js("void(Game.fast=false)")
r.js("(()=>{const S=Game.S;S.act=1;S.t=1;S.f._met=7;S.seen['p.anselmo']=1;S.f.despacho_abierto=true;['ev.junta','ev.crecida','ev.asamblea'].forEach(k=>S.seen[k]=1);View.map=()=>true;View.scene=()=>{};View.post=()=>{};})()")
E = r.js("Object.entries(Game.ROOMS).flatMap(([k,o])=>o.under?[]:o.exits.map((e,i)=>[k,i,e[0],e[1],e[2],e[5]]))"); K = dict(n='ArrowUp', s='ArrowDown', w='ArrowLeft', e='ArrowRight'); bad = 0
for k, i, x, y, to, sd in E:
    for off in (-.6, .6):
        px, py = {'n': (x + off, y - .9), 's': (x + off, y + .9), 'w': (x + .9, y + off), 'e': (x - .9, y + off)}[sd]
        r.js(f"void Game.enterRoom('{k}',{px},{py})"); 
        for _ in range(40):
            pg.wait_for_timeout(50)
            if r.js(f"Game.S.room=='{k}'"): break
        pg.wait_for_timeout(450); at = r.js("[+Game.S.x.toFixed(2),+Game.S.y.toFixed(2)]"); pg.keyboard.down(K[sd]); ok = False
        for _ in range(34):
            pg.wait_for_timeout(60)
            if r.js("Game.S.room") != k: ok = True; break
        pg.keyboard.up(K[sd]); got = r.js("Game.S.room"); pg.wait_for_timeout(250)
        if got != to: bad += 1; print('FAIL', k, '->', to, 'side', sd, 'offset', off, 'from', at, 'now', got, r.js("[+Game.S.x.toFixed(2),+Game.S.y.toFixed(2)]"))
print('doors', len(E), 'failures', bad, r.err); r.close()
