/* Controlled snapshots against tests.settings_workspace_preview; no worker or download runs. */
const assert=require('node:assert/strict'),fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base=process.env.UI_AUDIT_BASE_URL,out=process.env.UI_AUDIT_SCREENSHOTS;
if(!base||!out||!/localhost:5019|127\.0\.0\.1:5019/.test(base))throw Error('Use the isolated port-5019 fixture');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true}),page=await browser.newPage({viewport:{width:390,height:844},serviceWorkers:'block'}),checks=[],errors=[];
 page.on('pageerror',error=>errors.push(error.message));page.on('dialog',dialog=>dialog.accept());
 const go=async path=>{const r=await page.goto(base+path,{waitUntil:'domcontentloaded'});assert.equal(r.status(),200,path);await page.waitForTimeout(250)};
 try{
  await go('/_preview/session');
  const liveSource=fs.readFileSync(require('node:path').join(__dirname,'../sharewarez/setup/default_theme/js/download_live.js'),'utf8');
  await page.route('**/js/download_live.js*',route=>route.fulfill({status:200,contentType:'text/javascript',body:liveSource+'\nwindow.DownloadLive.connect = options => {window.previewLive = options; return {close(){}}};'}));
  await go('/admin/download-cache');await page.waitForFunction(()=>window.previewLive);
  const size=page.locator('[name=archiveCacheMaxGb]');await size.fill('321');await size.focus();
  await page.evaluate(async()=>window.previewLive.render(await window.previewLive.poll()));
  assert.equal(await size.inputValue(),'321');assert.equal(await size.evaluate(e=>e===document.activeElement),true);assert.ok(await page.locator('[data-archive-id]').count());
  await page.screenshot({path:out+'/cache-populated.png',fullPage:true});checks.push('B19 cache snapshot preserves focused policy draft');
  await go('/admin/manage-downloads?view=activity');await page.waitForFunction(()=>window.previewLive);
  const detail=page.locator('[data-transfer-details]').first();await detail.evaluate(e=>e.open=true);
  await page.evaluate(()=>{const region=document.getElementById('deliveryResults');window.previewLive.render({html:region.innerHTML+'<!-- controlled snapshot -->',total:1})});assert.equal(await detail.evaluate(e=>e.open),true);checks.push('A12 activity snapshot retains expanded attempt evidence');
  await page.screenshot({path:out+'/activity-populated.png',fullPage:true});
  await go('/admin/manage-downloads?view=links');await page.waitForFunction(()=>window.previewLive);await page.locator('.download-row-select').first().check();
  assert.equal(await page.evaluate(()=>{const region=document.getElementById('deliveryResults'),before=region.innerHTML;window.previewLive.render({html:before+'<!-- deferred -->',total:1});return region.innerHTML===before}),true);checks.push('A12 selected links defer replacement');
  await page.locator('.download-row-select').first().uncheck();await page.evaluate(()=>{bootstrap.Modal.getOrCreateInstance(document.getElementById('deleteConfirmModal')).show()});await page.locator('#deleteConfirmModal.show').waitFor();
  assert.equal(await page.evaluate(()=>{const region=document.getElementById('deliveryResults'),before=region.innerHTML;window.previewLive.render({html:before+'<!-- modal deferred -->',total:1});return region.innerHTML===before}),true);await page.locator('#deleteConfirmModal [data-bs-dismiss=modal]').first().click();checks.push('A12 open confirmation defers replacement');
  for(const path of ['/admin/smtp_settings','/admin/igdb_settings','/admin/discord_settings','/admin/new_server_settings']){await go(path);assert.equal(await page.locator('.admin-workspace-nav a[aria-current=page]').count(),1);checks.push(path)}
  const themeName='Disposable edit variant '+Date.now();await go('/admin/themes/builder');await page.locator('#name').fill(themeName);await page.locator('#description').fill('Disposable theme edit verification.');await Promise.all([page.waitForNavigation({waitUntil:'domcontentloaded'}),page.locator('#themeBuilderForm [type=submit]').click()]);let theme=page.locator('.theme-card').filter({hasText:themeName});const edit=await theme.getByRole('link',{name:'Edit',exact:true}).getAttribute('href');await go(edit);assert.equal(await page.locator('#name').inputValue(),themeName);assert.equal(await page.locator('.admin-page-picker option:checked').getAttribute('value'),'/admin/themes');await page.screenshot({path:out+'/theme-edit.png',fullPage:true});checks.push(edit);await go('/admin/themes');theme=page.locator('.theme-card').filter({hasText:themeName});await Promise.all([page.waitForNavigation({waitUntil:'domcontentloaded'}),theme.getByRole('button',{name:'Delete',exact:true}).click()]);checks.push('theme edit variant cleanup');
  assert.deepEqual(errors,[]);fs.writeFileSync(out+'/results.json',JSON.stringify({checks,errors},null,2));console.log('Completed '+checks.length+' live-state and alias checks');
 }finally{if(errors.length)console.error('Browser errors:',errors);await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
