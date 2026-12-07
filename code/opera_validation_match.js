// Matching run in the Corago tab (corago.unibo.it/eventi), 2026-12-06. window.__val holds Corago premieres (prima assoluta,
// 1770-1830) for each composer surname in the sample (one POST per surname through the site's search form).
// S = the 80 sampled records [row, title, composer, city, year] from validation_sample_80.csv.
// Rules fixed before matching: normalize (strip accents, punctuation, asterisks, leading article), split alternative
// titles at ossia / o sia / ovvero / o, match when Dice bigram similarity >= 0.75 or one key contains the other (>= 6 chars),
// same surname query, closest year among matches.
const norm=t=>String(t).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[*'’`".,;:!?()\[\]]/g,' ').replace(/\s+/g,' ').trim().replace(/^(il|lo|la|i|gli|le|l|un|uno|una|the|les) /,'');
const keys=t=>{const n=norm(t); const out=new Set([n]); n.split(/\b(?:ossia|o sia|ovvero|o)\b/).map(norm).filter(p=>p.length>=4).forEach(p=>out.add(p)); return [...out];};
const big=s=>{const a=[];for(let i=0;i<s.length-1;i++)a.push(s.slice(i,i+2));return a;};
const dice=(a,b)=>{const A=big(a),B=big(b);if(!A.length||!B.length)return a===b?1:0;const m=new Map();A.forEach(x=>m.set(x,(m.get(x)||0)+1));let c=0;B.forEach(x=>{if(m.get(x)>0){c++;m.set(x,m.get(x)-1);}});return 2*c/(A.length+B.length);};
const match=(a,b)=>{for(const x of keys(a))for(const y of keys(b)){if(dice(x,y)>=0.75)return true; if(Math.min(x.length,y.length)>=6&&(x.includes(y)||y.includes(x)))return true;}return false;};
const V=window.__val.filter(r=>r[1]!=='NONE'&&r[1]!=='ERROR');
window.__vres=S.map(s=>{const c=V.filter(r=>r[0]===s[2]&&match(s[1],r[2])).map(r=>({t:r[2],a:r[3],y:parseInt(String(r[5]).slice(0,4)),l:r[7]})); c.sort((p,q)=>Math.abs(p.y-s[4])-Math.abs(q.y-s[4])); const b=c[0]; return b?[s[0],1,b.t,b.a,b.y,b.l]:[s[0],0];});
