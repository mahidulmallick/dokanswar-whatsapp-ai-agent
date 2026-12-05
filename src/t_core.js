const fs=require('fs');const vm=require('vm');const C={};vm.createContext(C);vm.runInContext(fs.readFileSync(__dirname+'/core.js','utf8')+';this.X={DEMO_PROFILE,newSession,rules,respond,parseProducts,parseAI,quantity};',C);const {DEMO_PROFILE,newSession,rules,respond,parseProducts,parseAI,quantity}=C.X;
const P=JSON.parse(JSON.stringify(DEMO_PROFILE));const st=newSession('bn');
const run=(t)=>{const sug=st.stage==='browse'?rules(t,P.products,st.last,st.lang):{intent:'unknown',sku:'',lang:st.lang};const r=respond(P,st,t,sug,{from:'8801',name:'X'});console.log('>',t,'|',JSON.stringify(sug),'\n<',r.reply.replace(/\n/g,' / '),r.order?JSON.stringify(r.order):'',r.lead?'LEAD':'');};
['হ্যালো','কি কি পণ্য আছে?','টি-শার্টের দাম কত?','সুতি টি-শার্ট নেব','২টা','রহিম','বাড়ি ১২, মিরপুর, ঢাকা','হ্যাঁ','delivery charge?','return policy','PANJABI-02 kitna hai','प्रतिनिधि','BAG-03 buy','10','3','Karim','House 5, Rangpur','no'].forEach(run);
console.log('stock',P.products.map(p=>p.stock));
console.log(parseProducts('a1 | Item A | ১,২০০ | ৫ | nice\nbad line\nB2|Item B|300'));
console.log(parseAI('<think>x</think>```json\n{"intent":"buy","sku":"bag-03","lang":"en","qty":2}```',P.products,'bn'));
console.log(quantity('৩ টি'),quantity('দুটি'),quantity('abc'));
