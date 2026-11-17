document.addEventListener('DOMContentLoaded', () => {
    const root=document.querySelector('[data-integration-owner="email"]');
    if(!root)return;
    const field=id=>root.querySelector('#'+id), save=field('saveSmtpButton'),test=field('testSmtpButton'),result=field('testResults');
    let pending=false;
    async function request(testing) {
        if(pending)return;
        const snapshot=window.IntegrationDrafts?.snapshot('email');
        const payload=Object.fromEntries(['smtp_enabled','smtp_server','smtp_port','smtp_username','smtp_password','smtp_use_tls','smtp_default_sender'].map(id=>[id,field(id).type==='checkbox'?field(id).checked:field(id).value]));
        pending=true;save.disabled=test.disabled=true;
        result.setAttribute('role','status');result.textContent=testing?'Testing saved connection…':'Saving email settings…';
        try{
            const response=await fetch(testing?'/admin/smtp_test':'/admin/smtp_settings',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),...(!testing?{body:JSON.stringify(payload)}:{})});
            const data=await response.json();
            if(!response.ok || !(testing?data.success:data.status==='success'))throw new Error(data.message||'Email operation failed. Try again.');
            result.textContent=testing?'Saved SMTP connection test successful.':'Email settings saved.';
            if(!testing)window.IntegrationDrafts?.ack('email',snapshot);
        }catch(error){result.setAttribute('role','alert');result.textContent=error.message||'Email operation failed. Try again.';}
        finally{pending=false;save.disabled=test.disabled=false;}
    }
    window.saveSmtpSettings=()=>request(false);
    window.testSmtpSettings=()=>request(true);
});
