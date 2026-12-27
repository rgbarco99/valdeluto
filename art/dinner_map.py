"""dinner_map.py - The dining room with the dead man at the head of the table (act 3)."""
import shutil, sets, batch
A = batch.OUT; f0 = sets.R['comedor']
import inspect
keep = ['map/comedor.webp', 'map/comedor_y.png', 'map/comedor.json', 'bg/comedor.webp', 'bg/comedor_d.webp']
for k in keep: shutil.copy(A + k, '/tmp/' + k.replace('/', '_'))
fn = f0['fn'] if isinstance(f0, dict) and 'fn' in f0 else None; key = 'fn' if fn else [k for k, v in f0.items() if callable(v)][0]; fn = f0[key]
def with_him(m): r = fn(m); sets.anselmo_seated(0, 5.55, 0); return r
f0[key] = with_him; batch.job_map('comedor'); batch.job_bg('comedor')
for k in ('map/comedor.webp', 'bg/comedor.webp', 'bg/comedor_d.webp'): shutil.copy(A + k, A + k.replace('comedor', 'comedor1'))
for k in keep: shutil.copy('/tmp/' + k.replace('/', '_'), A + k)
print('OKD')
