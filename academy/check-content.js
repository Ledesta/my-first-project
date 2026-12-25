const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync(__dirname+'/js/data.js','utf8')+';this.D={FAMILIES,FEEDEL,UNITS,PLACEMENT}',c);const {FAMILIES,FEEDEL,UNITS,PLACEMENT}=c.D;
let bad=0;const known=new Set();const fam=ch=>{const p=ch.codePointAt(0);return String.fromCodePoint(p-(p%8))};
const eth=s=>[...s].filter(ch=>{const p=ch.codePointAt(0);return p>=0x1200&&p<0x135B});
let all=[];FEEDEL.forEach((w,i)=>{[...w.letters].forEach(l=>{known.add(l);all.push(l)});
 for(const x of [...w.words,w.line,...(w.passage||[])]) for(const ch of eth(x[0])) if(!known.has(fam(ch))||ch.codePointAt(0)%8==7){bad++;console.log('week',i+1,'untaught',ch,'in',x[0])}});
console.log('families',all.length,new Set(all).size,Object.keys(FAMILIES).length, all.every(l=>FAMILIES[l]));
UNITS.forEach((u,i)=>{for(const g of u.gaps){if(g[2].includes(g[1])){bad++;console.log('gap dup',g)} }
 const W=u.words.map(w=>w[2]);if(new Set(W).size!=W.length){bad++;console.log('dup meaning',i+1)}
 console.log(i+1,u.words.length,'words',u.dialogue.length,'lines')});
console.log('placement',PLACEMENT.length,'problems',bad)
if(bad)process.exitCode=1;
