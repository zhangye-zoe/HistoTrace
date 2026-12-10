import {edgeKey,highlightEdges} from './graph_model.mjs';
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
function lines(s,max=31){let out=[],cur='';for(const w of String(s).split(/\s+/)){if(cur&&(cur+' '+w).length>max){out.push(cur);cur=''}cur+=(cur?' ':'')+w}if(cur)out.push(cur);return out}
const boxW=240,gap=250,step=boxW+gap,boxH=108;
export function graphSVG(g,{target=null,trace=[],current=null,focus=false,zoom=1}={}){
 const selected=target?highlightEdges(g,target):null,actual=new Set(trace.map(x=>edgeKey(x.node_id,x.answer))),visited=new Set(trace.map(x=>x.node_id));const active=(id,a)=>!selected||selected.has(edgeKey(id,a));
 const groups=g.groups.filter(b=>!focus||!selected||b.root_answers.some(a=>active(g.start_node,a)));
 const maxN=Math.max(...groups.map(b=>b.nodes.length)),rootX=24,firstX=490,terminalX=firstX+maxN*step+30,w=terminalX+290;
 const layout=[];let top=78;for(const b of groups){const bypass=[];for(const [i,id] of b.nodes.entries()){const n=g.nodes[id];if(n.role==='review')continue;for(const dest of new Set(Object.values(n.next_question))){const j=b.nodes.indexOf(dest);if(j>i+1)bypass.push([id,dest])}}
 const termCount=Object.keys(g.nodes[b.review_node].next_question).length,laneH=Math.max(300+bypass.length*72,termCount*102+70);layout.push({b,top,laneH,cy:top+Math.round(laneH/2),bypass});top+=laneH+30}
 const h=top+35,rootCy=Math.round((layout[0].cy+layout.at(-1).cy)/2),nodeMarkup=[],edgeMarkup=[],labelMarkup=[],positions={};
 const tx=(x,y,s,attr='')=>'<text x="'+x+'" y="'+y+'" '+attr+'>'+esc(s)+'</text>';
 function groupAnswers(n){const m=new Map;for(const a of n.answer_options){const d=n.next_question[a];if(!m.has(d))m.set(d,[]);m.get(d).push(a)}return [...m.entries()]}
 function box(id,x,y,width,height,head,body,kind,sub='',dim=false){
 const isCurrent=current===id,isVisited=visited.has(id),isTarget=id===target,fill=isCurrent?'#e3effd':isVisited?'#e7f5ed':kind==='terminal'?'#f9edf2':kind==='review'?'#edf0fa':kind==='conditional'?'#fff4df':'#f9fbfd',stroke=isCurrent?'#256394':isVisited?'#439371':isTarget?'#256394':kind==='terminal'?'#c6a0b2':kind==='conditional'?'#bb8b40':'#a8bfce';
 const b=lines(body,Math.floor(width/7.2));let st='<g class="graph-node" role="button" tabindex="0" data-node="'+esc(id)+'" aria-label="'+esc(head+' '+body)+'" opacity="'+(dim&&!isCurrent&&!isVisited ? .38 : 1)+'"><rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" rx="9" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+(isCurrent||isTarget?2.6:1.2)+'"'+(kind==='conditional'?' stroke-dasharray="5 3"':'')+'/>'+tx(x+12,y+19,head,'font-size="10" font-weight="700" fill="#60768b"');b.forEach((l,i)=>st+=tx(x+12,y+38+i*15,l,'font-size="12" font-weight="650" fill="#17334d"'));if(sub)st+=tx(x+12,y+height-9,sub,'font-size="10" fill="#60768b"');nodeMarkup.push(st+'</g>');if(!positions[id])positions[id]={x:x+width/2,y:y+height/2};
 }
 function edges(id,answers,d,path,lx,ly,max=31,anchor='middle',showLabel=true){
 const enabled=answers.some(a=>active(id,a)),traced=answers.some(a=>actual.has(edgeKey(id,a))),color=traced?'#24815f':selected&&enabled?'#20659a':'#99adbf',dim=selected&&!enabled;
 edgeMarkup.push('<path d="'+path+'" fill="none" stroke="'+color+'" stroke-width="'+(traced?3.4:selected&&enabled?2.6:1.3)+'" opacity="'+(dim ? .17 : 1)+'" marker-end="url(#'+(traced?'green':selected&&enabled?'blue':'gray')+')" />');
 if(!showLabel)return;
 let row=0;for(const a of answers){const on=active(id,a),tr=actual.has(edgeKey(id,a));for(const l of lines(a,max)){const y=ly+row*13;labelMarkup.push(tx(lx,y,l,'text-anchor="'+anchor+'" font-size="10.5" font-weight="'+(tr||selected&&on?700:500)+'" fill="'+(tr?'#237453':selected&&on?'#205f8f':'#526d82')+'" opacity="'+(selected&&!on ? .24 : 1)+'" paint-order="stroke" stroke="#fcfdff" stroke-width="3" stroke-linejoin="round"'));row++}}
 }
 box(g.start_node,rootX,rootCy-60,boxW,120,g.start_node+' · '+g.nodes[g.start_node].magnification,g.nodes[g.start_node].question,'observation','WSI entry · no diagnosis input');
 for(const {b,top,laneH,cy,bypass} of layout){const selectedLane=!selected||b.root_answers.some(a=>active(g.start_node,a));nodeMarkup.push('<rect x="460" y="'+top+'" width="'+(w-480)+'" height="'+laneH+'" rx="15" fill="'+(selectedLane?'#f7fafc':'#fafbfd')+'" stroke="#e0e8ef"/>');nodeMarkup.push(tx(480,top+23,b.label+' · '+b.id,'font-size="13" font-weight="700" fill="'+(selectedLane?'#256394':'#8093a3')+'"'));
 // Each root edge contains all exact answers leading to that entry.
 const rans=b.root_answers, rootTrack=310+(g.groups.indexOf(b)%5)*18;edges(g.start_node,rans,b.entry,'M '+(rootX+boxW)+' '+rootCy+' H '+rootTrack+' V '+cy+' H '+firstX,rootTrack+8,cy-16-rans.flatMap(a=>lines(a,24)).length*7,24,'start');
 const pos={};b.nodes.forEach((id,i)=>{pos[id]={x:firstX+i*step,y:cy-boxH/2}});
 for(const [i,id] of b.nodes.entries()){const n=g.nodes[id],p=pos[id],dim=selected&&!Object.keys(n.next_question).some(a=>active(id,a));box(id,p.x,p.y,boxW,boxH,id+' · '+n.magnification,n.question,n.role==='review'?'review':n.when?'conditional':'observation',n.when?'Conditional observation':n.role==='review'?'Evidence review':'H&E observation',dim);
 if(n.role==='review'){
 const entries=groupAnswers(n);entries.forEach(([d,answers],j)=>{const t=g.nodes[d],yy=top+36+j*102,x=terminalX,yyc=yy+42,track=x-48-(j%5)*12,dd=selected&&d!==target;edges(id,answers,d,'M '+(p.x+boxW)+' '+cy+' H '+track+' V '+yyc+' H '+x,x-14,yyc-8-answers.flatMap(a=>lines(a,29)).length*7,29,'end');box(d,x,yy,260,84,d,t.label,'terminal','Shared terminal ID',dd)})
 }else{
 for(const [d,answers] of groupAnswers(n)){const q=pos[d],j=b.nodes.indexOf(d);if(!q)throw Error('Non-lane edge '+d);if(j===i+1){const rows=answers.flatMap(a=>lines(a,34)).length;edges(id,answers,d,'M '+(p.x+boxW)+' '+cy+' H '+q.x,(p.x+boxW+q.x)/2,cy-9-rows*6.5,34)}else{const bi=bypass.findIndex(([a,z])=>a===id&&z===d),track=cy+boxH/2+43+bi*58,xx=p.x+boxW-26,dx=q.x+22;const rows=answers.flatMap(a=>lines(a,34)).length;edges(id,answers,d,'M '+xx+' '+(p.y+boxH)+' V '+track+' H '+dx+' V '+(q.y+boxH), (xx+dx)/2,track-9-rows*13,34)}}
 }}
 }
 // lane backgrounds first, then edges, nodes, labels: no lines are obscured by lane cards.
 const backgrounds=nodeMarkup.filter(s=>s.startsWith('<rect')),foreground=nodeMarkup.filter(s=>!s.startsWith('<rect'));
 const defs='<defs>'+[['gray','#99adbf'],['blue','#20659a'],['green','#24815f']].map(([k,c])=>'<marker id="'+k+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="'+c+'"/></marker>').join('')+'</defs>';
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+Math.round(w*zoom)+'" height="'+Math.round(h*zoom)+'" viewBox="0 0 '+w+' '+h+'" font-family="Arial, sans-serif" role="img" aria-label="'+esc(g.organ+' image-first answer-labelled decision graph')+'">'+defs+'<rect width="100%" height="100%" fill="#fcfdff"/>'+tx(24,25,g.organ+' · Unified answer-labelled decision graph','font-size="19" font-weight="700" fill="#17334d"')+tx(24,47,'One shared WSI entry · answer-labelled transitions · provisional morphology terminals (repeated terminal cards share the same ID)','font-size="12" fill="#60768b"')+backgrounds.join('')+edgeMarkup.join('')+foreground.join('')+labelMarkup.join('')+'</svg>';return {svg,w,h,positions}
}
