document.addEventListener('DOMContentLoaded',()=>{
 const form=document.getElementById('discordNotificationForm');if(!form)return;
 const input=document.getElementById('discordNotifyManualTrigger'),button=form.querySelector('[type=submit]'),result=document.getElementById('discordManualResult');
 const current=JSON.parse(document.getElementById('currentSettings').textContent);if(current.discordNotifyManualTrigger!==undefined)input.checked=current.discordNotifyManualTrigger;
 form.addEventListener('submit',async event=>{
  event.preventDefault();if(button.disabled)return;
  const snapshot=window.IntegrationDrafts?.snapshot('discord-manual'),value=input.checked;
  button.disabled=true;result.setAttribute('role','status');result.textContent='Saving manual game notifications…';
  try{const response=await fetch('/admin/discord_notifications',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({discordNotifyManualTrigger:value})});const data=await response.json();if(!response.ok||!data.success)throw Error(data.message||'Could not save manual game notifications.');result.textContent='Manual game notifications saved.';window.IntegrationDrafts?.ack('discord-manual',snapshot);}
  catch(error){result.setAttribute('role','alert');result.textContent=error.message;}
  finally{button.disabled=false;}
 });
});
