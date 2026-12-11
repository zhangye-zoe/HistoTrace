import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {compile,transition,VERSION} from './templates/conditional/graph_core.mjs';
const [input,out='data/conditional/generated'] = process.argv.slice(2);
if(!input)throw Error('Usage: node build_conditional.mjs <original CoT JSON> [output directory]');
const base=path.dirname(fileURLToPath(import.meta.url)),spec=JSON.parse(fs.readFileSync(path.join(base,'templates/conditional/graph_spec.json'),'utf8')),graphs=compile(spec);
const raw=fs.readFileSync(input),source=JSON.parse(raw);if(!Array.isArray(source))throw Error('Expected original CoT array');
fs.mkdirSync(out,{recursive:true});
const write=(name,x)=>fs.writeFileSync(path.join(out,name),JSON.stringify(x,null,2)+'\n',{flag:'wx'});
const count=(obj,key)=>obj[key]=(obj[key]||0)+1;
const valid=s=>s&&s.answer!==null&&s.answer!==undefined&&String(s.answer).trim()!==''&&String(s.answer)!=='NaN'&&s.annotation_status!=='not_reported';
const audit={version:VERSION,source_sha256:crypto.createHash('sha256').update(raw).digest('hex'),cases:source.length,source_steps:0,output_steps:0,source_valid_answers:0,on_path_valid_answers:0,off_path_valid_answers:0,added_missing_steps:0,skipped_missing_steps:0,normalized_question_steps:0,masked_next_steps:0,split_counts:{},organs:{},off_path_valid_examples:[]};
for(const [o,g] of Object.entries(graphs))audit.organs[o]={cases:0,routes:Object.fromEntries(g.routes.map(r=>[r.id,{cases:0,splits:{},known_gate_cases:0,steps:r.tasks.length}])),graph_nodes:Object.keys(g.nodes).length,unique_tasks:Object.keys(spec[o].tasks).length,source_valid_answers:0,on_path_valid_answers:0,off_path_valid_answers:0,added_missing_steps:0,skipped_missing_steps:0};
const seen=new Set();const result=source.map(r=>{
 if(seen.has(r.id))throw Error('Duplicate ID '+r.id);seen.add(r.id);const g=graphs[r.organ],a=audit.organs[r.organ];if(!g)throw Error('Unknown organ');a.cases++;count(audit.split_counts,r.split);
 const original=r['chain-of-thought'],byTask=new Map(original.map(s=>[s.task_id,s]));if(byTask.size!==original.length)throw Error('Duplicate task '+r.id);audit.source_steps+=original.length;const nv=original.filter(valid).length;audit.source_valid_answers+=nv;a.source_valid_answers+=nv;
 const visited=new Set(),steps=[],nodeIds=[];let id=g.start_node,known=true;
 while(id){const n=g.nodes[id],s=byTask.get(n.task_id);if(visited.has(n.task_id))throw Error('Repeated task');visited.add(n.task_id);nodeIds.push(id);
  if(s&&(s.scale!==n.scale||!n.question_aliases.includes(s.question)))throw Error('Source schema mismatch '+r.id+' '+n.task_id);
  const answer=s?.answer??'NaN',next=transition(g,id,answer),branch=new Set(Object.values(n.next)).size>1;
  if(branch&&!valid(s))known=false;
  const row={...(s||{annotation_status:'not_available_in_source_template'}),step:steps.length+1,scale:n.scale,task_id:n.task_id,question:n.question,answer,next_question:next?g.nodes[next].question:'',node_id:id,next_node_id:next,source_step:s?.step??null,answer_supervised:!!valid(s),next_question_supervised:!!next&&known};
  if(s&&s.question!==n.question){row.source_question=s.question;audit.normalized_question_steps++;}
  if(!s){a.added_missing_steps++;audit.added_missing_steps++;}
  if(valid(s)){a.on_path_valid_answers++;audit.on_path_valid_answers++;}
  if(next&&!row.next_question_supervised)audit.masked_next_steps++;
  steps.push(row);id=next;
 }
 const route=g.routes.find(p=>p.tasks.join(' ')===steps.map(s=>s.task_id).join(' '));if(!route||!route.node_sequences.some(seq=>seq.join(' ')===nodeIds.join(' ')))throw Error('Unrecognized path '+r.id);
 const stats=a.routes[route.id];stats.cases++;count(stats.splits,r.split);if(known)stats.known_gate_cases++;
 const auxiliary=original.filter(s=>!visited.has(s.task_id)&&valid(s)).map(s=>({...s,answer_supervised:true,reason:'source_answer_outside_selected_route; not a CoT edge'}));
 for(const s of auxiliary)audit.off_path_valid_examples.push({id:r.id,organ:r.organ,route:route.id,task_id:s.task_id,answer:s.answer});
 audit.off_path_valid_answers+=auxiliary.length;a.off_path_valid_answers+=auxiliary.length;const skipped=original.filter(s=>!visited.has(s.task_id)&&!valid(s)).length;audit.skipped_missing_steps+=skipped;a.skipped_missing_steps+=skipped;
 if(steps.filter(s=>s.answer_supervised).length+auxiliary.length!==nv)throw Error('Lost valid supervision '+r.id);
 audit.output_steps+=steps.length;
 return {...r,graph_version:VERSION,route_id:route.id,route_all_gates_report_known:known,'chain-of-thought':steps,auxiliary_attribute_supervision:auxiliary};
});
if(audit.source_valid_answers!==audit.on_path_valid_answers+audit.off_path_valid_answers)throw Error('Answer conservation failed');
if(audit.source_steps-audit.skipped_missing_steps-audit.off_path_valid_answers+audit.added_missing_steps!==audit.output_steps)throw Error('Step accounting failed');
write('spdr_2671_cot_qa_chain_conditional.json',result);write('graphs.json',graphs);write('validation.json',audit);
for(const split of ['train','val','test'])write(split+'.json',result.filter(r=>r.split===split));
console.log(JSON.stringify(audit,null,2));
