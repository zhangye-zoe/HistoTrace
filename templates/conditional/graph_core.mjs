// Compile condition-labelled route specifications into a suffix-shared DAG.
export const VERSION = "pathscan-conditional-1.0";
export const FALLBACK = "__UNSEEN_ANSWER__";
const matches = (cond,answer)=>!cond||(Array.isArray(cond)?cond.includes(answer):!cond.not.includes(answer));
export function compile(spec) {
  const graphs = {};
  for (const [organ, {tasks, routes}] of Object.entries(spec)) {
    const nodes = {}, memo = new Map(); let serial = 0;
    for (const r of routes) {
      if (new Set(r.tasks).size !== r.tasks.length || r.tasks.at(-1) !== 'diagnosis_synthesis') throw Error('Invalid route '+organ+r.id);
      for (const t of Object.keys(r.conditions)) if (!r.tasks.includes(t)) throw Error('Unvisited condition '+t);
      const ranks = r.tasks.map(t => tasks[t].scale === 'multi-scale' ? 100 : parseInt(tasks[t].scale));
      if (ranks.some((v,i)=>i&&v<ranks[i-1])) throw Error('Scale decreases '+organ+r.id);
    }
    function build(rs, index) {
      const t = rs[0].tasks[index];
      if (!t || rs.some(r=>r.tasks[index]!==t)) throw Error('Ambiguous transition '+organ+' '+rs.map(r=>r.id));
      const meta=tasks[t], terminal=t==='diagnosis_synthesis', next={};
      if (!terminal) for (const a of [...meta.answers,FALLBACK]) {
        const allowed=rs.filter(r=>matches(r.conditions[t],a));
        if (!allowed.length) throw Error('Uncovered answer '+organ+' '+t+' '+a);
        next[a]=build(allowed,index+1);
      }
      const signature=JSON.stringify([t,next]);
      if (memo.has(signature)) return memo.get(signature);
      const id=organ.toLowerCase()+'_'+t+'_'+(++serial);
      nodes[id]={node_id:id,task_id:t,scale:meta.scale,question:meta.question,question_aliases:meta.questions,answer_options:meta.answers,next,terminal};
      memo.set(signature,id);return id;
    }
    const start_node=build(routes,0);
    const paths=new Map();
    function enumerate(id,seq,ids) {
      if (ids.includes(id)) throw Error('Cycle');const n=nodes[id],s=[...seq,n.task_id],ns=[...ids,id];
      if (n.terminal) {const k=s.join(' '); if(!paths.has(k))paths.set(k,[]);paths.get(k).push(ns);return;}
      for (const dest of new Set(Object.values(n.next))) enumerate(dest,s,ns);
    }
    enumerate(start_node,[],[]);
    if(paths.size!==routes.length)throw Error('Unexpected path count '+organ);
    const compiledRoutes=routes.map(r=>{const sequences=paths.get(r.tasks.join(' '));if(!sequences)throw Error('Unreachable '+organ+r.id);return {...r,node_sequences:sequences};});
    graphs[organ]={version:VERSION,organ,start_node,nodes,routes:compiledRoutes};
  }
  return graphs;
}
export function transition(graph,nodeId,answer) {
  const n=graph.nodes[nodeId];if(n.terminal)return null;
  return n.next[Object.hasOwn(n.next,String(answer))?String(answer):FALLBACK];
}
