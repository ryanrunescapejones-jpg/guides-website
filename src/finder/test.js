// Prints what made-up players are told: node src/finder/test.js [a saved Wise Old Man player.json]
const {recommend}=require('./pick.js'), {BOSSES,SKILLS}=require('./bosses.js'), fs=require('fs');
const lv=n=>Object.fromEntries(['attack','strength','defence','ranged','magic','hitpoints','prayer'].map(s=>[s,n]));
const run=(name,p)=>{const r=recommend(BOSSES,SKILLS,{ticks:{},kc:{},...p});console.log(name.padEnd(28),Object.values(r.percent).join('/').padEnd(24),'PRACTISE',r.practice.map(x=>x.b.name).join(' | '),'NEXT',r.picks.map(x=>x.b.name+(x.g.worst?' -'+x.g.worst:'')).join(' | '),r.early?'EARLY':'');};
run('fresh account',{lv:{hitpoints:10}}); run('50s, no kc',{lv:lv(50)}); run('90s, no kc',{lv:lv(90)});
run('50s, Brutus',{lv:lv(50),kc:{brutus:20}}); run('60s, Brutus',{lv:lv(60),kc:{brutus:20}});
const bs={brutus:20,scurrius:40};
run('60s, Brutus+Scurrius',{lv:lv(60),kc:bs}); run('75s, Brutus+Scurrius',{lv:lv(75),kc:bs});
const mid={...bs,the_royal_titans:30,lunar_chests:50,the_hueycoatl:20,amoxliatl:4};
run('85s, early bosses done',{lv:lv(85),kc:mid});
run('85s, Jad only',{lv:lv(85),kc:{tztok_jad:1}}); run('90s, one lucky Vorkath',{lv:lv(90),kc:{brutus:9,vorkath:1}}); run('50s, 3 Brutus',{lv:lv(50),kc:{brutus:3}}); run('60s, 9 Brutus 10 Scurrius',{lv:lv(60),kc:{brutus:9,scurrius:10}});
const f=process.argv[2]; if(f){const d=JSON.parse(fs.readFileSync(f)).latestSnapshot.data;
  const p={lv:Object.fromEntries(Object.entries(d.skills).map(([k,v])=>[k,v.level])),kc:Object.fromEntries(Object.entries(d.bosses).map(([k,v])=>[k,v.kills]))};
  run(f,p);}
