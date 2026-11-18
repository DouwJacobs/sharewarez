let currentPage=1, imageQueueRequest=null, imageOperationPending=false;
const imageEscape=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function showMessage(message,type='info'){
 const root=document.getElementById('messages');root.setAttribute('role',type==='danger'?'alert':'status');root.textContent=message;
}
async function loadImageQueue(){
 imageQueueRequest?.abort();const controller=new AbortController();imageQueueRequest=controller;
 const status=document.getElementById('status-filter').value,type=document.getElementById('type-filter').value;
 const params=new URLSearchParams({page:currentPage,per_page:50,status,type});
 const summary=document.getElementById('imageQueueSummary');summary.textContent='Loading image queue…';
 try{
  const response=await fetch(`/admin/api/image_queue_list?${params}`,{signal:controller.signal});const data=await response.json();
  if(!response.ok||data.error)throw Error(data.error||'Could not load the image queue.');
  renderImageTable(data.images);renderPagination(data.pagination);summary.textContent=`${data.pagination.total} matching images`;
 }catch(error){if(error.name!=='AbortError'){summary.textContent='Could not refresh the image queue. Existing rows are retained.';showMessage(error.message,'danger')}}
}
function renderImageTable(images){
 const body=document.getElementById('image-table-body');
 body.innerHTML=images.length?images.map(image=>`<tr data-image-id="${Number(image.id)}"><td data-label="Game"><strong>${imageEscape(image.game_name)}</strong></td><td data-label="Type">${imageEscape(image.image_type.replaceAll('_',' '))}</td><td data-label="Status"><span class="ui-status">${image.is_downloaded?'Downloaded':'Pending'}</span></td><td data-label="Details"><details><summary>Details</summary><dl><dt>Source URL</dt><dd>${imageEscape(image.download_url||'No URL')}</dd><dt>Created</dt><dd>${imageEscape(image.created_at)}</dd><dt>Game ID</dt><dd>${imageEscape(image.game_uuid)}</dd></dl></details></td><td data-label="Actions"><div class="image-row-actions">${!image.is_downloaded?`<button type="button" class="btn btn-secondary" data-image-action onclick="downloadSingle(${Number(image.id)})">Retry download</button>`:''}<button type="button" class="btn btn-danger" data-image-action onclick="deleteSingle(${Number(image.id)})">Remove</button></div></td></tr>`).join(''):'<tr><td colspan="5">No matching images. Adjust the filters or run a scan to discover artwork.</td></tr>';
 setImagePending(imageOperationPending);
}
function renderPagination(pagination){
 const nav=document.getElementById('pagination-nav'),list=document.getElementById('pagination');nav.style.display=pagination.pages>1?'block':'none';list.replaceChildren();
 for(const [label,page,disabled]of [['Previous',pagination.page-1,!pagination.has_prev],['Next',pagination.page+1,!pagination.has_next]]){const item=document.createElement('li'),button=document.createElement('button');button.type='button';button.className='btn btn-secondary';button.textContent=label;button.disabled=disabled;button.addEventListener('click',()=>changePage(page));item.append(button);list.append(item)}
 const text=document.createElement('li');text.textContent=`Page ${pagination.page} of ${pagination.pages||1}`;list.insertBefore(text,list.lastElementChild);
}
function imageLocation(){const url=new URL(location.href);url.searchParams.set('status',document.getElementById('status-filter').value);url.searchParams.set('type',document.getElementById('type-filter').value);url.searchParams.set('page',currentPage);history.replaceState(null,'',url)}
function changePage(page){if(page<1)return;currentPage=page;imageLocation();loadImageQueue()}
function applyFilters(){currentPage=1;imageLocation();loadImageQueue()}
function refreshQueue(){loadImageQueue()}
function setImagePending(value){document.querySelectorAll('.image-queue-workspace [data-image-action]').forEach(button=>{button.disabled=value})}
async function imageMutation(path,payload={},method='POST'){
 if(imageOperationPending)return;
 const previousFocus=document.activeElement,rowId=previousFocus.closest('[data-image-id]')?.dataset.imageId;
 imageOperationPending=true;setImagePending(true);showMessage('Updating image queue…');
 try{const response=await fetch(path,{method,headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify(payload)});const data=await response.json();if(!response.ok||!data.success)throw Error(data.message||'Image operation failed.');showMessage(data.message||'Image queue updated.');await loadImageQueue();}
 catch(error){showMessage(error.message,'danger')}
 finally{imageOperationPending=false;setImagePending(false);if(!previousFocus.isConnected&&document.activeElement===document.body){const next=rowId?document.querySelector(`[data-image-id="${CSS.escape(rowId)}"] button`):null;const target=next||document.getElementById('imageQueueSummary');if(!next)target.tabIndex=-1;target.focus({preventScroll:true})}}
}
function downloadBatch(size){return imageMutation('/admin/api/download_images',{batch_size:size})}
function downloadSingle(id){return imageMutation('/admin/api/download_images',{image_ids:[id]})}
function deleteSingle(id){if(confirm('Remove this image record? Its saved image is also removed when marked downloaded.'))return imageMutation(`/admin/api/delete_image/${id}`,{},'DELETE')}
function clearQueue(type='pending'){if(confirm(`Remove all ${type} image queue records? Source game files are unchanged.`))return imageMutation('/admin/api/clear_image_queue',{type})}
function fixHistoricStatus(){return imageMutation('/admin/api/fix_image_status')}
document.addEventListener('DOMContentLoaded',()=>{
 const params=new URL(location.href).searchParams;for(const id of ['status','type']){const select=document.getElementById(id+'-filter'),value=params.get(id);if([...select.options].some(option=>option.value===value))select.value=value}
 currentPage=Math.max(1,Number(params.get('page'))||1);
 const tab=document.getElementById('imageQueue-tab');tab?.addEventListener('shown.bs.tab',loadImageQueue);
 if(!tab||document.getElementById('imageQueue').classList.contains('active'))loadImageQueue();
});
