document.addEventListener('DOMContentLoaded',()=>{
 const root=document.querySelector('.webhook-workspace');if(!root)return;
 const get=selector=>root.querySelector(selector),editor=get('[data-webhook-editor]'),id=get('[data-webhook-id]'),name=get('[data-webhook-name]'),url=get('[data-webhook-url]'),enabled=get('[data-webhook-enabled]'),checks=[...root.querySelectorAll('[data-webhook-event]')],add=get('[data-webhook-new]'),result=get('[data-webhook-result]');
 let trigger=add,pending=false;
 const announce=(message,failed=false)=>{result.setAttribute('role',failed?'alert':'status');result.textContent=message;};
 const request=async(path,payload={})=>{const response=await fetch(path,{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify(payload)});const data=await response.json();if(!response.ok)throw Error(data.error||'Webhook operation failed.');return data;};
 const refresh=async()=>{
  const response=await fetch('/admin/integrations',{headers:{'X-Requested-With':'XMLHttpRequest'}});if(!response.ok)throw Error('Saved, but the list could not refresh. Reload to see the latest records.');
  const fragment=new DOMParser().parseFromString(await response.text(),'text/html');
  for(const selector of ['.webhook-endpoints','.webhook-history']){const replacement=fragment.querySelector(selector);if(replacement){const previous=get(selector),wasOpen=previous.open;previous.replaceWith(replacement);if(wasOpen)replacement.open=true;}}
 };
 const close=()=>{editor.hidden=true;add.hidden=false;window.IntegrationDrafts?.ack('webhook-editor');if(trigger?.isConnected)trigger.focus();else add.focus();};
 const open=(record,button)=>{
  trigger=button;id.value=record?.dataset.id||'';name.value=record?.dataset.name||'';url.value='';enabled.checked=record?record.dataset.enabled==='true':true;
  const events=record?JSON.parse(record.dataset.events||'[]'):[];checks.forEach(check=>{check.checked=events.includes(check.value)});
  editor.hidden=false;add.hidden=true;get('[data-webhook-editor-title]').textContent=record?'Edit endpoint':'Add endpoint';window.IntegrationDrafts?.ack('webhook-editor');name.focus();
 };
 const secret=value=>{get('[data-webhook-secret-value]').textContent=value;get('[data-webhook-secret]').hidden=false;};
 root.addEventListener('click',async event=>{
  const button=event.target.closest('button');if(!button||!root.contains(button)||pending)return;
  const record=button.closest('[data-webhook-record]');
  if(button.matches('[data-webhook-new]')){open(null,button);return;}
  if(button.matches('[data-webhook-edit]')){open(record,button);return;}
  if(button.matches('[data-webhook-cancel]')){close();return;}
  const action=button.matches('[data-webhook-save]')?'save':button.matches('[data-webhook-test]')?'test':button.matches('[data-webhook-rotate]')?'rotate-secret':button.matches('[data-webhook-delete]')?'delete':button.matches('[data-webhook-retry]')?'retry':null;
  if(!action)return;
  if(action==='delete'&&!confirm(`Delete ${record.dataset.name}?`))return;
  pending=true;button.disabled=true;
  try{
   if(action==='save'){
    const snapshot=window.IntegrationDrafts?.snapshot('webhook-editor');
    const data=await request(id.value?`/admin/integrations/webhooks/${id.value}`:'/admin/integrations/webhooks',{name:name.value,url:url.value,enabled:enabled.checked,events:checks.filter(c=>c.checked).map(c=>c.value)});
    if(data.secret)secret(data.secret);
    // Preserve a newer editor draft while acknowledging only the submitted version.
    window.IntegrationDrafts?.ack('webhook-editor',snapshot);
    if(!window.IntegrationDrafts?.dirty('webhook-editor'))close();
    await refresh();announce('Endpoint saved.');
   }else{
    const data=await request(action==='retry'?`/admin/integrations/webhook-deliveries/${button.dataset.webhookRetry}/retry`:`/admin/integrations/webhooks/${record.dataset.id}/${action}`);
    if(data.secret)secret(data.secret);
    await refresh();
    if(action==='test'||action==='retry')get('.webhook-history').open=true;
    announce(action==='test'?'Test delivery queued.':action==='retry'?'Delivery retry queued.':action==='delete'?'Endpoint deleted.':'Signing secret rotated. Copy the new secret now.');
   }
  }catch(error){announce(error.message,true);}
  finally{pending=false;if(button.isConnected)button.disabled=false;}
 });
});
