{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const KEY='campusid-saved';
let saved=[];try{saved=JSON.parse(localStorage.getItem(KEY))||[]}catch(e){}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}};
const paint=()=>$$('.save').forEach(b=>{const on=saved.includes(b.dataset.id);b.setAttribute('aria-pressed',on);const t=$('span',b);if(t)t.textContent=on?'Saved':'Save this campus'});
document.addEventListener('click',e=>{const b=e.target.closest('.save');if(!b)return;const i=saved.indexOf(b.dataset.id);i<0?saved.push(b.dataset.id):saved.splice(i,1);keep();paint();if($('#saved')?.checked)run()});
// Dates that have passed disappear on their own.
const d=new Date(),today=[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const dl=$$('.dates li');dl.forEach(l=>l.hidden=l.dataset.end<today);dl.forEach(l=>{if(l.hidden)l.style.display='none'});
if(dl.length&&dl.every(l=>l.hidden))$('.dates').hidden=true;
const rows=$$('.list>li'),ids=['q','area','level','field','type'],boxes=['eng','own','knb','saved'];
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function run(){
 const v=Object.fromEntries(ids.map(i=>[i,$('#'+i).value])),c=Object.fromEntries(boxes.map(i=>[i,$('#'+i).checked]));
 const words=norm(v.q).split(/\s+/).filter(Boolean);let n=0;
 for(const r of rows){const x=r.dataset;
  const ok=words.every(w=>norm(x.text).includes(w))&&(!v.area||x.area===v.area||x.region===v.area)&&(!v.level||x.level.includes(v.level))&&(!v.field||x.field.split(' ').includes(v.field))
  &&(!v.type||x.type===v.type)&&(!c.eng||x.eng==='1')&&(!c.own||x.own==='1')&&(!c.knb||x.gov.includes('KNB'))&&(!c.saved||saved.includes(x.id));
  r.hidden=!ok;n+=ok}
 $('#count').textContent=n+(n===1?' campus':' campuses');$('.none').hidden=n>0;
 $('#reset').hidden=!(Object.values(v).some(Boolean)||Object.values(c).some(Boolean));
 $$('.map a').forEach(a=>a.classList.toggle('on',a.dataset.area===v.area));
}
paint();
if(rows.length){
 ids.forEach(i=>$('#'+i).addEventListener('input',run));boxes.forEach(i=>$('#'+i).addEventListener('change',run));
 const go=()=>$('#directory').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});
 $('#find').addEventListener('submit',e=>{e.preventDefault();$('#q').value=$('#hq').value;run();go()});
 const reset=()=>{ids.forEach(i=>$('#'+i).value='');boxes.forEach(i=>$('#'+i).checked=false);$('#hq').value='';run()};
 $('#reset').addEventListener('click',reset);$('#reset2').addEventListener('click',reset);
 $$('.map a').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();const s=$('#area');s.value=s.value===a.dataset.area?'':a.dataset.area;run();go()}));
 run();
}
}
