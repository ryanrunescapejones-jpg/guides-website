// The boss finder page. build.py puts bosses.js and pick.js in front of this, and sets PUBLISHED to the guides on the site.
const API='https://api.wiseoldman.net/v2/players/';
const ABOUT={
  move:'Getting out of the way of anything that hurts.',
  pray:'Using the right prayer at the right time.',
  gear:'Swapping weapons or armour mid-fight.',
  res:'Making your food, potions and prayer last.',
  adds:'Dealing with whatever else turns up while you fight the boss.',
  time:"Learning a boss's pattern and acting on cue."};
const $=id=>document.getElementById(id);
const el=(tag,props={},...kids)=>{const e=document.createElement(tag);Object.assign(e,props);e.append(...kids);return e;};
const store={get(k,d){try{return JSON.parse(localStorage.getItem('bossfinder:'+k))??d;}catch{return d;}},set(k,v){try{localStorage.setItem('bossfinder:'+k,JSON.stringify(v));}catch{}}};
const list=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1), cap=s=>s[0].toUpperCase()+s.slice(1);
let player=null;

/* ---------- words ---------- */
const kills=b=>player?killsOf(b,player.kc):0, countText=b=>kills(b)?`${kills(b).toLocaleString('en-GB')} KC`:'';
function card(x){
  const {b,g}=x, dl=el('dl'), row=(t,...d)=>dl.append(el('div',{},el('dt',{textContent:t}),el('dd',{},...d)));
  if(g.soft.length) row('Levels to work on',list(g.soft.map(m=>`${m.want} ${cap(m.skill)} (you have ${m.have})`))+'. That is what the wiki suggests, not a hard limit.');
  if(b.wild) row('Careful','This one is in the Wilderness, so other players can attack you.');
  const link=(href,t)=>el('a',{className:'btn rs',href,textContent:t,target:'_blank',rel:'noopener'}), acts=el('div',{className:'acts'});
  if(b.v) acts.append(link('https://www.youtube.com/watch?v='+b.v,'Watch the Video'));
  const guide=b.guides.find(g=>PUBLISHED.includes(g)); if(guide) acts.append(link(`/${guide}/`,'Read the Guide'));
  return el('article',{className:'scroll-panel pick'},el('div',{className:'head'},el('img',{src:`sprites/${b.img}.png`,alt:''}),el('div',{},el('h3',{className:'h',textContent:b.name}),el('p',{className:'tier',textContent:TIERS[b.tier]+(b.sub?' · '+b.sub.toLowerCase():'')+(kills(b)&&!b.solo?' · '+countText(b):'')}))),dl,acts);
}

/* ---------- show a player ---------- */
function show(){
  const r=recommend(BOSSES,SKILLS,player);
  $('out').hidden=false;$('who').textContent=player.name;
  $('where').textContent=`Combat level ${player.combat}. Stats from ${player.when}.`;
  $('skills').replaceChildren(...SKILLS.map(s=>{const n=r.percent[s.id], bar=el('div',{className:'meter',role:'meter',ariaLabel:s.name,ariaValueMin:0,ariaValueMax:100,ariaValueNow:n},el('i'),el('span',{className:'rs',textContent:n+'%'}));
    bar.firstChild.style.cssText=`width:${n}%`;if(!n) bar.firstChild.hidden=true;
    return el('li',{},el('img',{src:`sprites/skill-${s.id}.png`,alt:''}),el('span',{className:'rs',textContent:s.name}),bar,el('p',{className:'small',textContent:ABOUT[s.id]}));}));
  $('practice').replaceChildren(...r.practice.map(card));$('keep').hidden=!r.practice.length;
  $('early').textContent=r.early&&r.picks.length?'Your levels are a bit low for these, so train up first.':'';
  $('picks').replaceChildren(...r.picks.map(card));
  if(!r.picks.length) $('picks').append(el('p',{textContent:"There's nothing left to suggest."}));
}
function drawTicks(){
  $('ticks').replaceChildren(...TIERS.flatMap((t,i)=>[el('h3',{className:'rs',textContent:t}),...BOSSES.filter(b=>b.tier===i).map(b=>{
    const c=el('input',{type:'checkbox',id:'t-'+b.id,checked:competent(b,player)});
    c.onchange=()=>{player.ticks[b.id]=c.checked;store.set('ticks:'+player.name.toLowerCase(),player.ticks);show();};
    return el('label',{},c,b.name+(b.sub?` (${b.sub.toLowerCase()})`:''),el('small',{textContent:countText(b)}));})]));
}
function load(d){
  const s=d.latestSnapshot?.data; if(!s) throw Object.assign(new Error('no stats'),{status:404});
  player={name:d.displayName,combat:d.combatLevel,ticks:store.get('ticks:'+d.displayName.toLowerCase(),{}),
    when:new Date(d.updatedAt).toLocaleDateString('en-GB',{day:'numeric',month:'long'}),
    lv:Object.fromEntries(LEVELS.map(k=>[k,Math.max(1,s.skills[k]?.level||1)])),kc:Object.fromEntries(Object.entries(s.bosses).map(([k,v])=>[k,v.kills]))};
  show();drawTicks();$('msg').textContent='';
  if(Date.now()-new Date(d.updatedAt)>864e5){$('msg').append(`These stats are from ${player.when}. `,ask('Get the latest',d.displayName));}
}
const ask=(text,name)=>{const b=el('button',{type:'button',className:'btn rs',textContent:text});b.onclick=()=>lookup(name,'POST');return b;};
let turn=0;
async function lookup(name,method='GET'){
  const mine=++turn, msg=$('msg');msg.className='msg';msg.textContent=method==='POST'?'Reading the hiscores…':'Looking you up…';$('go').disabled=true;
  try{
    const r=await fetch(API+encodeURIComponent(name),{method});
    if(mine!==turn) return;
    if(!r.ok) throw Object.assign(new Error(),{status:r.status});
    const d=await r.json(); if(mine===turn) load(d);
  }catch(e){
    if(mine!==turn) return; msg.className='msg bad';
    if(e.status===404&&method==='GET') msg.replaceChildren(`Wise Old Man hasn't seen "${name}" before. `,ask('Check the hiscores',name));
    else msg.textContent=e.status===429?'Too many look-ups at once. Try again in a minute.':e.status===404||e.status===400?`"${name}" isn't on the hiscores. Check the spelling.`:
      e.status?'Wise Old Man is having trouble right now. Try again in a minute.':"Couldn't reach Wise Old Man. Check your connection and try again.";
  }finally{if(mine===turn)$('go').disabled=false;}
}
$('form').onsubmit=e=>{e.preventDefault();const n=$('name').value.trim().replace(/\s+/g,' ');if(n){store.set('name',n);lookup(n);}};
$('name').value=store.get('name','');
if($('name').value) lookup($('name').value);
