document.addEventListener('DOMContentLoaded',()=>{
 document.querySelectorAll('[data-admin-view-nav]').forEach((nav,index)=>{
  const wrapper=document.createElement('div');wrapper.className='admin-view-select';const label=document.createElement('label'),select=document.createElement('select');select.id='adminViewSelect-'+index;select.className='form-select';label.htmlFor=select.id;label.textContent=nav.dataset.viewLabel;
  nav.querySelectorAll('a').forEach(link=>{const option=document.createElement('option');option.value=link.href;option.textContent=link.textContent.trim();option.selected=link.getAttribute('aria-current')==='page';select.append(option)});
  select.addEventListener('change',()=>location.assign(select.value));wrapper.append(label,select);nav.before(wrapper);nav.classList.add('has-view-select');
 });
 document.querySelectorAll('.jobs-admin-shell .job-actions form,.jobs-admin-shell .job-bulk-actions').forEach(form=>form.addEventListener('submit',event=>{
  if(event.defaultPrevented)return;if(form.dataset.pending==='true'){event.preventDefault();return}form.dataset.pending='true';form.querySelectorAll('[type=submit]').forEach(button=>{button.disabled=true});
 }));
 window.addEventListener('pageshow',()=>document.querySelectorAll('.jobs-admin-shell form[data-pending]').forEach(form=>{delete form.dataset.pending;form.querySelectorAll('[type=submit]').forEach(button=>{button.disabled=false})}));
});
