import json,subprocess,textwrap
from pathlib import Path
from route import ROOT
COLORS={'orientation':'#E2E8F0','morphology':'#DDEFE9','hypothesis':'#FCE3AC','characterization':'#DFE9FA','review':'#F8D8DA','synthesis':'#DDE2EF'}
def quote(s): return json.dumps(s,ensure_ascii=False)
for p in sorted((ROOT/'templates').glob('*.json')):
 g=json.loads(p.read_text()); lines=['digraph G {','graph [rankdir=TB, bgcolor="white", pad=0.35, nodesep=0.34, ranksep=0.55, fontname="DejaVu Sans", fontsize=20, labelloc=t, label='+quote(g['organ']+' | Evidence-first diagnostic question graph')+'];','node [shape=box, style="rounded,filled", color="#64748B", fontname="DejaVu Sans", fontsize=11, margin="0.15,0.09"];','edge [color="#64748B", fontname="DejaVu Sans", fontsize=9, arrowsize=0.7];']
 for k,x in g['nodes'].items():
  label='\n'.join(textwrap.wrap(x['question'],34))+'\n['+x['scale']+']'; lines.append(f'{k} [label={quote(label)}, fillcolor="{COLORS[x["stage"]]}"];')
 for k,x in g['nodes'].items():
  by={}
  for a,v in x['transitions'].items(): by.setdefault(v,[]).append(a)
  for v,aa in by.items():
   label='' if aa==['default'] else ' / '.join(aa); lines.append(f'{k} -> {v} [label={quote(label)}];')
 lines.append('}'); out=ROOT/'figures'/p.stem; out.with_suffix('.dot').write_text('\n'.join(lines))
 for ext in ['png','svg']: subprocess.run(['dot',f'-T{ext}',str(out.with_suffix('.dot')),'-o',str(out.with_suffix('.'+ext))],check=True)
