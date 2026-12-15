'use strict';
const E=AuditEngine,$=id=>document.getElementById(id),key='etimad-lab-v2',pct=n=>n===null?'N/A':n.toFixed(2)+'%',esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fresh=()=>({batch:1,floor:2,reviews:{},log:[]});
let state=fresh(),rows=[],timer=null;
try{const stored=JSON.parse(localStorage.getItem(key));if(stored&&Number.isInteger(stored.batch)&&stored.batch>=1&&stored.batch<=E.batches.length&&Number.isFinite(stored.floor)&&stored.floor>=.1&&stored.floor<=20&&stored.reviews&&Array.isArray(stored.log))state=stored}catch{}
$('floor').value=state.floor;
function persist(){try{localStorage.setItem(key,JSON.stringify(state))}catch{}}
function review(r){const d=state.reviews[r.id];return d?(d.floor===state.floor?d.outcome:'Re-review required'):'Open'}
function draw(message=''){
 rows=E.batches.slice(0,state.batch).flat().map(r=>E.assess(r,state.floor));
 const validation=E.evaluate(rows);
 $('validation').innerHTML=validation.map(v=>'<tr><td>'+v.rule+'</td><td>'+v.n+'</td><td>'+v.tp+'</td><td>'+v.fp+'</td><td>'+v.fn+'</td><td>'+v.tn+'</td></tr>').join('');
 const flagged=rows.filter(r=>r.issues.length), open=flagged.filter(r=>review(r)!=='Resolved – explained');
 $('metrics').innerHTML=[['Transactions screened',rows.length],['Fixed cost signals',rows.filter(r=>r.fixed).length],['Adaptive cost signals',rows.filter(r=>r.adaptive).length],['Open / referred exceptions',open.length]].map(([l,v])=>'<div class="kpi">'+l+'<b>'+v+'</b></div>').join('');
 $('status').textContent=(message?message+' · ':'')+'Batch '+state.batch+' of '+E.batches.length+' · '+flagged.length+' records with review signals · policy floor '+pct(state.floor);
 $('next').disabled=state.batch===E.batches.length; if(state.batch===E.batches.length)stopAuto(); $('auto').disabled=state.batch===E.batches.length;
 const max=Math.max(5,...rows.flatMap(r=>[r.threshold,r.gap??0,state.floor]))*1.12;
 $('chart').innerHTML=rows.map(r=>'<div class="chart-row"><span>'+esc(r.id)+'<br><small>'+esc(r.category)+'</small></span><div class="track" aria-label="Variance '+pct(r.gap)+', fixed '+pct(state.floor)+', adaptive '+pct(r.threshold)+'"><div class="value" style="width:'+((r.gap??0)/max*100)+'%"></div><div class="marker fixed" style="left:'+state.floor/max*100+'%"></div><div class="marker" style="left:'+r.threshold/max*100+'%"></div></div><b>'+pct(r.gap)+'</b></div>').join('');
 $('rows').innerHTML=rows.map(r=>'<tr><td><b>'+esc(r.id)+'</b><br><small>'+esc(r.category)+'</small></td><td>'+pct(r.gap)+' / '+pct(r.threshold)+'<br><small>'+esc(r.method)+'</small></td><td>'+esc(r.bids)+'<br><small>Historical median '+esc(r.bidCenter)+' · lower band '+esc(r.bidLower)+'</small></td><td>'+ (r.issues.map(esc).join('<br>')||(r.fixed?'Fixed-only cost signal · retained':'None'))+'</td><td><span class="pill '+r.severity+'">'+r.severity+'</span></td><td>'+esc(r.issues.length?review(r):r.fixed?'Fixed-only screen':'Not flagged')+'</td></tr>').join('');
 const prior=$('record').value;
 $('record').replaceChildren(...flagged.map(r=>new Option(r.id+' · '+r.category,r.id)));
 if(flagged.some(r=>r.id===prior))$('record').value=prior;
 $('save').disabled=!flagged.length;
 $('log').innerHTML=state.log.length?'<ul>'+state.log.slice().reverse().map(x=>'<li><small>'+esc(x.at)+'</small> · <b>'+esc(x.id)+'</b> · '+esc(x.outcome)+' · floor '+esc(x.floor)+'%<br>'+esc(x.note)+'</li>').join('')+'</ul>':'No decisions recorded.';
 persist();
}
function floorValid(){const n=Number($('floor').value);if(!Number.isFinite(n)||n<.1||n>20){$('status').textContent='Enter a policy floor between 0.1 and 20.';return false}state.floor=n;return true}
$('run').onclick=()=>{if(floorValid())draw('Controls re-run')};
$('next').onclick=()=>{if(state.batch<E.batches.length&&floorValid()){state.batch++;draw('Demo batch ingested')}};
function stopAuto(){if(timer!==null){clearInterval(timer);timer=null}$('auto').textContent='Auto-play demo batches'}
$('auto').onclick=()=>{if(timer!==null){stopAuto();return}if(!floorValid()||state.batch>=E.batches.length)return;$('auto').textContent='Pause auto-play';timer=setInterval(()=>{if(state.batch<E.batches.length){state.batch++;draw('Simulated scheduled ingestion')}else stopAuto()},4000)};
$('reset').onclick=()=>{if(confirm('Reset local demo batches and decisions?')){stopAuto();state=fresh();$('floor').value=2;$('note').value='';draw('Simulation reset')}};
$('save').onclick=()=>{const id=$('record').value,note=$('note').value.trim();if(!id||!note){$('status').textContent='Select an exception and enter an evidence note.';return}const d={id,outcome:$('outcome').value,note:note.slice(0,1000),floor:state.floor,at:new Date().toISOString()};state.reviews[id]=d;state.log.push(d);$('note').value='';draw('Decision recorded')};
$('export').onclick=()=>{const safe=v=>typeof v==='string'&&/^[=+\-@\t\r]/.test(v)?"'"+v:v;const data=[['dataset','record_id','category','estimate_sar','award_sar','po_sar','receipt_sar','invoice_sar','bids','historical_bids_median','historical_bids_lower_band','approved','variance_pct','policy_floor_pct','adaptive_limit_pct','baseline_median_pct','baseline_mad_pct','fixed_flag','adaptive_flag','signals','priority','review_status','review_notes','review_timestamp','review_policy_pct'],...rows.filter(r=>r.issues.length||r.fixed).map(r=>['SYNTHETIC',r.id,r.category,r.estimate,r.award,r.po,r.receipt,r.invoice,r.bids,r.bidCenter,r.bidLower,r.approved,r.gap===null?'':r.gap.toFixed(4),state.floor,r.threshold.toFixed(4),r.median,r.mad,r.fixed,r.adaptive,r.issues.join('; '),r.severity,r.issues.length?review(r):'Fixed-only screen',safe(state.reviews[r.id]?.note),state.reviews[r.id]?.at,state.reviews[r.id]?.floor])];const url=URL.createObjectURL(new Blob([E.csv(data)],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='synthetic-erp-exceptions.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
draw();
