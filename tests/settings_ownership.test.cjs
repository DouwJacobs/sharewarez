const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = file => fs.readFileSync(path.join(__dirname, '../sharewarez/setup/default_theme/js', file), 'utf8');
function node(extra = {}) {
    const listeners = {}, classes = new Set();
    return {dataset:{}, hidden:false, listeners,
        classList:{toggle(name, on) { if (on) classes.add(name); else classes.delete(name); }, contains:name => classes.has(name)},
        addEventListener(name, handler) { listeners[name] = handler; }, setAttribute() {}, ...extra};
}
function input(id, type, value) {
    let text = String(value);
    return node({id, type, checked:!!value, get value() { return text; }, set value(value) { text = String(value); }});
}
const settingsHarness = require('./settings_workspace_harness.cjs').harness;
test('a stale Downloads form sends only changed own keys and preserves numeric zero', async () => {
    const h = settingsHarness();
    assert.equal(h.fields.siteUrl.disabled,true);
    assert.equal(h.fields.downloadBandwidthLimitMbps.disabled,false);
    h.fields.siteUrl.value = 'https://unsaved-other-category.test';
    h.fields.downloadBandwidthLimitMbps.value = '0';
    await h.save();
    assert.deepEqual(h.calls,[{section:'downloads',settings:{downloadBandwidthLimitMbps:0}}]);
    await h.save(); assert.equal(h.calls.length,1);
    h.click('general'); await h.save();
    assert.deepEqual(h.calls[1],{section:'general',settings:{siteUrl:'https://unsaved-other-category.test'}});
});
test('failed saves retain the pending patch for retry', async () => {
    const h = settingsHarness();h.fields.downloadQueueWaitSeconds.value='0';
    h.respond=async () => ({ok:false,json:async () => ({error:'Try again'})});
    await h.save();assert.equal(h.status.textContent,'Try again');
    h.respond=async () => ({ok:true,json:async () => ({message:'Saved'})});
    await h.save();assert.deepEqual(h.calls[0],h.calls[1]);assert.equal(h.submit.disabled,true);
});
test('edits made during a save remain unsaved and duplicate submissions are suppressed', async () => {
    const h = settingsHarness();let release;
    h.respond=() => new Promise(resolve => {release=resolve;});
    h.fields.downloadBandwidthLimitMbps.value='2';
    const pending=h.save();await h.save();assert.equal(h.calls.length,1);
    h.fields.downloadBandwidthLimitMbps.value='3';
    release({ok:true,json:async () => ({message:'Saved'})});await pending;
    h.respond=async () => ({ok:true,json:async () => ({message:'Saved'})});
    await h.save();assert.deepEqual(h.calls[1].settings,{downloadBandwidthLimitMbps:3});
});
function tabsHarness(hash, flash='') {
    let ready, active;
    const listeners={}, history=[], location={hash};
    const buttons=['email','webhooks','igdb','discord','future'].map(name => node({getAttribute:() => '#'+name}));
    const context={window:{location,addEventListener:(name,handler) => {listeners[name]=handler;}},
        history:{replaceState(a,b,hash){location.hash=hash;},pushState(a,b,hash){history.push(hash);location.hash=hash;}},
        document:{addEventListener(name,handler){ready=handler;},querySelectorAll:selector => selector.includes("data-integration-owner") ? [] : buttons,querySelector:() => ({dataset:{initialIntegrationTab:flash}})},
        bootstrap:{Tab:{getOrCreateInstance:button => ({show(){active=button.getAttribute();button.listeners['shown.bs.tab']({target:button});}})}}};
    vm.runInNewContext(source('integrations_tabs.js'),context);ready();
    return {history,location,get active(){return active;},navigate(hash){location.hash=hash;listeners.hashchange();}};
}
test('every actual integration control, including Webhooks, survives bookmark restoration', () => {
    for (const name of ['email','webhooks','igdb','discord','future']) assert.equal(tabsHarness('#'+name).active,'#'+name);
});
test('legacy fragments, flash routing and history use one tab controller', () => {
    assert.equal(tabsHarness('#smtp').active,'#email');assert.equal(tabsHarness('#metadata').active,'#igdb');
    assert.equal(tabsHarness('', '#discord').active,'#discord');assert.equal(tabsHarness('#webhooks','#discord').active,'#webhooks');
    const h=tabsHarness('#webhooks');h.navigate('#discord');h.navigate('#webhooks');
    assert.equal(h.active,'#webhooks');assert.deepEqual(h.history,[]);
});
