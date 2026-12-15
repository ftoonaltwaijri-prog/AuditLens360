const assert=require('node:assert/strict'),E=require('./engine.js');
assert.equal(E.median([3,1,2,4]),2.5);
assert.equal(E.baseline([1,1,1,1,1,1],2).threshold,2);
assert.equal(E.baseline([1,2],2).threshold,2);
assert.match(E.baseline([1,2],2).method,/fallback/);
assert.throws(()=>E.baseline([1],0));
const all=E.batches.flat().map(r=>E.assess(r,2));
assert.equal(all.length,9);
assert.equal(all[0].fixed,true);assert.equal(all[0].adaptive,true);
assert.equal(all[1].issues.length,0);
assert.equal(all[2].fixed,true);assert.equal(all[2].adaptive,false);
assert.ok(all[3].issues.includes('PO / receipt / invoice mismatch'));
assert.ok(all[4].issues.includes('Approval evidence missing'));
assert.equal(all[7].gap,null);assert.ok(all[7].issues.includes('Invalid/missing cost basis'));
assert.equal(all[8].severity,'High');
assert.equal(E.csv([['a"b','x,y']]),'"a""b","x,y"');
console.log('All 14 engine assertions passed');
assert.equal(all[3].bidCenter,3);
assert.equal(all[3].bidLower,2);
assert.ok(all[3].issues.some(x=>x.includes('historical bid band')));
assert.deepEqual(E.evaluate(all),[
 {rule:'fixed',n:8,tp:3,fp:1,tn:4,fn:0},
 {rule:'adaptive',n:8,tp:3,fp:0,tn:5,fn:0}
]);
assert.equal(E.evaluate([all[7]])[0].n,0);
console.log('Five additional bid-band and scenario validation assertions passed');
