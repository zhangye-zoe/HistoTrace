"""Evidence-first DAG traversal. No diagnosis-label backfilling."""
import json,argparse
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).parent

def load(organ): return json.loads((ROOT/'templates'/f'{organ.lower()}.json').read_text())
def paths(g):
 def walk(k,seen):
  if k in seen: raise ValueError('Cycle: '+k)
  if k==g['terminal']: return {(k,)}
  return {(k,)+p for v in set(g['nodes'][k]['transitions'].values()) for p in walk(v,seen|{k})}
 return walk(g['entry'],set())
def validate(g):
 n=g['nodes']; p=paths(g)
 assert set().union(*map(set,p))==set(n), 'Unreachable node'
 for k,x in n.items():
  assert x['answer'] is None
  assert all(t in n for t in x['transitions'].values())
  assert set(x['transitions'])<=set(x['permissible_answers'])|{'default','unknown'}
  assert k==g['terminal'] or 'default' in x['transitions'] or set(x['permissible_answers'])<=set(x['transitions'])
 for seq in p:
  assert seq.index('histological_type')>2
  assert not any(n[k]['stage']=='hypothesis' for k in seq[:3])
 return {'nodes':len(n),'paths':len(p),'min_length':min(map(len,p)),'max_length':max(map(len,p))}

def build(g,attrs):
 # attrs: node-specific keys preferred over attribute keys; each entry is a provenance object.
 n=g['nodes']; k=g['entry']; steps=[]; pending=[]; upstream_provisional=False
 while True:
  x=n[k]; raw=attrs.get(k,attrs.get(x['attribute'],{})); raw=raw if isinstance(raw,dict) else {}
  val=raw.get('value'); source=raw.get('source'); evidence=raw.get('evidence'); allowed=x['permissible_answers']; reason=None
  if any(s['task_id']==x['attribute'] for s in steps) and k not in attrs: val=None
  if k=='organ_context': val=g['organ']; source='metadata'
  elif k==g['terminal']:
   val={s['node_id']:s['answer'] for s in steps if s['answer'] is not None}; source='derived'
  elif val not in allowed or not evidence or source not in {'report','visual','expert_review','ancillary'}: val=None; reason='missing_or_unvalidated_evidence'
  elif x['source']=='report_only' and source not in {'report','ancillary','expert_review'}: val=None; reason='report_or_ancillary_required'
  elif x['source']=='evidence_review' and source not in {'expert_review','ancillary'}: val=None; reason='independent_evidence_review_required'
  elif x['stage']=='hypothesis':
   # Require at least two observed morphological findings; reviewer must explicitly reference visited evidence nodes.
   observed={s['node_id'] for s in steps if s['stage']=='morphology' and s['answer'] not in (None,'Indeterminate')}
   refs=set(raw.get('support_nodes',[]))
   if len(refs&observed)<2 or not refs<=observed: val=None; reason='insufficient_linked_morphology'
  t=x['transitions']; nxt=t.get(val if isinstance(val,str) else 'unknown',t.get('unknown' if val is None else 'default',t.get('default')))
  provisional=bool(len(set(t.values()))>1 and val in (None,'Indeterminate'))
  upstream_provisional=upstream_provisional or provisional
  if val is None: pending.append(k)
  steps.append({'step':len(steps)+1,'node_id':k,'task_id':x['attribute'],'stage':x['stage'],'question':x['question'],'scale':x['scale'],'visual_focus':x['visual_focus'],'answer':val,'source':source if val is not None else None,'evidence':evidence if val is not None else None,'evidence_char_span':raw.get('char_span') if val is not None else None,'status':'pending_evidence' if val is None else 'answered','reason':reason,'next_node':nxt,'next_step':len(steps)+2 if nxt else None,'next_scale':n[nxt]['scale'] if nxt else None,'next_question':n[nxt]['question'] if nxt else None,'routing_provisional':provisional,'path_provisional':upstream_provisional,'next_question_supervision':bool(nxt and not upstream_provisional and val not in (None,'Indeterminate'))})
  if not nxt: break
  k=nxt
 return {'organ':g['organ'],'cot':steps,'pending_nodes':pending,'path_provisional':upstream_provisional,'diagnosis_status':'provisional' if pending or upstream_provisional else 'evidence_linked_not_clinically_validated'}

def requests(g):
 return [{'node_id':k,'attribute':x['attribute'],'question':x['question'],'permissible_answers':x['permissible_answers'],'source':x['source']} for k,x in g['nodes'].items() if x['source'] not in {'metadata','derived','evidence_review'}]
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--organ'); p.add_argument('--attributes'); p.add_argument('--output'); p.add_argument('--requests',action='store_true'); a=p.parse_args()
 if a.organ:
  g=load(a.organ); result=requests(g) if a.requests else build(g,json.loads(Path(a.attributes).read_text())) if a.attributes else validate(g)
 else: result={p.stem:validate(json.loads(p.read_text())) for p in sorted((ROOT/'templates').glob('*.json'))}
 text=json.dumps(result,indent=2,ensure_ascii=False); print(text) if not a.output else Path(a.output).write_text(text+'\n')
