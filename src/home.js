// Live inventory from the admin app (couch-drops-fast). Source of truth: /public/live.csv
// If a required column goes missing, the page shows a visible error instead of failing silently.
const CSV_URL = "{{inventory_csv}}";
const ADMIN = "{{admin_base}}";
const PHONE = "{{phone_e164}}";

function parseCSV(text){
  const rows=[];let row=[],field='',q=false;
  for(let i=0;i<text.length;i++){const c=text[i],n=text[i+1];
    if(q){if(c==='"'&&n==='"'){field+='"';i++;}else if(c==='"'){q=false;}else{field+=c;}}
    else{if(c==='"'){q=true;}else if(c===','){row.push(field);field='';}else if(c==='\n'){row.push(field);rows.push(row);row=[];field='';}else if(c!=='\r'){field+=c;}}}
  if(field.length||row.length){row.push(field);rows.push(row);}
  return rows;
}
const isUUID=id=>/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(id);
const fileId=u=>{const m=u.match(/[-\w]{25,}/);return m?m[0]:null;};
const imgUrl=id=>isUUID(id)?`${ADMIN}/img/${id}?w=1000`:`https://drive.google.com/thumbnail?id=${id}&sz=w1000`;
const fileList=c=>c?c.split(',').map(s=>s.trim()).filter(Boolean).map(fileId).filter(Boolean):[];
const esc=s=>String(s).replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));

// Same caption Dylan posts on Facebook/Instagram. Don't change the wording unless Dylan asks.
function buildCaption(title,price,dims,note){
  const p=String(price||'').replace(/\$/g,'').trim();const L=[];
  L.push('🛋️: '+title+(p?' - $'+p:''));L.push('');
  if(dims){L.push('📏 Dimensions: '+dims);L.push('');}
  if(note){L.push('📝: Things to note: '+note);L.push('');}
  L.push("⚡️First come, first served — grab this piece before it's gone!");
  L.push('📍 Pickup: Phenix City');L.push('');
  L.push('🚚 Delivery: $100 flat to Columbus, Phenix City, Smiths Station, or Fort Benning (+$25 per flight of stairs)');L.push('');
  L.push('💳 Zelle • Cash App • Apple Pay');L.push('(First payment locks it in 🔒)');L.push('');
  L.push('$50 rebate if you come to church this Sunday!');
  L.push('10:45 AM service at Church Of The Highlands (Columbus GA Conventions And Trade Center downtown)');
  return L.join('\n');
}

let ITEMS=[],currentFilter='available';
async function loadInventory(){
  try{
    const text=await (await fetch(CSV_URL+'&_='+Date.now())).text();
    const rows=parseCSV(text);const H=rows[0].map(h=>h.trim());const ix=n=>H.indexOf(n);
    const REQ=['Couch Title','Price ($)','Dimensions','Photos','Status','Timestamp','Things to note'];
    const missing=REQ.filter(c=>ix(c)===-1);
    if(missing.length){document.getElementById('resultCount').textContent='⚠️ Inventory data source misconfigured: missing '+missing.join(', ');console.error('[Inventory] missing',missing);return;}
    const iT=ix('Couch Title'),iN=ix('Things to note'),iP=ix('Price ($)'),iD=ix('Dimensions'),iPh=ix('Photos'),iV=ix('Video (optional)'),iS=ix('Status');
    ITEMS=rows.slice(1).filter(r=>r.length>1&&r[iT]).map(r=>({
      title:r[iT]||'Couch',desc:buildCaption(r[iT]||'Couch',r[iP]||'',r[iD]||'',r[iN]||''),
      price:(r[iP]||'').replace(/^\$/,''),photoIds:fileList(r[iPh]),videoIds:iV>-1?fileList(r[iV]):[],status:(r[iS]||'Available').trim()
    })).reverse();
    render();
  }catch(e){document.getElementById('resultCount').textContent='Could not load inventory right now. Check the Facebook group for the latest drops.';console.error(e);}
}
function render(){
  const grid=document.getElementById('grid'),empty=document.getElementById('emptyState');
  const list=currentFilter==='available'?ITEMS.filter(i=>i.status.toLowerCase()!=='sold'):ITEMS;
  document.getElementById('resultCount').textContent=list.length?`${list.length} couch${list.length===1?'':'es'}${currentFilter==='available'?' available':' total'}`:'No couches to show';
  grid.innerHTML='';empty.style.display=list.length?'none':'block';
  list.forEach(item=>{
    const sold=item.status.toLowerCase()==='sold';const th=item.photoIds[0]?imgUrl(item.photoIds[0]):'';
    const c=document.createElement('div');c.className='card';
    c.innerHTML=`<div class="thumb">${th?`<img src="${th}" loading="lazy" alt="${esc(item.title)}">`:'No photo yet'}
      <span class="badge ${sold?'':'available'}">${sold?'Sold':'Available'}</span>${item.price?`<span class="price-tag">$${esc(item.price)}</span>`:''}</div>
      <div class="body"><h3>${esc(item.title)}</h3><p>${esc(item.desc)}</p><div class="meta-row"><span>${item.photoIds.length} photo${item.photoIds.length===1?'':'s'}${item.videoIds.length?' · video':''}</span><span>View details →</span></div></div>`;
    c.addEventListener('click',()=>openModal(item));grid.appendChild(c);
  });
}
function openModal(item){
  const m=document.getElementById('modal');const sold=item.status.toLowerCase()==='sold';const n=item.photoIds.length;
  const imgs=n?item.photoIds.map(id=>`<img src="${imgUrl(id)}" alt="${esc(item.title)}">`).join(''):'';
  const vid=item.videoIds.length?(isUUID(item.videoIds[0])?`<video src="${ADMIN}/video/${item.videoIds[0]}" controls playsinline preload="metadata" style="width:100%;max-height:420px;border-radius:12px;margin-bottom:20px;background:#000"></video>`:`<iframe src="https://drive.google.com/file/d/${item.videoIds[0]}/preview" width="100%" height="360" style="border-radius:12px;margin-bottom:20px;border:none" allow="autoplay"></iframe>`):'';
  const multi=n>1;
  const sms=`sms:${PHONE}?&body=`+encodeURIComponent(`Hi Dylan! Is the ${item.title}${item.price?' ($'+item.price+')':''} still available?`);
  m.innerHTML=`<div class="close-btn" id="closeModal">✕</div>
    <div class="gallery-wrap"><div class="gallery" id="gs">${imgs}</div>
    ${multi?`<div class="gallery-counter" id="gc">1 / ${n}</div><div class="gallery-arrow prev" id="gp">‹</div><div class="gallery-arrow next" id="gn">›</div><div class="swipe-hint" id="sh">👉 Swipe for more photos</div>`:''}</div>
    ${multi?`<div class="gallery-dots" id="gd">${Array.from({length:n}).map((_,i)=>`<span class="${i?'':'active'}"></span>`).join('')}</div>`:''}
    <div class="content"><h2>${esc(item.title)}</h2>${item.price?`<div class="price">$${esc(item.price)}</div>`:''}
    <div class="boxtag" style="${sold?'border-color:var(--red);color:var(--red)':''}">${sold?'Sold':'Available now'}</div>
    <div class="desc">${esc(item.desc)}</div>${vid}
    <div class="actions">${sold?'':`<a class="btn sm" href="${sms}">Text Dylan</a><a class="btn sm" href="tel:${PHONE}">Call to purchase now</a>`}<a class="btn sm ghost" href="/pages/schedule-a-showing">Book a visit</a></div></div>`;
  document.getElementById('overlay').classList.add('open');
  document.getElementById('closeModal').onclick=closeModal;
  if(multi){const g=document.getElementById('gs'),dots=document.querySelectorAll('#gd span'),ct=document.getElementById('gc'),h=document.getElementById('sh');
    g.addEventListener('scroll',()=>{clearTimeout(g._t);g._t=setTimeout(()=>{const i=Math.round(g.scrollLeft/g.clientWidth);dots.forEach((d,j)=>d.classList.toggle('active',i===j));ct.textContent=`${i+1} / ${n}`;},60);if(h){h.style.animation='none';h.style.opacity='0';}});
    document.getElementById('gp').onclick=()=>g.scrollBy({left:-g.clientWidth,behavior:'smooth'});
    document.getElementById('gn').onclick=()=>g.scrollBy({left:g.clientWidth,behavior:'smooth'});}
}
function closeModal(){document.getElementById('overlay').classList.remove('open');}
document.getElementById('overlay').addEventListener('click',e=>{if(e.target.id==='overlay')closeModal();});
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{document.querySelectorAll('.chip').forEach(c=>c.classList.remove('active'));ch.classList.add('active');currentFilter=ch.dataset.filter;render();}));
loadInventory();setInterval(loadInventory,60000);

// Reviews (positive Facebook reviews via /api/reviews)
(async function(){
  try{
    const data=await (await fetch('/api/reviews?_='+Date.now())).json();
    const reviews=(data&&data.reviews?data.reviews:[]).filter(r=>r.text&&r.text.trim());
    if(!reviews.length)return;
    const car=document.getElementById('reviewCarousel'),dots=document.getElementById('reviewDots');
    car.innerHTML=reviews.map((r,i)=>`<div class="review-quote${i?'':' active'}">${esc(r.text)}<div class="review-badge">✓ Verified customer</div></div>`).join('');
    dots.innerHTML=reviews.map((r,i)=>`<span class="${i?'':'active'}" data-i="${i}"></span>`).join('');
    document.getElementById('reviewsSection').style.display='block';
    let cur=0;const qs=car.querySelectorAll('.review-quote'),ds=dots.querySelectorAll('span');
    const show=i=>{qs[cur].classList.remove('active');ds[cur].classList.remove('active');cur=i;qs[cur].classList.add('active');ds[cur].classList.add('active');};
    ds.forEach(d=>d.onclick=()=>show(+d.dataset.i));
    let sx=0;car.addEventListener('touchstart',e=>{sx=e.changedTouches[0].clientX},{passive:true});
    car.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40)show(dx<0?(cur+1)%qs.length:(cur-1+qs.length)%qs.length);},{passive:true});
    if(reviews.length>1)setInterval(()=>show((cur+1)%qs.length),6000);
  }catch(e){console.error('reviews',e);}
})();
