/* Category ownership is deliberately explicit; uploads and navigation are not settings. */
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('settingsForm');
    if (!form) return;
    const registry = {
        general:['allowUsersToInviteOthers','enableServerStatusFeature','enableNewsletterFeature','enableDeleteGameOnDisk','showPlayStatus','siteUrl'],
        scanning:['enableGameUpdates','updateFolderName','enableGameExtras','extrasFolderName','scanThreadCount','turboDownloadThreads','turboDownloadBatchSize','useTurboImageDownloads'],
        downloads:['maxConcurrentDownloadsPerUser','downloadBandwidthLimitMbps','defaultMonthlyDownloadQuotaGb','downloadQueueWaitSeconds','downloadRequestExpirationHours'],
        metadata:['enableHltbIntegration','hltbRateLimitDelay','useLocalMetadata','writeLocalMetadata','useLocalImages','localMetadataFilename'],
        interface:['showSystemLogo','showHelpButton','enableWebLinksOnDetailsPage','showVersion','showDiscovery','showFavorites','showTrailers','mobileNavOrder'],
        requests:['enableGameRequests','enableGameIssues','allowRequestNotes','allowRequestAnyEdition','maxActiveRequestsPerUser','autoFulfillTorrentRequests','torrentPreferLatestUpload','torrentCatalogueUrls','torrentDestinationLibraryUuid'],
        notifications:['notificationPolicy']
    };
    const labels = {general:'General',scanning:'Scanning',downloads:'Downloads',metadata:'Metadata',interface:'Interface',requests:'Community',notifications:'Notifications'};
    const saveLabels = {general:'Save general settings',scanning:'Save scanning settings',downloads:'Save download limits',metadata:'Save metadata settings',interface:'Save interface settings',requests:'Save community settings',notifications:'Save notification rules'};
    const dependencies = {updateFolderName:'enableGameUpdates',extrasFolderName:'enableGameExtras',turboDownloadThreads:'useTurboImageDownloads',turboDownloadBatchSize:'useTurboImageDownloads',hltbRateLimitDelay:'enableHltbIntegration'};
    const panels = [...form.querySelectorAll('[data-settings-panel]')];
    const tabs = [...form.querySelectorAll('[data-settings-target]')];
    const slots = [...form.querySelectorAll('.mobile-nav-slot')];
    const mobileItems = ['discover','library','requests','downloads','favorites'];
    const byId = id => document.getElementById(id);
    const current = JSON.parse(byId('currentSettings').textContent);
    const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
    const status = byId('settingsSavedNotification'), submit = byId('saveSettings'), discard = byId('discardSettings');
    const feedback = new Map();
    let active = null, pending = false, sourcePending = false;
    for (const keys of Object.values(registry)) for (const key of keys) {
        const input = byId(key);
        if (!input || !(key in current)) continue;
        if (input.type === 'checkbox') input.checked = current[key];
        else input.value = current[key] ?? '';
    }
    slots.forEach((slot,i) => {slot.value=(current.mobileNavOrder || mobileItems)[i];});
    function navOptions() {
        const selected = slots.map(slot => slot.value);
        slots.forEach(slot => [...slot.options].forEach(option => {option.disabled=option.value!==slot.value && selected.includes(option.value);}));
    }
    function values(section) {
        const result = {};
        for (const key of registry[section]) {
            if (key==='mobileNavOrder') {
                const selected=slots.map(slot=>slot.value);
                result[key]=selected.concat(mobileItems.filter(item=>!selected.includes(item)));
            } else if (key==='notificationPolicy') {
                const panel=panels.find(p=>p.dataset.settingsPanel===section);
                result[key]=Object.fromEntries([...panel.querySelectorAll('[data-notification-event]')].map(row=>[row.dataset.notificationEvent,Object.fromEntries([...row.querySelectorAll('[data-notification-channel]')].map(input=>[input.dataset.notificationChannel,input.checked]))]));
            } else {
                const input=byId(key);
                if (!input) continue;
                result[key]=input.type==='checkbox' ? input.checked : input.type==='number' && input.value.trim() && Number.isFinite(Number(input.value)) ? Number(input.value) : input.value;
            }
        }
        return result;
    }
    const baseline=new Map(panels.map(panel=>[panel.dataset.settingsPanel,values(panel.dataset.settingsPanel)]));
    function draft(section) {
        const patch={}, retained={};
        for (const [key,value] of Object.entries(values(section))) {
            if (same(value,baseline.get(section)[key])) continue;
            const parent=dependencies[key];
            (parent && !byId(parent).checked ? retained : patch)[key]=value;
        }
        return {patch,retained,dirty:Object.keys(patch).length>0,held:Object.keys(retained).length>0};
    }
    function refreshDisabledState() {
        for (const panel of panels) for (const input of panel.querySelectorAll('input,select,textarea,button')) {
            const dependency=dependencies[input.id];
            input.disabled=panel.dataset.settingsPanel!==active || !!(dependency && !byId(dependency).checked) || input.dataset.operationPending==='true';
        }
    }
    function render() {
        refreshDisabledState(); navOptions();
        for (const tab of tabs) {
            const section=tab.dataset.settingsTarget, state=draft(section);
            const marker=tab.querySelector('[data-settings-marker]');
            if (marker) marker.textContent=state.dirty?'Unsaved':state.held?'Retained draft':'';
        }
        const state=draft(active);
        submit.textContent=saveLabels[active]; submit.disabled=pending || !state.dirty;
        discard.disabled=pending || !(state.dirty || state.held);
        const notice=feedback.get(active);
        status.textContent=notice?.message || (state.dirty?'Unsaved changes in '+labels[active]:state.held?'Draft values retained for disabled options. Enable the option to save them, or discard changes.':'No unsaved changes');
        status.setAttribute('role',notice?.failed?'alert':'status');
        status.classList.toggle('settings-error',!!notice?.failed);
        document.dispatchEvent(new CustomEvent('settings:dirtychange'));
    }
    function activate(section, mode='replace') {
        const previous=active;
        active=registry[section] ? section : 'general';
        for (const panel of panels) {panel.hidden=panel.dataset.settingsPanel!==active;panel.classList.toggle('is-active',!panel.hidden);}
        for (const tab of tabs) {const chosen=tab.dataset.settingsTarget===active;tab.classList.toggle('is-active',chosen);tab.setAttribute('aria-selected',String(chosen));tab.tabIndex=chosen?0:-1;}
        const url=new URL(window.location.href);url.searchParams.set('section',active);url.hash='';
        if (mode==='push' && previous!==active) history.pushState(null,'',url);
        else if (mode==='replace' && url.href!==window.location.href) history.replaceState(null,'',url);
        render();document.dispatchEvent(new CustomEvent('settings:sectionchange',{detail:{section:active}}));
    }
    tabs.forEach((tab,i)=>{
        tab.addEventListener('click',()=>activate(tab.dataset.settingsTarget,'push'));
        tab.addEventListener('keydown',event=>{
            const index=event.key==='ArrowDown'?(i+1)%tabs.length:event.key==='ArrowUp'?(i+tabs.length-1)%tabs.length:event.key==='Home'?0:event.key==='End'?tabs.length-1:null;
            if(index!==null){event.preventDefault();tabs.forEach(t=>{t.tabIndex=-1;});tabs[index].tabIndex=0;tabs[index].focus();}
            if(event.key==='Enter'||event.key===' '){event.preventDefault();activate(tab.dataset.settingsTarget,'push');}
        });
    });
    const navigate=()=>{const url=new URL(window.location.href);activate(url.searchParams.has('section')?url.searchParams.get('section'):url.hash.slice(1)||document.querySelector('.server-settings-page').dataset.initialSettingsSection,'replace');};
    window.addEventListener('popstate',navigate);window.addEventListener('hashchange',navigate);
    form.addEventListener('input',()=>{feedback.delete(active);render();});
    form.addEventListener('change',()=>{feedback.delete(active);render();});
    document.addEventListener('settings:operationchange',render);
    window.addEventListener('beforeunload',event=>{
        if(pending || sourcePending || panels.some(p=>{const d=draft(p.dataset.settingsPanel);return d.dirty||d.held;}) || byId('torrentCatalogueFile')?.files.length){event.preventDefault();event.returnValue='';}
    });
    form.addEventListener('invalid',event=>{for(let parent=event.target.parentElement;parent&&parent!==form;parent=parent.parentElement)if(parent.tagName==='DETAILS')parent.open=true;event.target.focus();},true);
    discard.addEventListener('click',()=>{
        const state=draft(active);if(!(state.dirty||state.held)||pending || !window.confirm('Discard unsaved changes in '+labels[active]+'?'))return;
        for(const [key,value]of Object.entries(baseline.get(active))){
            if(key==='mobileNavOrder')slots.forEach((slot,i)=>{slot.value=value[i];});
            else if(key==='notificationPolicy'){for(const row of panels.find(p=>p.dataset.settingsPanel===active).querySelectorAll('[data-notification-event]'))for(const input of row.querySelectorAll('[data-notification-channel]'))input.checked=value[row.dataset.notificationEvent][input.dataset.notificationChannel];}
            else {const input=byId(key);if(input.type==='checkbox')input.checked=value;else input.value=value;}
        }
        feedback.delete(active);render();
    });
    form.addEventListener('submit',async event=>{
        event.preventDefault();if(pending)return;
        const section=active, changes=draft(section).patch;
        if(!Object.keys(changes).length)return;
        if(!form.reportValidity())return;
        pending=true;feedback.set(section,{message:'Saving '+labels[section]+'…'});render();
        try{
            const response=await fetch('/admin/settings',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({section,settings:changes})});
            const result=await response.json().catch(()=>({error:'Could not save changes. Try again.'}));
            if(!response.ok)throw new Error(Array.isArray(result.errors)?result.errors.join(' '):result.error||'Could not save changes. Try again.');
            baseline.set(section,{...baseline.get(section),...changes});
            const state=draft(section);
            const message=state.dirty?'Saved. You still have unsaved changes.':labels[section]+' saved';
            feedback.set(section,{message});
            if(active!==section)byId('settingsCompletion').textContent=labels[section]+' saved'+(state.dirty?'; newer changes remain unsaved.':'.');
        }catch(error){feedback.set(section,{message:error.message||'Could not save changes. Try again.',failed:true});}
        finally{pending=false;render();}
    });
    const testSources=byId('testTorrentCatalogues');
    testSources?.addEventListener('click',async()=>{
        if(sourcePending)return;sourcePending=true;testSources.dataset.operationPending='true';render();
        const result=byId('torrentCatalogueTestResult');result.textContent='Testing draft source URLs…';
        try{const response=await fetch('/admin/torrent-catalogues/test',{method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({urls:byId('torrentCatalogueUrls').value})});const data=await response.json();if(!response.ok)throw new Error(data.error||'Could not check sources.');result.textContent=data.results.map(item=>item.message).join(' ');}catch(error){result.textContent=error.message;}
        finally{sourcePending=false;testSources.dataset.operationPending='false';render();}
    });
    navigate();
});
