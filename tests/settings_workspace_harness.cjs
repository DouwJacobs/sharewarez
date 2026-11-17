const fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
function node(extra={}) {
 const listeners={},classes=new Set();
 return {dataset:{},listeners,hidden:false,tabIndex:-1,textContent:'',style:{},options:[],files:[],
 classList:{toggle(k,v){v?classes.add(k):classes.delete(k)},contains:k=>classes.has(k)},
 addEventListener(k,f){(listeners[k] ||= []).push(f)},setAttribute(k,v){this[k]=v},
 dispatch(k,event={}){return Promise.all((listeners[k]||[]).map(f=>f(event)))},focus(){this.focused=true},
 querySelector(){return null},querySelectorAll(){return []},...extra};
}
function harness() {
 const fields={};
 const specs={general:{siteUrl:['url','https://old.test']},scanning:{enableGameUpdates:['checkbox',true],updateFolderName:['text','Updates'],scanThreadCount:['number',2],useTurboImageDownloads:['checkbox',false],turboDownloadThreads:['number',4]},downloads:{downloadBandwidthLimitMbps:['number',5],downloadQueueWaitSeconds:['number',7]},requests:{torrentCatalogueUrls:['textarea',''],torrentCatalogueFile:['file',''],uploadTorrentCatalogue:['button',''],removeTorrentCatalogue:['button','']}};
 const panels=Object.entries(specs).map(([section,controls])=>{
 const list=Object.entries(controls).map(([id,[type,value]])=>{const field=node({id,type,value:String(value),checked:value===true});let text=String(value);Object.defineProperty(field,'value',{get:()=>text,set:v=>{text=String(v)}});fields[id]=field;return field});
 return node({dataset:{settingsPanel:section},querySelectorAll:()=>list});
 });
 const tabs=panels.map(p=>node({dataset:{settingsTarget:p.dataset.settingsPanel},querySelector:()=>node()}));
 const submit=node(),discard=node(),status=node(),completion=node(),form=node({reportValidity:()=>true,querySelectorAll:s=>s.includes('data-settings-panel')?panels:s.includes('data-settings-target')?tabs:[]});
 const doc=node({getElementById:id=>({...fields,saveSettings:submit,discardSettings:discard,settingsSavedNotification:status,settingsCompletion:completion,settingsForm:form,currentSettings:{textContent:JSON.stringify({siteUrl:'https://old.test',downloadBandwidthLimitMbps:5,downloadQueueWaitSeconds:7,enableGameUpdates:true,updateFolderName:'Updates',scanThreadCount:2,useTurboImageDownloads:false,turboDownloadThreads:4})}})[id],querySelector:()=>({dataset:{initialSettingsSection:'general'}})});
 doc.dispatchEvent=event=>{doc.dispatch(event.type,event)};
 let url=new URL('http://localhost/admin/settings?section=downloads');
 const window=node({get location(){return url},confirm:()=>true});
 Object.defineProperty(window,'location',{get:()=>url});
 const calls=[],history=[];
 const h={fields,form,submit,discard,status,completion,window,panels,calls,history,
 respond:async()=>({ok:true,json:async()=>({message:'Saved'})}),
 click:section=>tabs.find(t=>t.dataset.settingsTarget===section).dispatch('click'),
 input:(id,value)=>{fields[id][fields[id].type==='checkbox'?'checked':'value']=value;return form.dispatch('input')},
 save:()=>form.dispatch('submit',{preventDefault(){}}),
 navigate:async value=>{url=new URL(value,url);await window.dispatch('popstate')},
 get url(){return url},
 discardCurrent:()=>discard.dispatch('click'),
 operation:(id,pending)=>{fields[id].dataset.operationPending=String(pending);return doc.dispatch('settings:operationchange')}
 };
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../sharewarez/setup/default_theme/js/admin_manage_server_settings.js'),'utf8'),{document:doc,window,URL,CustomEvent:class{constructor(type,options={}){this.type=type;this.detail=options.detail}},history:{pushState(a,b,value){history.push(String(value));url=new URL(value,url)},replaceState(a,b,value){url=new URL(value,url)}},CSRFUtils:{getHeaders:x=>x},fetch:async(url,options)=>{calls.push(JSON.parse(options.body));return h.respond()}});
 doc.dispatch('DOMContentLoaded');return h;
}
module.exports={harness};
