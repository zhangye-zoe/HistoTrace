import unittest
from route import load,build,validate

def obs(value): return {'value':value,'source':'visual','evidence':'Synthetic observation for software test only'}
class Tests(unittest.TestCase):
 def test_graphs(self):
  for o in ['Breast','Lung','Brain','Uterus','Esophagus']: self.assertGreater(validate(load(o))['paths'],1)
 def test_missing(self):
  r=build(load('Lung'),{}); self.assertTrue(r['path_provisional']); self.assertTrue(all(not s['next_question_supervision'] for s in r['cot'][1:])); self.assertIsNone(next(s for s in r['cot'] if s['node_id']=='histological_type')['answer'])
 def test_no_label_leakage(self):
  r=build(load('Lung'),{'histological_type':{'value':'Adenocarcinoma','source':'report','evidence':'Adenocarcinoma'}}); self.assertIsNone(next(s for s in r['cot'] if s['node_id']=='histological_type')['answer'])
 def test_branch(self):
  g=load('Lung'); a={'tumor_architecture':obs('Glandular'),'gland_formation':obs('Present'),'growth_pattern':obs('Acinar'),'histological_type':{'value':'Adenocarcinoma','source':'expert_review','evidence':'Synthetic reviewed morphology','support_nodes':['gland_formation','growth_pattern']}}; r=build(g,a); self.assertIn('adeno_pattern',[s['node_id'] for s in r['cot']]); a['tumor_architecture']=obs('Squamoid'); self.assertIn('keratinization',[s['node_id'] for s in build(g,a)['cot']])
if __name__=='__main__': unittest.main()
