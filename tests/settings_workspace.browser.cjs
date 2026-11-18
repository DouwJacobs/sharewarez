/* Run against tests.settings_workspace_preview only (never a real installation):
 * UI_AUDIT_BASE_URL=http://localhost:5019 UI_AUDIT_SCREENSHOTS=... \
 * PLAYWRIGHT_MODULE=/path/to/playwright node tests/settings_workspace.browser.cjs
 * The fixture uses a separate PostgreSQL database and does not run a worker.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.UI_AUDIT_BASE_URL, out = process.env.UI_AUDIT_SCREENSHOTS;
if (!base || !out || !/localhost:5019|127\.0\.0\.1:5019/.test(base)) throw Error('Use the isolated settings preview on port 5019');
fs.mkdirSync(out, {recursive:true});
const results = [], matrix = [];
const savedUrl = 'https://saved.settings.invalid/' + Date.now();
const light = ':root{--theme-text-primary:#17202b;--theme-text-secondary:#384454;--theme-text-muted:#384454;--theme-card-top:#ffffff;--theme-card-bottom:#edf1f7;--theme-panel-bg:#f4f6fa;--theme-card-background:#f4f6fa;--theme-input-bg:#fff;--theme-border-color:#8995a5;--theme-accent:#254ca0;--theme-accent-color:#254ca0;--theme-accent-rgb:37,76,160;--theme-accent-soft-rgb:37,76,160;--theme-color-scheme:light;--semantic-danger:#a61930;--text-muted:#384454;--text-white:#17202b;--text-color:#17202b;--input-text-color:#17202b;--input-bg:#fff;--btn-secondary:#e1e6ef;}body{background:#e8edf5!important;color:#17202b}';
(async () => {
 const browser = await chromium.launch({channel:'chrome',headless:true});
 const context = await browser.newContext({serviceWorkers:'block',viewport:{width:1440,height:1000}});
 const page = await context.newPage();
 const errors = [];
 page.on('pageerror', error => errors.push(error.message));
 page.on('dialog', dialog => dialog.accept());
 const go = async route => { const response=await page.goto(base+route); if(response) assert.equal(response.status(),200,route); await page.waitForTimeout(350); };
 const section = async name => { await page.locator(`[data-settings-target="${name}"]`).click(); };
 const run = async (id, action) => { await action(); results.push(id); console.log('PASS '+id); };
 try {
  await go('/_preview/session');
  if(process.env.UI_AUDIT_MATRIX_ONLY !== '1') {
  await run('B01/B02 scoped actual save; hidden invalid draft',async()=>{
   await page.locator('#siteUrl').fill('https://unsaved.settings.invalid');
   await section('scanning');await page.locator('[data-settings-panel=scanning] details').first().evaluate(e=>e.open=true);await page.locator('#scanThreadCount').fill('99');
   await section('downloads');await page.locator('#downloadBandwidthLimitMbps').fill('2');
   await Promise.all([page.waitForResponse(r=>r.request().method()==='POST'&&new URL(r.url()).pathname==='/admin/settings'),page.locator('#saveSettings').click()]);
   await page.locator('#downloadBandwidthLimitMbps').fill('0');
   const request=page.waitForRequest(r=>r.method()==='POST'&&new URL(r.url()).pathname==='/admin/settings');
   await page.locator('#saveSettings').click();assert.deepEqual((await request).postDataJSON(),{section:'downloads',settings:{downloadBandwidthLimitMbps:0}});
   await page.waitForFunction(()=>document.querySelector('#settingsSavedNotification').textContent==='Downloads saved');
   await section('general');assert.equal(await page.locator('#siteUrl').inputValue(),'https://unsaved.settings.invalid');
   await section('scanning');assert.equal(await page.locator('#scanThreadCount').inputValue(),'99');
  });
  await run('B03 native validation opens collapsed disclosure',async()=>{
   await page.locator('[data-settings-panel=scanning] details').first().evaluate(e=>e.open=false);
   let posts=0;const listener=r=>{if(r.method()==='POST'&&r.url().endsWith('/admin/settings'))posts++};page.on('request',listener);
   await page.locator('#saveSettings').click();assert.equal(await page.locator('[data-settings-panel=scanning] details').first().getAttribute('open'),'');assert.equal(await page.locator('#scanThreadCount').evaluate(e=>e===document.activeElement),true);assert.equal(posts,0);page.off('request',listener);
   await page.locator('#discardSettings').click();
  });
  await run('B04/B05 pending save, newer edit and category switch',async()=>{
   await section('downloads');await page.locator('#downloadQueueWaitSeconds').fill('4');let release, count=0;
   await page.route('**/admin/settings',async route=>{if(route.request().method()!=='POST')return route.continue();count++;await new Promise(resolve=>release=resolve);await route.fulfill({json:{message:'Saved'},status:200})});
   await page.locator('#saveSettings').click();await page.waitForFunction(()=>document.querySelector('#saveSettings').disabled);assert.equal(count,1);
   await page.locator('#downloadQueueWaitSeconds').fill('5');await section('general');release();await page.waitForFunction(()=>document.querySelector('#settingsCompletion').textContent.includes('Downloads saved'));assert.match(await page.locator('#settingsSavedNotification').textContent(),/General/);
   await section('downloads');assert.match(await page.locator('#settingsSavedNotification').textContent(),/still have unsaved/);await page.unroute('**/admin/settings');
  });
  await run('B06 failure retains draft and retry succeeds',async()=>{
   await page.route('**/admin/settings',route=>route.request().method()==='POST'?route.fulfill({status:500,contentType:'text/html',body:'failure'}):route.continue());
   await page.locator('#saveSettings').click();await page.waitForFunction(()=>document.querySelector('#settingsSavedNotification').getAttribute('role')==='alert');assert.equal(await page.locator('#saveSettings').isEnabled(),true);assert.equal(await page.locator('#downloadQueueWaitSeconds').inputValue(),'5');await page.unroute('**/admin/settings');
   await page.locator('#saveSettings').click();await page.waitForFunction(()=>document.querySelector('#settingsSavedNotification').textContent==='Downloads saved');
  });
  await run('B07/B08 discard and history synchronize picker',async()=>{
   await section('general');await page.locator('#discardSettings').click();assert.notEqual(await page.locator('#siteUrl').inputValue(),'https://unsaved.settings.invalid');
   await section('downloads');await page.goBack();assert.equal(await page.locator('[data-settings-panel=general]').isVisible(),true);
   assert.equal(await page.locator('.admin-tab-select').inputValue(),'0');await page.goForward();assert.equal(await page.locator('.admin-tab-select').inputValue(),'2');
   await go('/admin/settings?section=unknown#downloads');assert.equal(await page.locator('[data-settings-panel=general]').isVisible(),true);
   await go('/admin/settings#requests');assert.equal(await page.locator('[data-settings-panel=requests]').isVisible(),true);
  });
  await run('B09 retained dependency drafts',async()=>{
   await section('scanning');await page.locator('#enableGameUpdates').check();await page.locator('#updateFolderName').fill('Retained updates');await page.locator('#enableGameUpdates').uncheck();await section('general');await section('scanning');assert.equal(await page.locator('#updateFolderName').isDisabled(),true);assert.equal(await page.locator('#updateFolderName').inputValue(),'Retained updates');await page.locator('#discardSettings').click();
  });
  await run('B10/B11/B12 upload is immediate and pending survives switching',async()=>{
   await section('requests');await page.locator('#torrentCatalogueFile').setInputFiles({name:'settings-catalogue.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify({name:'Settings preview catalogue',downloads:[{title:'Settings Preview Game',uris:['magnet:?xt=urn:btih:0123456789012345678901234567890123456789'],uploadDate:'2026-11-17T00:00:00Z',fileSize:'1 GB'}]}))});
   await page.locator('#allowRequestNotes').evaluate(e=>{e.checked=!e.checked;e.dispatchEvent(new Event('change',{bubbles:true}))});
   const request=page.waitForRequest(r=>r.method()==='POST'&&r.url().endsWith('/admin/settings'));await page.locator('#saveSettings').click();assert.equal('torrentCatalogueFile' in (await request).postDataJSON().settings,false);
   let release;await page.route('**/admin/torrent-catalogues/upload',async route=>{await new Promise(r=>release=r);await route.continue()});await page.locator('#uploadTorrentCatalogue').click();await section('general');await section('requests');assert.equal(await page.locator('#uploadTorrentCatalogue').isDisabled(),true);release();await page.waitForFunction(()=>!document.querySelector('#uploadTorrentCatalogue').disabled);await page.unroute('**/admin/torrent-catalogues/upload');
   assert.match(await page.locator('#torrentCatalogueUploadResult').textContent(),/uploaded|saved/i);
   await page.locator('#removeTorrentCatalogue').click();await page.waitForFunction(()=>document.querySelector('#removeTorrentCatalogue').hidden);
  });
  await run('B13 source test uses draft URLs without saving',async()=>{
   await page.locator('#torrentCatalogueUrls').fill('https://draft.example.invalid/catalogue.json');let payload;
   await page.route('**/admin/torrent-catalogues/test',async route=>{payload=route.request().postDataJSON();await route.fulfill({json:{results:[{message:'Controlled test result'}]}})});await page.locator('#testTorrentCatalogues').click();await page.waitForFunction(()=>document.querySelector('#torrentCatalogueTestResult').textContent==='Controlled test result');assert.equal(payload.urls,'https://draft.example.invalid/catalogue.json');assert.equal(await page.locator('#saveSettings').isEnabled(),true);await page.unroute('**/admin/torrent-catalogues/test');await page.locator('#discardSettings').click();
  });
  await run('B14 actual stale tabs merge independent category patches',async()=>{
   const second=await context.newPage();second.on('dialog',d=>d.accept());await second.goto(base+'/admin/settings?section=downloads');await go('/admin/settings?section=general');await page.locator('#siteUrl').fill(savedUrl);await page.locator('#saveSettings').click();await page.waitForFunction(()=>document.querySelector('#settingsSavedNotification').textContent==='General saved');
   await second.locator('#downloadBandwidthLimitMbps').fill('1.5');await second.locator('#saveSettings').click();await second.waitForFunction(()=>document.querySelector('#settingsSavedNotification').textContent==='Downloads saved');await second.close();await page.reload();assert.equal(await page.locator('#siteUrl').inputValue(),savedUrl);await section('downloads');assert.equal(await page.locator('#downloadBandwidthLimitMbps').inputValue(),'1.5');
  });
  await run('B15/B16/B17 service endpoints, aliases, secret retention and drafts',async()=>{
   await go('/admin/integrations#smtp');assert.equal(await page.locator('#email').isVisible(),true);await page.locator('#smtp_server').fill('smtp.draft.invalid');
   await page.route('**/admin/smtp_test',route=>route.fulfill({json:{success:false,message:'Controlled SMTP failure'}}));await page.locator('#testSmtpButton').click();await page.waitForFunction(()=>document.querySelector('#testResults').textContent==='Controlled SMTP failure');assert.equal(await page.locator('#testIgdbButton').isDisabled(),false);
   await page.locator('#igdb-tab').click();await page.locator('#igdb_client_id').fill('draft-client-identifier-1234');await page.route('**/admin/test_igdb',route=>route.fulfill({json:{status:'success',message:'Controlled IGDB success'}}));await page.locator('#testIgdbButton').click();await page.waitForFunction(()=>document.querySelector('#igdbTestResult').textContent==='Controlled IGDB success');await page.waitForTimeout(2200);assert.equal(await page.locator('#igdb_client_id').inputValue(),'draft-client-identifier-1234');
   await page.route('**/admin/integrations/rawg/test',route=>route.fulfill({json:{status:'error',message:'Controlled RAWG failure'}}));await page.locator('#testRawgButton').click();await page.waitForFunction(()=>document.querySelector('#rawgTestResult').textContent==='Controlled RAWG failure');assert.equal(await page.locator('#rawg_api_key').inputValue(),'');
   await page.locator('#discord-tab').click();await page.locator('#discord_webhook_url').fill('https://discord.com/api/webhooks/preview/preview');let draft;
   await page.route('**/admin/test_discord_webhook',route=>{draft=route.request().postDataJSON();return route.fulfill({json:{success:true}})});await page.locator('#test-webhook-btn').click();await page.waitForFunction(()=>document.querySelector('#discordTestResult').textContent.includes('Test message sent'));assert.equal(draft.webhook_url,'https://discord.com/api/webhooks/preview/preview');assert.equal(await page.locator('#test-webhook-btn').count(),1);
   await page.locator('#email-tab').click();assert.equal(await page.locator('#smtp_server').inputValue(),'smtp.draft.invalid');
   for(const path of ['**/admin/smtp_test','**/admin/test_igdb','**/admin/integrations/rawg/test','**/admin/test_discord_webhook'])await page.unroute(path);
  });
  // Reload intentionally discards integration drafts after the unload warning.
  await go('/admin/integrations#webhooks');
  await run('B18 webhook edit/cancel and real endpoint lifecycle',async()=>{
   await page.locator('[data-webhook-new]').click();assert.equal(await page.locator('[data-webhook-new]').isHidden(),true);await page.locator('[data-webhook-cancel]').click();assert.equal(await page.locator('[data-webhook-new]').evaluate(e=>e===document.activeElement),true);
   await page.locator('[data-webhook-new]').click();await page.locator('#webhook-name').fill('Settings preview endpoint');await page.locator('#webhook-url').fill('https://example.com/settings-preview-hook');await page.locator('[data-webhook-event]').first().check();await page.locator('[data-webhook-save]').click();await page.waitForFunction(()=>document.querySelector('[data-webhook-result]').textContent==='Endpoint saved.');assert.equal(await page.locator('[data-webhook-secret]').isVisible(),true);
   const row=page.locator('[data-webhook-record]').filter({hasText:'Settings preview endpoint'});await row.locator('[data-webhook-test]').click();await page.waitForFunction(()=>document.querySelector('.webhook-history').open);assert.equal(await page.locator('[data-webhook-secret]').isVisible(),true);await row.locator('[data-webhook-rotate]').click();await page.waitForFunction(()=>document.querySelector('[data-webhook-result]').textContent.includes('rotated'));
   await row.locator('[data-webhook-delete]').click();await page.waitForFunction(()=>document.querySelector('[data-webhook-result]').textContent==='Endpoint deleted.');
  });
  await run('B20 personal settings save returns to Preferences',async()=>{
   await go('/settings_panel?return_to=preferences');const form=page.locator('#preferencesForm');await form.locator('[name=items_per_page]').selectOption('50');await Promise.all([page.waitForNavigation(),form.locator('[type=submit]').click()]);await go('/settings_panel?return_to=preferences');assert.equal(await page.locator('[name=items_per_page]').inputValue(),'50');await page.getByRole('link',{name:'Account',exact:true}).click();assert.match(page.url(),/#preferences$/);
  });
  }
  const routes=['/admin/branding','/admin/themes','/admin/themes/builder','/admin/attract_mode_settings','/admin/discovery_sections','/admin/email-templates','/admin/download-cache','/admin/scan_management','/admin/library/add','/admin/manage_invites','/admin/whitelist','/settings_panel','/settings_profile_view','/settings_profile_edit','/settings_password'];
  const categories=['general','scanning','downloads','metadata','interface','requests','notifications'].map(s=>'/admin/settings?section='+s);
  const integrations=['email','igdb','discord','webhooks'].map(s=>'/admin/integrations#'+s);
  if(process.env.UI_AUDIT_SKIP_MATRIX!=='1')for(const theme of ['default','Ember','light'])for(const width of [1440,1024,390,320]){
   await page.setViewportSize({width,height:width<760?844:1000});await go('/_preview/session?theme='+(theme==='light'?'default':theme));
   for(const [index,route] of [...categories,...integrations,...routes].entries()){
    await go(route);if(theme==='light')await page.addStyleTag({content:light});
    const data=await page.evaluate(()=>{
     const visible=e=>e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden';
     return {client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,h1:document.querySelectorAll('h1').length,small:[...document.querySelectorAll('main .btn,main input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=color]):not([type=range]):not([type=hidden]),main select:not([multiple])')].filter(e=>visible(e)&&!e.closest('#themeBuilderPreview,.request-search-wrap')&&e.getBoundingClientRect().height<(innerWidth<=760?43:41)).map(e=>({id:e.id,text:e.textContent.trim().slice(0,40),height:e.getBoundingClientRect().height})),activeTheme:document.documentElement.dataset.theme};
    });
    const item={theme,width,route,...data};matrix.push(item);
    if(data.scroll>data.client+1||data.h1!==1||data.small.length)console.log('MATRIX '+JSON.stringify(item));
    if(width===390||width===1440)await page.screenshot({path:`${out}/${theme}-${width}-${index}.png`,fullPage:true});
   }
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(out+'/results.json',JSON.stringify({results,matrix,errors},null,2));
  assert.equal(matrix.filter(r=>r.scroll>r.client+1||r.h1!==1||r.small.length).length,0,'Inspect matrix results');
  console.log(`Completed ${results.length} behavioral groups and ${matrix.length} viewport/theme routes`);
 } finally { await page.setViewportSize({width:1440,height:1000}); await browser.close(); fs.writeFileSync(out+'/results.json',JSON.stringify({results,matrix,errors},null,2)); }
})().catch(error=>{console.error(error);process.exitCode=1});
