const Q=DATA.questions;const PRIMARY=DATA.primary;const LAB=['Easy','Medium','Hard'];
const plod=q=>PRIMARY==='struct'?q.struct_lod:q.system_lod;
const olod=q=>PRIMARY==='struct'?q.system_lod:q.struct_lod;
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));}
function uniq(k){return [...new Set(Q.map(q=>q[k]).filter(v=>v!==null&&v!==undefined&&v!=="N/A"))];}
function chn(c){c=(c||"");if(c.indexOf("Appendix")>=0)return 99;return parseInt(c.split(" ")[1])||0;}
function fillSel(){const ch=document.getElementById("fch");uniq("chapter").sort((a,b)=>chn(a)-chn(b)).forEach(c=>ch.add(new Option(c,c)));
 const se=document.getElementById("fsec");uniq("section").sort((a,b)=>String(a).localeCompare(String(b),undefined,{numeric:true})).forEach(x=>se.add(new Option(x,x)));
 const fl=document.getElementById("ffld");uniq("field_major").sort().forEach(f=>fl.add(new Option(f,f)));}
function kpis(rows){document.getElementById("kpis").innerHTML=
 `<div class=kpi><div class=n>${rows.length.toLocaleString()}</div><div class=l>Questions</div></div>`+
 `<div class=kpi><div class=n>${new Set(rows.map(q=>q.section)).size}</div><div class=l>Sections</div></div>`+
 `<div class=kpi><div class=n>${new Set(rows.map(q=>q.field_major)).size}</div><div class=l>Academic Fields</div></div>`+
 `<div class=kpi><div class=n>100%</div><div class=l>GAISE-Aligned</div></div>`+
 `<div class=kpi><div class=n>100%</div><div class=l>Bloom-Classified</div></div>`+`<div class=kpi><div class=n>${rows.length?(rows.reduce((a,q)=>a+(q.udl_score||0),0)/rows.length).toFixed(1):0}</div><div class=l>Avg UDL /10</div></div>`;}
function diffBar(q){const lv=plod(q);const b=q.struct_breakdown;const MAX=1.8;const e=100*0.45/MAX,m=100*1.0/MAX;
 let pct;if(PRIMARY==='struct'&&b){pct=Math.min(100,100*b.base/MAX);}else{pct=[e/2,(e+m)/2,(m+100)/2][lv];}
 return `<div class=lodbox><div class=lodt>Difficulty &mdash; <b>${LAB[lv]}</b></div>
  <div class=track><span class="zone z-e" style="left:0;width:${e}%"></span><span class="zone z-m" style="left:${e}%;width:${m-e}%"></span><span class="zone z-h" style="left:${m}%;width:${100-m}%"></span>${(PRIMARY==='struct'&&b)?`<span class=fill style="width:${pct}%"></span>`:''}<span class=sep style="left:${e}%"></span><span class=sep style="left:${m}%"></span><span class=marker style="left:${pct}%"></span></div>
  <div class=scale><span style="left:${e/2}%">Easy</span><span style="left:${(e+m)/2}%">Med</span><span style="left:${(m+100)/2}%">Hard</span></div></div>`;}
function card(q){const ol=olod(q);
 return `<div class=card><div class=chead>
  <span class="badge b-n">${esc(q.chapter)}</span><span class=qid>${esc(q.display_id)}</span>
  <span class="badge b-fld">${esc(q.field_major)}</span><span class="badge b-qt">${esc(q.question_type)}</span><span class="badge b-cog">${esc(q.cognitive_type)}</span>
  <span class="badge b-gaise">${esc(q.gaise)}</span><span class="badge b-n">Bloom ${esc(q.bloom)}</span><span class="badge b-n">${esc(q.steps)} step${q.steps==1?'':'s'}</span><span class="badge ${q.udl_score>=9?'b-udlhi':(q.udl_score>=7?'b-udlok':'b-udlmid')}">UDL ${esc(q.udl_score)}/10</span>${q.real_data?`<span class="badge b-real">★ Real Data${q.data_source?' · '+esc(q.data_source):''}</span>`:''}${q.objective_id?`<span class="badge b-oid">${esc(q.objective_id)}</span>`:''}</div>
  <div class=obj><b>Objective</b> &nbsp;${esc(q.skill_objective)}</div>${(q.main_objective||q.sub_objective)?`<div class=topic>${esc(q.main_objective)}${q.sub_objective?' &rsaquo; '+esc(q.sub_objective):''}</div>`:''}
  <div class=lodrow>${diffBar(q)}<div class="syschip s${ol}">${OTHER_LABEL} level: <b>${LAB[ol]}</b></div></div></div>`;}
let diffChart,cogChart,qtChart,bloomChart;
const pctPlugin={id:'pct',afterDatasetsDraw(ch){const ds=ch.data.datasets[0];const tot=ds.data.reduce((a,b)=>a+b,0);if(!tot)return;const ctx=ch.ctx,m=ch.getDatasetMeta(0);m.data.forEach((arc,i)=>{const v=ds.data[i];if(!v)return;const p=Math.round(100*v/tot);if(p<6)return;const pos=arc.tooltipPosition();ctx.save();ctx.fillStyle='#fff';ctx.font='700 11px Inter';ctx.textAlign='center';ctx.textBaseline='middle';ctx.shadowColor='rgba(0,0,0,.35)';ctx.shadowBlur=2;ctx.fillText(p+'%',pos.x,pos.y);ctx.restore();});}};
function dn(id,labels,colors){return new Chart(document.getElementById(id),{type:'doughnut',data:{labels,datasets:[{data:labels.map(()=>0),backgroundColor:colors,borderWidth:1,borderColor:'#fff'}]},options:{plugins:{legend:{position:'bottom',labels:{font:{size:10},boxWidth:10,padding:8}},tooltip:{callbacks:{label:(c)=>{const t=c.dataset.data.reduce((a,b)=>a+b,0)||1;return ` ${c.label}: ${c.parsed} (${Math.round(100*c.parsed/t)}%)`;}}}},cutout:'55%',responsive:true,maintainAspectRatio:false},plugins:[pctPlugin]});}
function initCharts(){diffChart=dn('diffCanvas',['Easy','Medium','Hard'],['#1a7a47','#d98a2b','#c0392b']);
 cogChart=dn('cogCanvas',['understanding','application','reasoning'],['#d98a2b','#2f6f96','#6b3fa0']);
 qtChart=dn('qtCanvas',['conceptual','procedural','mixed'],['#2f6f96','#1a7a47','#d98a2b']);
 bloomChart=dn('bloomCanvas',['1','2','3','4','5','6'],['#8aa0b0','#d98a2b','#2f6f96','#1a7a47','#6b3fa0','#c0392b']);}
function updateCharts(rows){const di=[0,0,0],cc={understanding:0,application:0,reasoning:0},qc={conceptual:0,procedural:0,mixed:0},bl=[0,0,0,0,0,0];
 rows.forEach(q=>{const lv=plod(q);if([0,1,2].includes(lv))di[lv]++;if(q.cognitive_type in cc)cc[q.cognitive_type]++;if(q.question_type in qc)qc[q.question_type]++;if(Number.isInteger(q.bloom)&&q.bloom>=1&&q.bloom<=6)bl[q.bloom-1]++;});
 diffChart.data.datasets[0].data=di;diffChart.update();cogChart.data.datasets[0].data=[cc.understanding,cc.application,cc.reasoning];cogChart.update();
 qtChart.data.datasets[0].data=[qc.conceptual,qc.procedural,qc.mixed];qtChart.update();bloomChart.data.datasets[0].data=bl;bloomChart.update();}
function apply(){const t=q.value.toLowerCase(),ch=fch.value,se=fsec.value,fl=ffld.value,co=fcog.value,qt=fqt.value,df=fdiff.value;
 const out=Q.filter(x=>{if(ch&&x.chapter!==ch)return false;if(se&&x.section!==se)return false;if(fl&&x.field_major!==fl)return false;if(co&&x.cognitive_type!==co)return false;if(qt&&x.question_type!==qt)return false;if(df!==""&&String(plod(x))!==df)return false;if(document.getElementById("freal").checked&&!x.real_data)return false;
  if(t){const s=[x.skill_objective,x.main_objective,x.sub_objective,x.field_major,x.section,x.display_id].join(" ").toLowerCase();if(!s.includes(t))return false;}return true;});
 kpis(out);updateCharts(out);const MAX=400,slice=out.slice(0,MAX);
 document.getElementById("cards").innerHTML=out.length?slice.map(card).join(""):'<div class=empty>No questions match these filters.</div>';}
var q=document.getElementById("q");["fch","fsec","ffld","fcog","fqt","fdiff"].forEach(id=>window[id]=document.getElementById(id));
initCharts();fillSel();["q","fch","fsec","ffld","fcog","fqt","fdiff"].forEach(id=>document.getElementById(id).addEventListener("input",apply));document.getElementById("freal").addEventListener("change",apply);apply();
