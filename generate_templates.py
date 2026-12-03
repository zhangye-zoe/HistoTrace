import json
from pathlib import Path
ROOT=Path(__file__).parent
P=['Present','Absent','Indeterminate']
S=['1','2','3']
GR=['1','2','3','4','Other','Indeterminate']
D=['Well differentiated','Moderately differentiated','Poorly differentiated','Other','Indeterminate']

def graph(organ):
 n={}
 def add(k,q,scale,answers,next_,stage='morphology',attr=None,focus=None,source='report_or_visual'):
  if isinstance(next_,str): next_={'default':next_}
  n[k]={'node_id':k,'attribute':attr or k,'question':q,'answer':None,'permissible_answers':answers,'scale':scale,'visual_focus':focus or q,'stage':stage,'source':source,'transitions':next_}
 def b(k,q,s,next_,**kw): add(k,q,s,P,next_,**kw)
 def a(k,q,s,ans,next_,**kw): add(k,q,s,ans,next_,**kw)
 def h(ans,next_): a('histological_type','What histological type is supported by the accumulated evidence?','multi-scale',ans,next_,stage='hypothesis',source='evidence_review')
 def tail(k,q,s,next_='diagnosis_synthesis'): b(k,q,s,next_,stage='characterization')
 def inv(k,q,s,next_): b(k,q,s,next_,stage='characterization')
 a('organ_context','What is the organ under assessment?','5x',[organ],'tumor_architecture',stage='orientation',source='metadata')
 if organ=='Breast':
  a('tumor_architecture','What predominant tumor architecture is observed?','5x',['Glandular','Discohesive','Duct-confined','Other','Mixed','Indeterminate'],{'Glandular':'gland_formation','Discohesive':'single_file','Duct-confined':'duct_confinement','default':'gland_formation','unknown':'gland_formation'})
  b('gland_formation','Is gland or tubule formation observed?','10x',{'Present':'stromal_invasion','default':'single_file','unknown':'single_file'})
  b('single_file','Is discohesive single-file infiltration observed?','20x','stromal_invasion')
  b('duct_confinement','Is atypical epithelial proliferation confined to ducts?','10x','stromal_invasion')
  b('stromal_invasion','Is stromal invasion demonstrated?','10x',{'Present':'nuclear_atypia','Absent':'dcis','default':'invasion_interface','unknown':'invasion_interface'})
  b('invasion_interface','Is the tumor–stroma interface sufficiently represented for invasion assessment?','20x','nuclear_atypia')
  b('nuclear_atypia','Is nuclear atypia observed?','20x','histological_type')
  b('dcis','Is ductal carcinoma in situ observed?','10x','histological_type')
  h(['Invasive ductal carcinoma','Invasive lobular carcinoma','Ductal carcinoma in situ','Other','Indeterminate'],{'Invasive ductal carcinoma':'associated_dcis','Invasive lobular carcinoma':'tubule_score','Ductal carcinoma in situ':'dcis_nuclear_grade','default':'ancillary_review','unknown':'ancillary_review'})
  b('associated_dcis','Is an associated in situ ductal component observed?','10x','tubule_score',attr='dcis',stage='characterization')
  a('dcis_nuclear_grade','What is the nuclear grade of the in situ component?','20x',S,'diagnosis_synthesis',stage='characterization')
  for k,q,s,nxt in [('tubule_score','What is the tubule formation score?','10x','nuclear_score'),('nuclear_score','What is the nuclear pleomorphism score?','20x','mitotic_score'),('mitotic_score','What is the mitotic score?','40x','histological_grade')]: a(k,q,s,S,nxt,stage='characterization')
  a('histological_grade','What Nottingham grade is supported?','multi-scale',S,'lymphovascular_invasion',stage='characterization',source='evidence_review')
  tail('lymphovascular_invasion','Is lymphovascular invasion observed?','20x')
 elif organ in ['Lung','Esophagus']:
  a('tumor_architecture','What predominant tumor morphology is observed?','5x',['Glandular','Squamoid','Solid','Mixed','Other','Indeterminate'],{'Glandular':'gland_formation','Squamoid':'keratinization','default':'ambiguous_glands','unknown':'ambiguous_glands'})
  b('gland_formation','Is definite gland formation observed?','10x',{'Present':'growth_pattern' if organ=='Lung' else 'barrett_mucosa','default':'mucin','unknown':'mucin'})
  b('mucin','Is tumor-associated mucin observed?','20x',{'Present':'nuclear_atypia','default':'ambiguous_keratin','unknown':'ambiguous_keratin'})
  b('keratinization','Is keratinization observed?','20x',{'Present':'keratin_pearl','default':'intercellular_bridges','unknown':'intercellular_bridges'})
  b('keratin_pearl','Are keratin pearls observed?','10x','histological_type')
  b('intercellular_bridges','Are intercellular bridges observed?','40x',{'Present':'histological_type','default':'ambiguous_glands','unknown':'ambiguous_glands'})
  b('ambiguous_glands','Is gland formation observed on additional review?','20x','ambiguous_keratin',attr='gland_formation')
  b('ambiguous_keratin','Is keratinization observed on additional review?','20x','ambiguous_bridges',attr='keratinization')
  b('ambiguous_bridges','Are intercellular bridges observed on additional review?','40x','nuclear_atypia',attr='intercellular_bridges')
  b('nuclear_atypia','Is nuclear atypia observed?','40x','histological_type')
  if organ=='Lung':
   a('growth_pattern','What growth pattern is observed?','10x',['Lepidic','Acinar','Papillary','Micropapillary','Solid','Mixed','Other','Indeterminate'],'histological_type')
   h(['Adenocarcinoma','Squamous cell carcinoma','Other','Indeterminate'],{'Adenocarcinoma':'adeno_pattern','Squamous cell carcinoma':'differentiation','default':'ancillary_review','unknown':'ancillary_review'})
   b('adeno_pattern','Are high-grade architectural patterns (solid, micropapillary or complex glandular) observed?','10x','necrosis',attr='high_grade_growth_pattern',stage='characterization')
   b('necrosis','Is tumor necrosis observed?','10x','differentiation',stage='characterization')
   a('differentiation','What differentiation is documented or supported where applicable?','multi-scale',D,'mitotic_activity',stage='characterization')
   b('mitotic_activity','Is increased mitotic activity observed?','40x','pleural_invasion',stage='characterization')
   inv('pleural_invasion','Is pleural invasion demonstrated?','10x','vascular_invasion'); tail('vascular_invasion','Is vascular invasion demonstrated?','20x')
  else:
   b('barrett_mucosa','Is Barrett-associated mucosa observed?','10x','histological_type')
   h(['Adenocarcinoma','Squamous cell carcinoma','Other','Indeterminate'],{'Adenocarcinoma':'adeno_barrett','Squamous cell carcinoma':'differentiation','default':'ancillary_review','unknown':'ancillary_review'})
   b('adeno_barrett','Is dysplasia in adjacent Barrett-associated mucosa observed?','20x','differentiation',attr='barrett_dysplasia',stage='characterization')
   a('differentiation','What degree of differentiation is supported?','multi-scale',D,'invasion_layer',stage='characterization')
   a('invasion_layer','What deepest represented invasion layer is demonstrated?','5x',['Mucosa','Submucosa','Muscularis propria','Adventitia','Other','Indeterminate'],'lymphovascular_invasion',stage='characterization')
   inv('lymphovascular_invasion','Is lymphovascular invasion demonstrated?','20x','perineural_invasion'); tail('perineural_invasion','Is perineural invasion demonstrated?','20x')
 elif organ=='Brain':
  a('tumor_architecture','What predominant glial morphology is observed?','5x',['Diffuse infiltrative','Circumscribed','Oligodendroglial-like','Other','Mixed','Indeterminate'],{'Oligodendroglial-like':'round_nuclei','Diffuse infiltrative':'hypercellularity','default':'infiltrative_pattern','unknown':'infiltrative_pattern'})
  b('round_nuclei','Are round uniform nuclei with oligodendroglial-like morphology observed?','20x','branching_capillaries')
  b('branching_capillaries','Is delicate branching vasculature observed?','10x','hypercellularity')
  b('infiltrative_pattern','Is diffuse infiltration of brain parenchyma observed?','10x','hypercellularity')
  b('hypercellularity','Is increased cellularity observed?','10x','nuclear_atypia')
  b('nuclear_atypia','Is nuclear atypia observed?','20x','necrosis')
  b('necrosis','Is tumor necrosis observed?','10x',{'Present':'pseudopalisading','default':'microvascular_proliferation','unknown':'microvascular_proliferation'})
  b('pseudopalisading','Is pseudopalisading around necrosis observed?','20x','microvascular_proliferation')
  b('microvascular_proliferation','Is microvascular proliferation observed?','20x','mitotic_activity')
  b('mitotic_activity','Is increased mitotic activity observed?','40x','histological_type')
  h(['Astrocytic morphology','Oligodendroglial morphology','High-grade diffuse glioma morphology','Other','Indeterminate'],{'default':'ancillary_review'})
  n['histological_type']['attribute']='morphological_hypothesis'
  n['histological_type']['question']='What glial morphological hypothesis is supported by the accumulated evidence?'
  a('who_grade','What WHO grade is explicitly documented with appropriate integrated evidence?','multi-scale',GR,'diagnosis_synthesis',stage='characterization',source='report_only')
 elif organ=='Uterus':
  a('tumor_architecture','What predominant tumor architecture is observed?','5x',['Glandular','Papillary','Biphasic','Solid','Mixed','Other','Indeterminate'],{'Glandular':'glandular_growth','Papillary':'papillary_architecture','Biphasic':'sarcomatous_component','default':'ambiguous_glands','unknown':'ambiguous_glands'})
  b('glandular_growth','Is glandular growth observed?','10x','solid_fraction')
  a('solid_fraction','What fraction of nonsquamous solid growth is observed?','10x',['≤5%','6–50%','>50%','Indeterminate'],'nuclear_atypia')
  b('papillary_architecture','Is papillary architecture observed?','10x','nuclear_atypia')
  b('sarcomatous_component','Is a malignant mesenchymal component observed?','10x',{'Present':'heterologous_elements','default':'nuclear_atypia','unknown':'nuclear_atypia'})
  b('heterologous_elements','Are heterologous mesenchymal elements observed?','20x','nuclear_atypia')
  b('ambiguous_glands','Is glandular growth observed on further review?','10x','ambiguous_sarcoma',attr='glandular_growth')
  b('ambiguous_sarcoma','Is a malignant mesenchymal component observed on further review?','20x','nuclear_atypia',attr='sarcomatous_component')
  b('nuclear_atypia','Is nuclear atypia observed?','20x','mitotic_activity')
  b('mitotic_activity','Is increased mitotic activity observed?','40x','histological_type')
  h(['Endometrioid carcinoma','Serous carcinoma','Carcinosarcoma','Other','Indeterminate'],{'Endometrioid carcinoma':'figo_grade','Serous carcinoma':'myometrial_invasion','Carcinosarcoma':'sarcoma_review','default':'ancillary_review','unknown':'ancillary_review'})
  a('figo_grade','What histologic FIGO grade is supported for endometrioid carcinoma?','multi-scale',S,'myometrial_invasion',stage='characterization',source='evidence_review')
  b('sarcoma_review','Are distinct malignant epithelial and mesenchymal components represented?','10x','myometrial_invasion',attr='biphasic_malignant_components',stage='characterization')
  inv('myometrial_invasion','Is myometrial invasion demonstrated?','10x','lymphovascular_invasion'); tail('lymphovascular_invasion','Is lymphovascular invasion demonstrated?','20x')
 nxt={'Breast':'lymphovascular_invasion','Lung':'pleural_invasion','Brain':'who_grade','Uterus':'myometrial_invasion','Esophagus':'invasion_layer'}[organ]
 a('ancillary_review','Is additional pathology review or ancillary evidence needed or available?','multi-scale',['Required','Available','Not required','Indeterminate'],nxt,stage='review',source='evidence_review')
 a('diagnosis_synthesis','What diagnosis summary is supported by the collected evidence?','multi-scale',[],{},stage='synthesis',source='derived')
 for node in n.values(): node['next_question']={k:n[v]['question'] for k,v in node['transitions'].items()}
 return {'schema_version':'3.0','organ':organ,'entry':'organ_context','terminal':'diagnosis_synthesis','nodes':n,'status':'research_template_not_clinically_validated'}
if __name__=='__main__':
 for organ in ['Breast','Lung','Brain','Uterus','Esophagus']:
  (ROOT/'templates'/f'{organ.lower()}.json').write_text(json.dumps(graph(organ),indent=2,ensure_ascii=False)+'\n')
