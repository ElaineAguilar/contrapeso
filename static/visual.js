/* Gráfico SVG local, com valores fornecidos pelo servidor. */
for(const el of document.querySelectorAll('.linechart')){
 const data=JSON.parse(el.dataset.series); if(!data.length)continue;
 const ns='http://www.w3.org/2000/svg', svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 760 300');svg.setAttribute('role','img');svg.setAttribute('aria-label','Recompensa por episódio; valores disponíveis na tabela seguinte');
 const ys=data.map(p=>p[1]), lo=Math.floor(Math.min(...ys))-1,hi=Math.ceil(Math.max(...ys))+1, xmax=Math.max(1,...data.map(p=>p[0]));
 const x=v=>60+v/xmax*675,y=v=>250-(v-lo)/(hi-lo)*220;
 function add(tag,attrs,label){const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);if(label!==undefined)n.textContent=label;svg.append(n);return n;}
 for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;add('line',{x1:60,x2:735,y1:y(v),y2:y(v),stroke:'#dce4df'});add('text',{x:50,y:y(v)+4,'text-anchor':'end',fill:'#536b68','font-size':12},v.toFixed(1));}
 add('polyline',{points:data.map(p=>`${x(p[0])},${y(p[1])}`).join(' '),fill:'none',stroke:'#287e74','stroke-width':3});
 for(const [e,v] of data){const c=add('circle',{cx:x(e),cy:y(v),r:4,fill:'#287e74'});const t=document.createElementNS(ns,'title');t.textContent=`Episódio ${e}: ${v}`;c.append(t);if(e%100===0)add('text',{x:x(e),y:272,'text-anchor':'middle','font-size':12,fill:'#536b68'},e);}
 add('text',{x:400,y:294,'text-anchor':'middle','font-size':12,fill:'#536b68'},'Episódios');el.append(svg);
}
const result=document.querySelector('#resultado');if(result){result.scrollIntoView({block:'start'});}
