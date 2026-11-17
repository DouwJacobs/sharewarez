document.addEventListener('DOMContentLoaded', () => {
 const button=document.getElementById('test-webhook-btn');if(!button)return;
 button.addEventListener('click',async()=>{
  if(button.disabled)return;
  const result=document.getElementById('discordTestResult');
  const value=id=>document.getElementById(id).value;
  button.disabled=true;result.setAttribute('role','status');result.textContent='Sending test message using entered values…';
  try{const response=await fetch('/admin/test_discord_webhook',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({webhook_url:value('discord_webhook_url'),bot_name:value('discord_bot_name'),bot_avatar_url:value('discord_bot_avatar_url')})});const data=await response.json();if(!response.ok||!data.success)throw Error(data.message||'Webhook test failed.');result.textContent='Test message sent. Connection settings have not been saved.';}
  catch(error){result.setAttribute('role','alert');result.textContent=error.message;}
  finally{button.disabled=false;}
 });
});
