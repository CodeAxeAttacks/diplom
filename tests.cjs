const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'index.html'),'utf8');
const script=html.match(/<script>([\s\S]*)<\/script>/)[1];
const pure=script.slice(0,script.indexOf("$('#openEgg').onclick="));
const ctx={localStorage:{getItem:()=>null,setItem:()=>{}},setTimeout,clearTimeout};
vm.createContext(ctx);vm.runInContext(pure,ctx);
function run(name,code){vm.runInContext(code,ctx);console.log('PASS '+name)}
ctx.assert=assert;
run('Исходные навыки и запрет Outlook',`assert.equal(skills(SEED[0]).length,3);assert.equal(skills(SEED[0]).find(s=>s.name==='A/B-тестирование').evidence.length,1);assert.equal(skills(SEED[0]).find(s=>s.name==='SQL').evidence.length,2)`);
run('Оспаривание исключает навык из рекомендаций',`state.reviews['D-101|SQL']={status:'disputed',comment:'Проверка результата коллеги'};assert.equal(active(SEED[0]).some(s=>s.name==='SQL'),false);assert.equal(recommendations(SEED[0]).some(r=>r.matched.includes('SQL')),false)`);
run('Подтверждение возвращает навык',`state.reviews['D-101|SQL']={status:'confirmed',comment:''};assert.equal(active(SEED[0]).some(s=>s.name==='SQL'),true)`);
run('Отзыв всех источников',`state.consents['D-101']={Jira:false,Outlook:false};assert.equal(skills(SEED[0]).length,0);assert.equal(recommendations(SEED[0]).length,0)`);
run('Согласие только Outlook',`state.consents['D-101']={Jira:false,Outlook:true};assert.equal(skills(SEED[0]).length,1);assert.equal(skills(SEED[0])[0].name,'A/B-тестирование')`);
run('Профили без материалов и без совпадений',`assert.equal(skills(SEED[4]).length,0);assert.equal(skills(SEED[5]).length,0);assert.equal(recommendations(SEED[4]).length,0);assert.equal(recommendations(SEED[5]).length,0)`);
run('Полное совпадение не является вероятностью',`state={consents:{},reviews:{}};const rec=recommendations(SEED[0])[0];assert.equal(rec.name,'Продуктовая аналитика');assert.equal(rec.matched.length,3);assert.equal(rec.skills.length,3);assert.equal(rec.missing.length,0)`);
console.log('Все 7 проверок бизнес-логики выполнены. UI и сохранение проверяются отдельно по README.');
