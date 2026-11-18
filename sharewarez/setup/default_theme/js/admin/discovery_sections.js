document.addEventListener('DOMContentLoaded',()=>{
 const list=document.getElementById('discovery-sections-list'),status=document.getElementById('discoverySaveStatus');if(!list)return;
 const rows=()=>[...list.querySelectorAll('.section-item')];let confirmed=rows(),pending=false,sortable=null;
 const report=(text,failed=false)=>{status.setAttribute('role',failed?'alert':'status');status.textContent=text};
 function boundaries(){const items=rows();items.forEach((row,i)=>{row.querySelector('[data-move=up]').disabled=pending||i===0;row.querySelector('[data-move=down]').disabled=pending||i===items.length-1});}
 async function order(focused){
  if(pending)return;pending=true;sortable?.option('disabled',true);boundaries();report('Saving section order…');
  try{const response=await fetch('/admin/api/discovery_sections/order',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({sections:rows().map((row,index)=>({id:row.dataset.sectionId,order:index}))})});const data=await response.json();if(!response.ok||!data.success)throw Error(data.error||'Could not save section order.');confirmed=rows();report('Section order saved.');}
  catch(error){confirmed.forEach(row=>list.append(row));report(error.message,true);}
  finally{pending=false;sortable?.option('disabled',false);boundaries();if(focused){if(focused.disabled){const alternative=focused.parentElement.querySelector('button:not(:disabled)');(alternative||focused.closest('.section-item').querySelector('.drag-handle')).focus()}else focused.focus()}}
 }
 if(window.Sortable)sortable=new Sortable(list,{animation:matchMedia('(prefers-reduced-motion: reduce)').matches?0:150,handle:'.drag-handle',onEnd(){order(document.activeElement)}});
 list.addEventListener('click',event=>{const button=event.target.closest('[data-move]');if(!button||pending)return;const row=button.closest('.section-item');if(button.dataset.move==='up'&&row.previousElementSibling)list.insertBefore(row,row.previousElementSibling);else if(button.dataset.move==='down'&&row.nextElementSibling)list.insertBefore(row.nextElementSibling,row);order(button)});
 list.querySelectorAll('.section-visibility-toggle').forEach(toggle=>toggle.addEventListener('change',async()=>{
  const selected=toggle.checked;toggle.disabled=true;
  try{const response=await fetch('/admin/api/discovery_sections/visibility',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({section_id:toggle.dataset.sectionId,is_visible:selected})});const data=await response.json();if(!response.ok||!data.success)throw Error(data.error||'Could not save section visibility.');report('Section visibility saved.');}
  catch(error){toggle.checked=!selected;report(error.message,true)}finally{toggle.disabled=false}
 }));boundaries();
});
