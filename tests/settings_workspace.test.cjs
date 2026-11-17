const {test}=require('node:test'),assert=require('node:assert/strict');
const {harness}=require('./settings_workspace_harness.cjs');
test('scoped zero patch preserves other category draft and discard is scoped',async()=>{
 const h=harness();await h.input('siteUrl','https://draft.test');await h.input('downloadBandwidthLimitMbps','0');await h.save();assert.deepEqual(h.calls,[{section:'downloads',settings:{downloadBandwidthLimitMbps:0}}]);await h.click('general');assert.match(h.status.textContent,/Unsaved/);await h.discardCurrent();assert.equal(h.fields.siteUrl.value,'https://old.test');assert.equal(h.fields.downloadBandwidthLimitMbps.value,'0');
});
test('one in-flight request acknowledges submitted values only',async()=>{
 const h=harness();let release;h.respond=()=>new Promise(r=>{release=r});await h.input('downloadBandwidthLimitMbps','2');const saving=h.save();await h.save();assert.equal(h.calls.length,1);await h.input('downloadBandwidthLimitMbps','3');release({ok:true,json:async()=>({})});await saving;assert.match(h.status.textContent,/still have unsaved/);assert.equal(h.submit.disabled,false);
});
test('completion after switching names original category',async()=>{
 const h=harness();let release;h.respond=()=>new Promise(r=>{release=r});await h.input('downloadQueueWaitSeconds','0');const saving=h.save();await h.click('general');release({ok:true,json:async()=>({})});await saving;assert.match(h.completion.textContent,/Downloads saved/);assert.doesNotMatch(h.status.textContent,/saved$/);
});
test('network, non-JSON and backend failures retain draft and allow retry',async()=>{
 for(const respond of [async()=>{throw Error('Offline')},async()=>({ok:false,json:async()=>{throw Error('HTML')}}),async()=>({ok:false,json:async()=>({errors:['Invalid value']})})]){const h=harness();h.respond=respond;await h.input('downloadQueueWaitSeconds','0');await h.save();assert.equal(h.status.role,'alert');assert.equal(h.submit.disabled,false);h.respond=async()=>({ok:true,json:async()=>({})});await h.save();assert.deepEqual(h.calls[0],h.calls[1]);assert.equal(h.submit.disabled,true);}
});
test('dependency retains drafts, omits them from patches and restores after enabling',async()=>{
 const h=harness();await h.click('scanning');await h.input('updateFolderName','Draft folder');await h.input('enableGameUpdates',false);await h.save();assert.deepEqual(h.calls[0].settings,{enableGameUpdates:false});assert.equal(h.fields.updateFolderName.disabled,true);assert.match(h.status.textContent,/saved/);await h.click('general');await h.click('scanning');assert.equal(h.submit.disabled,true);assert.equal(h.discard.disabled,false);await h.input('enableGameUpdates',true);assert.equal(h.fields.updateFolderName.value,'Draft folder');await h.save();assert.equal(h.calls[1].settings.updateFolderName,'Draft folder');
});
test('history does not push and unknown query wins over legacy fragment',async()=>{
 const h=harness();await h.click('general');assert.equal(h.history.length,1);await h.navigate('?section=downloads');assert.equal(h.fields.siteUrl.disabled,true);assert.equal(h.history.length,1);await h.navigate('?section=unknown#downloads');assert.equal(h.fields.siteUrl.disabled,false);assert.equal(h.url.searchParams.get('section'),'general');
});
test('upload pending survives switches and completion while inactive',async()=>{
 const h=harness();await h.click('requests');await h.operation('torrentCatalogueFile',true);await h.click('general');await h.click('requests');assert.equal(h.fields.torrentCatalogueFile.disabled,true);await h.click('general');await h.operation('torrentCatalogueFile',false);assert.equal(h.fields.torrentCatalogueFile.disabled,true);await h.click('requests');assert.equal(h.fields.torrentCatalogueFile.disabled,false);
});
