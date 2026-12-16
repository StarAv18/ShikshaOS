const assert=require('node:assert/strict'),core=require('./dist/core.js')
const queries=['subtract a negative','plug in','वर्ग','turning point','factorisation','how fast','change in velocity','dropped from rest','प्रक्षेप्य','jhula']
for(const mode of [false,true]){
 let score=queries.filter((q,i)=>core.search(q,mode)[0]===i).length
 console.log(mode?'Hybrid':'Keyword',score,'/10');if(mode)assert.equal(score,10)
}
for(const q of ['weather','who invented gravity','xyz',''])assert.deepEqual(core.search(q),[])
core.lessons.forEach((l,i)=>{assert(l[6]<i);for(let n=0;n<40;n++)assert(Number.isFinite(core.quiz(i,n)[1]))})
