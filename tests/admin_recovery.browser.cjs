/* Supplemental disposable-fixture coverage. See admin_workspace.browser.cjs. */
const assert = require('node:assert/strict'), fs = require('node:fs');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.UI_AUDIT_BASE_URL, out = process.env.UI_AUDIT_SCREENSHOTS;
if (!base || !out || !/localhost:5019|127\.0\.0\.1:5019/.test(base)) throw Error('Use the isolated port-5019 fixture');
fs.mkdirSync(out, {recursive:true});
(async () => {
 const browser = await chromium.launch({channel:'chrome',headless:true});
 const page = await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce',serviceWorkers:'block'});
 const errors=[], checks=[]; page.on('pageerror',error=>errors.push(error.message)); page.on('dialog',dialog=>dialog.accept());
 const go=async route=>{const r=await page.goto(base+route,{waitUntil:'domcontentloaded'});assert.equal(r.status(),200,route);await page.waitForTimeout(200)};
 try {
  await go('/_preview/session');
  const m=process.env.UI_AUDIT_MANIFEST ? JSON.parse(fs.readFileSync(process.env.UI_AUDIT_MANIFEST)) : await (await page.request.get(base+'/_preview/manifest')).json();
  await go('/admin/scan_management?active_tab=image_queue');
  await page.waitForFunction(()=>document.querySelector('#imageQueueSummary').textContent.includes('matching images'));
  assert.ok(await page.locator('[data-image-id]').count());
  await page.locator('[data-image-id] details').first().evaluate(e=>e.open=true);
  await page.screenshot({path:out+'/queue-populated-mobile.png',fullPage:true});
  await page.route('**/admin/api/download_images',async route=>{assert.ok(route.request().postDataJSON().image_ids.length);await new Promise(r=>setTimeout(r,300));await route.fulfill({status:500,json:{success:false,message:'Controlled retry failure'}})});
  await page.getByRole('button',{name:'Retry download',exact:true}).first().click();
  await page.waitForFunction(()=>document.querySelector('#messages').textContent==='Controlled retry failure');
  assert.equal(await page.getByRole('button',{name:'Retry download',exact:true}).first().isEnabled(),true);
  await page.unroute('**/admin/api/download_images');
  await page.route('**/admin/api/download_images',route=>route.fulfill({json:{success:true,message:'Controlled retry completed'}}));
  await page.getByRole('button',{name:'Retry download',exact:true}).first().click();
  await page.waitForFunction(()=>document.querySelector('#messages').textContent==='Controlled retry completed'&&document.querySelector('#imageQueueSummary').textContent.includes('matching images'));
  assert.equal(await page.getByRole('button',{name:'Retry download',exact:true}).first().evaluate(e=>e===document.activeElement),true);
  await page.unroute('**/admin/api/download_images');
  await page.locator('#type-filter').selectOption('key_art_logo');await page.getByRole('button',{name:'Apply filters',exact:true}).click();
  await page.waitForFunction(()=>document.querySelector('#imageQueueSummary').textContent==='0 matching images');
  assert.match(await page.locator('#image-table-body').textContent(),/No matching images/);checks.push('queue populated, empty filters and retry failure');
  const routes=['/add_game_manual','/game_edit/'+m.game,'/edit_game_images/'+m.game,'/game/'+m.game+'/updates/'+m.update+'/edit','/games/attach-local/'+m.candidate,'/admin/scan_management?active_tab=filters','/admin/scan_management?active_tab=file_types','/admin/edit_filters','/admin/extensions','/libraries','/scan_management','/admin/new_server_info','/admin/server_status_page'];
  for(const [i,route] of routes.entries()) {
   await go(route);
   const result=await page.evaluate(()=>({headings:document.querySelectorAll('main h1').length,width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,owner:document.querySelectorAll('.admin-workspace-nav a[aria-current=page]').length}));
   assert.equal(result.headings,1,route);assert.equal(result.owner,1,route);assert.ok(result.scroll<=result.width+1,route);
   await page.screenshot({path:out+'/recovery-'+i+'.png',fullPage:true}); checks.push(route);
  }
  for(const route of ['/game/missing/updates/999999/edit','/games/attach-local/missing','/admin/issues/999999','/admin/game-requests/999999','/admin/collections/999999/edit']){const r=await page.goto(base+route,{waitUntil:'domcontentloaded'});assert.equal(r.status(),404,route);checks.push('missing '+route)}
  await go('/admin/users');await page.route('**/admin/api/user/*',route=>route.fulfill({status:500,json:{error:'Controlled account load failure'}}));await page.locator('.edit-user').first().click();await page.locator('#editUserModal.show').waitFor();assert.equal(await page.locator('#saveUserChanges').isDisabled(),true);await page.locator('#editUserModal [data-bs-dismiss=modal]').first().click();await page.unroute('**/admin/api/user/*');checks.push('account load failure cannot save stale fields');
  await go('/admin/manage_invites');await page.locator('.admin-invite-create-form [name=email]').fill('');await page.locator('[name=expires_days]').fill('7');await Promise.all([page.waitForNavigation(),page.getByRole('button',{name:'Create share link',exact:true}).click()]);
  const firstLink=await page.locator('#created-invitation-url').textContent();assert.match(firstLink,/\/join\//);await Promise.all([page.waitForNavigation(),page.locator('.admin-invite-history tbody tr').first().getByRole('button',{name:'New link',exact:true}).click()]);assert.notEqual(await page.locator('#created-invitation-url').textContent(),firstLink);await Promise.all([page.waitForNavigation(),page.locator('.admin-invite-history tbody tr').first().getByRole('button',{name:'Revoke',exact:true}).click()]);assert.match(await page.locator('.admin-invite-history tbody tr').first().textContent(),/Revoked/);checks.push('invitation share link, replacement and revocation');
  const address='admin-browser-'+Date.now()+'@example.com';await go('/admin/whitelist');await page.locator('.add-whitelist-form [name=email]').fill(address);await Promise.all([page.waitForNavigation(),page.locator('.add-whitelist-form [type=submit]').click()]);const allowed=page.locator('.whitelist-table tr').filter({hasText:address});await allowed.locator('.delete-whitelist').click();await page.route('**/admin/whitelist/*',route=>route.fulfill({status:500,json:{success:false,message:'Controlled removal failure'}}));await page.locator('#confirmDelete').click();await page.waitForFunction(()=>document.querySelector('#whitelistDeleteResult').textContent==='Controlled removal failure');assert.equal(await page.locator('#confirmDelete').isEnabled(),true);await page.unroute('**/admin/whitelist/*');await page.locator('#confirmDelete').click();await page.waitForFunction(address=>!document.querySelector('.whitelist-table').textContent.includes(address),address);checks.push('whitelist removal failure retains dialog and retries');
  await page.clock.install();
  await page.route('**/api/background-jobs?*',async route=>{const data=await(await route.fetch()).json();for(const job of data.jobs){job.status='running';job.progress=60;job.progress_message='Controlled running progress';job.error_message=null}await route.fulfill({json:data})});
  await go('/admin/background-jobs');const job=page.locator('.job-card').first();await job.evaluate(e=>e.open=true);await page.locator('[name=q]').fill('Retained filter draft');await page.clock.runFor(8100);await page.waitForFunction(()=>document.querySelector('.job-card').dataset.jobStatus==='running');assert.equal(await job.evaluate(e=>e.open),true);assert.equal(await page.locator('[name=q]').inputValue(),'Retained filter draft');assert.equal(await job.locator('[data-job-action=cancel]').isVisible(),true);assert.equal(await job.locator('[data-job-action=retry]').isVisible(),false);assert.equal(await job.locator('.job-error').isVisible(),false);checks.push('job refresh preserves disclosure and filter draft, updates actions');
  await page.unroute('**/api/background-jobs?*');await page.clock.resume();
  await page.setViewportSize({width:720,height:500});await go('/admin/settings?section=general');await page.screenshot({path:out+'/settings-equivalent-200-percent.png',fullPage:true});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));checks.push('200 percent equivalent layout and reduced motion');
  assert.deepEqual(errors,[]);fs.writeFileSync(out+'/results.json',JSON.stringify({checks,errors},null,2));console.log('Completed '+checks.length+' supplemental checks');
 }finally {await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
