(function(){
 const key='kcd_cart';
 function getCart(){
  try {
   const raw=JSON.parse(sessionStorage.getItem(key)||'[]');
   if(!Array.isArray(raw)) return [];
   return raw.filter(x=>x&&Number.isInteger(Number(x.id))&&Number.isFinite(Number(x.price))&&Number(x.price)>=0&&Number.isInteger(Number(x.qty))&&Number(x.qty)>0&&Number(x.qty)<=30)
    .map(x=>({id:Number(x.id),name:String(x.name||'Menu item').slice(0,140),price:Number(x.price),qty:Number(x.qty)}));
  } catch(e){return []}
 }
 function saveCart(c){try{sessionStorage.setItem(key,JSON.stringify(c))}catch(e){} renderCart()}
 function renderCart(){
  const c=getCart(),count=c.reduce((s,x)=>s+x.qty,0),total=c.reduce((s,x)=>s+x.qty*x.price,0);
  const badge=document.getElementById('header-cart-count');if(badge)badge.textContent=count;
  // The old sticky bottom cart strip is intentionally removed. Cart data and the header badge remain active.
 }
 document.querySelectorAll('.add-cart').forEach(btn=>btn.addEventListener('click',()=>{
  const c=getCart(),id=Number(btn.dataset.id),price=Number(btn.dataset.price);let item=c.find(x=>x.id===id);
  if(!Number.isInteger(id)||!Number.isFinite(price)||price<0)return;
  if(item){if(item.qty>=30)return;item.qty++}else c.push({id,name:String(btn.dataset.name||'Menu item'),price,qty:1});
  saveCart(c);const old=btn.textContent;btn.textContent='Added ✓';btn.disabled=true;
  window.setTimeout(()=>{btn.textContent=old;btn.disabled=false},800);
 }));
 window.goCheckout=function(e){const c=getCart();if(!c.length){e.preventDefault();return false}try{sessionStorage.setItem(key,JSON.stringify(c))}catch(err){e.preventDefault();return false}return true};
 renderCart();
})();
