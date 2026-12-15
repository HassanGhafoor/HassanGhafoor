// Compare paired evaluations by case ID. Each pass flag comes from an external rubric.
// Run: node evaluation-gate.mjs
// Both synthetic runs score 50%, but one previously correct answer now fails.
// The budget applies to new failures only. It is not an absolute quality score.
export function compare(baseline,candidate,tolerance=0){
 if(!Number.isInteger(tolerance)||tolerance<0) throw Error("Invalid regression budget");
 function index(rows){
  const map=new Map();
  for(const {id,pass} of rows){
   if(typeof id!=="string"||!id.trim()||typeof pass!=="boolean"||map.has(id)) throw Error("Invalid or duplicate case");
   map.set(id,pass);
  }
  if(!map.size) throw Error("Empty suite");
  return map;
 }
 const before=index(baseline),after=index(candidate);
 const regressions=[],fixes=[];
 if(before.size!==after.size) throw Error("Different case sets");
 for(const [id,pass] of before){
  if(!after.has(id)) throw Error("Different case sets");
  if(pass&&!after.get(id)) regressions.push(id);
  if(!pass&&after.get(id)) fixes.push(id);
 }
 return {regressions,fixes,approved:regressions.length<=tolerance};
}

function test(compare){
 const a=[{id:"refund",pass:true},{id:"exchange",pass:false}];
 const b=a.map(x=>({...x,pass:!x.pass})).reverse();
 const result=compare(a,b);
 if(result.approved||result.regressions.join()!=="refund"||result.fixes.join()!=="exchange") throw Error("Missed regression");
 if(!compare(a,b,1).approved||!compare(a,a).approved) throw Error("Wrong threshold");
 for(const bad of [[],[a[0]],[a[0],a[0]],[a[0],{id:"new",pass:true}],[a[0],{id:"exchange",pass:"false"}]]){
  let rejected=false;
  try{compare(a,bad)}catch{rejected=true}
  if(!rejected) throw Error("Accepted malformed suite");
 }
 return result;
}

console.log(test(compare));
