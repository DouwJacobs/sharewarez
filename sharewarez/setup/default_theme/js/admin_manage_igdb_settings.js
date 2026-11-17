document.addEventListener('DOMContentLoaded', () => {
    const root=document.querySelector('[data-integration-owner="metadata"]');if(!root)return;
    const field=id=>root.querySelector('#'+id);
    const pending=new Set();
    async function request(action) {
        if(pending.has(action))return;
        pending.add(action);
        const save=action==='save', igdb=action==='igdb';
        const button=field(save?'saveMetadataButton':igdb?'testIgdbButton':'testRawgButton');
        const result=field(save?'metadataSaveResult':igdb?'igdbTestResult':'rawgTestResult');
        const snapshot=window.IntegrationDrafts?.snapshot('metadata');
        const data=save?{igdb_client_id:field('igdb_client_id').value,igdb_client_secret:field('igdb_client_secret').value,rawg_api_key:field('rawg_api_key').value,rawg_enabled:field('rawg_enabled').checked,metadata_provider_order:field('metadata_provider_order').value.split(',')}:null;
        button.disabled=true;result.setAttribute('role','status');result.textContent=save?'Saving metadata providers…':'Testing saved connection…';
        try{
            const response=await fetch(save?'/admin/integrations/metadata/save':igdb?'/admin/test_igdb':'/admin/integrations/rawg/test',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),...(save?{body:JSON.stringify(data)}:{})});
            const payload=await response.json();
            if(!response.ok||payload.status!=='success')throw new Error(payload.message||'Metadata operation failed. Try again.');
            result.textContent=payload.message||(save?'Metadata providers saved.':'Saved connection test successful.');
            if(save)window.IntegrationDrafts?.ack('metadata',snapshot);
        }catch(error){result.setAttribute('role','alert');result.textContent=error.message||'Metadata operation failed. Try again.';}
        finally{pending.delete(action);button.disabled=false;}
    }
    window.saveMetadataSettings=()=>request('save');window.testIgdbSettings=()=>request('igdb');window.testRawgSettings=()=>request('rawg');
});
