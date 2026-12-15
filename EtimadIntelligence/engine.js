/* All ERP records and historical baselines in this lab are synthetic. */
(function(root){
'use strict';
const median=a=>{const s=[...a].sort((x,y)=>x-y),m=Math.floor(s.length/2);return s.length%2?s[m]:(s[m-1]+s[m])/2};
const categories={
  'Building construction':[.7,.9,1.1,.8,1.2,1,1.3,1.1],
  'Information technology':[.2,.4,.3,.6,.5,.3,.4,.5],
  'Operations & maintenance':[1.1,1.4,1.7,2,1.8,1.3,1.6,1.9]
};
const baseline=(history,floor=2)=>{if(!Number.isFinite(floor)||floor<=0||floor>20)throw Error('Invalid policy threshold');if(!Array.isArray(history)||history.length<6||history.some(v=>!Number.isFinite(v)||v<0))return {threshold:floor,median:null,mad:null,method:'Fixed fallback (insufficient baseline)'};const center=median(history),mad=median(history.map(x=>Math.abs(x-center)));return {threshold:Math.max(floor,center+3*1.4826*mad),median:center,mad,method:'Median + 3 scaled MAD; policy floor'}};
// Independent synthetic bid history, measured in submissions per tender.
const bidHistory={
 'Building construction':[2,3,3,3,4,3,4,3],
 'Information technology':[3,4,4,4,5,4,5,4],
 'Operations & maintenance':[2,3,3,3,4,3,4,3]
};
// Labels written into the demo scenario, not inferred from screening output.
const costLabels={'PO-101':true,'PO-102':false,'PO-103':false,'PO-104':true,'PO-105':false,'PO-106':false,'PO-107':false,'PO-109':true};
const batches=[
 [{id:'PO-101',category:'Building construction',estimate:170000,award:180000,invoice:180000,po:180000,receipt:180000,bids:3,approved:true},
 {id:'PO-102',category:'Information technology',estimate:80000,award:80320,invoice:80320,po:80320,receipt:80320,bids:4,approved:true},
 {id:'PO-103',category:'Operations & maintenance',estimate:100000,award:102200,invoice:102200,po:102200,receipt:102200,bids:3,approved:true}],
 [{id:'PO-104',category:'Building construction',estimate:120000,award:124800,invoice:124800,po:124800,receipt:120000,bids:1,approved:true},
 {id:'PO-105',category:'Information technology',estimate:60000,award:60200,invoice:60700,po:60200,receipt:60200,bids:3,approved:false},
 {id:'PO-106',category:'Operations & maintenance',estimate:90000,award:91400,invoice:91400,po:91400,receipt:91400,bids:2,approved:true}],
 [{id:'PO-107',category:'Building construction',estimate:210000,award:211000,invoice:211000,po:211000,receipt:211000,bids:4,approved:true},
 {id:'PO-108',category:'Information technology',estimate:0,award:40000,invoice:40000,po:40000,receipt:40000,bids:2,approved:true},
 {id:'PO-109',category:'Operations & maintenance',estimate:70000,award:73500,invoice:73500,po:73500,receipt:73500,bids:1,approved:false}]
];
function assess(record,floor,history=categories[record.category]){
 const r=record, b=baseline(history,floor), issues=[];
 const valid=[r.estimate,r.award,r.invoice,r.po,r.receipt].every(v=>Number.isFinite(v)&&v>=0)&&r.estimate>0;
 const gap=valid?Math.abs(r.award-r.estimate)/r.estimate*100:null;
 if(!valid)issues.push('Invalid/missing cost basis');
 if(gap!==null&&gap>=b.threshold)issues.push('Adaptive cost variance');
 if(r.invoice!==r.po||r.invoice!==r.receipt)issues.push('PO / receipt / invoice mismatch');
 const hist=bidHistory[r.category]||[];
 const bidCenter=hist.length?median(hist):null, bidMad=hist.length?median(hist.map(v=>Math.abs(v-bidCenter))):null;
 const bidLower=bidCenter===null?null:Math.max(1,bidCenter-Math.max(1,3*1.4826*bidMad));
 const bidValid=Number.isInteger(r.bids)&&r.bids>=0;
 if(!bidValid)issues.push('Missing or invalid bid count');
 else if(r.bids<2||(bidLower!==null&&r.bids<bidLower))issues.push(r.bids<2&&bidLower!==null&&r.bids<bidLower?'Limited participation; below historical bid band':r.bids<2?'Limited bidder participation / verify':'Below historical bids-per-tender band');

 if(r.approved!==true)issues.push('Approval evidence missing');
 return {...r,...b,gap,bidCenter,bidLower,fixed:gap!==null&&gap>=floor,adaptive:gap!==null&&gap>=b.threshold,issues,severity:issues.length>=2?'High':issues.length?'Review':'Clear'};
}
function evaluate(rows){const labelled=rows.filter(r=>r.gap!==null&&Object.hasOwn(costLabels,r.id));return ['fixed','adaptive'].map(rule=>{const result={rule,n:labelled.length,tp:0,fp:0,tn:0,fn:0};labelled.forEach(r=>{const actual=costLabels[r.id];result[r[rule]?(actual?'tp':'fp'):(actual?'fn':'tn')]++});return result})}
function csv(rows){const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';return rows.map(r=>r.map(quote).join(',')).join('\r\n')}
const api={median,baseline,categories,bidHistory,batches,assess,evaluate,csv};if(typeof module!=='undefined')module.exports=api;else root.AuditEngine=api;
})(typeof window!=='undefined'?window:globalThis);
