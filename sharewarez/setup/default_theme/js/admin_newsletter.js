document.addEventListener('DOMContentLoaded',()=>{
 const form=document.getElementById('newsletterForm');if(!form)return;
 const content=document.getElementById('editor'),subject=document.getElementById('subject'),error=document.getElementById('newsletterFormError');
 const dialog=document.getElementById('newsletterReviewModal'),modal=bootstrap.Modal.getOrCreateInstance(dialog),confirm=document.getElementById('confirmSendNewsletter');
 let editor=null,approved=false,pending=false;
 window.updateRecipients=()=>{const choices=[...form.querySelectorAll('.userCheckbox:checked')];form.querySelector('[name=recipients]').value=choices.map(c=>c.value).join(',');document.getElementById('recipientSummary').textContent=`${choices.length} recipients selected. All accounts are selected by default on a new message.`;};
 document.getElementById('selectAll').addEventListener('change',event=>{form.querySelectorAll('.userCheckbox').forEach(c=>{c.checked=event.target.checked});updateRecipients()});
 if(window.ClassicEditor)ClassicEditor.create(content,{toolbar:['heading','|','bold','italic','link','bulletedList','numberedList','blockQuote','|','undo','redo']}).then(instance=>{editor=instance}).catch(()=>{error.textContent='The rich text editor could not load. You can continue editing the HTML body below.';content.hidden=false;});
 form.addEventListener('submit',event=>{
  if(pending){event.preventDefault();return;}
  if(editor)content.value=editor.getData();updateRecipients();
  const count=form.querySelectorAll('.userCheckbox:checked').length;
  const text=new DOMParser().parseFromString(content.value,'text/html').body.textContent.trim();
  error.textContent='';
  if(!subject.value.trim()||!text||!count){event.preventDefault();error.textContent=!subject.value.trim()?'Enter a subject.':!text?'Enter newsletter content.':'Choose at least one recipient.';(!subject.value.trim()?subject:!count?form.querySelector('.userCheckbox'):content).focus();return;}
  if(!approved){event.preventDefault();document.getElementById('newsletterReviewSubject').textContent=subject.value;document.getElementById('newsletterReviewRecipients').textContent=`Send to ${count} recipient${count===1?'':'s'}.`;document.getElementById('newsletterReviewFrame').srcdoc=content.value;modal.show();return;}
  pending=true;confirm.disabled=true;form.querySelector('[type=submit]').disabled=true;
 });
 confirm.addEventListener('click',()=>{if(pending)return;approved=true;form.requestSubmit();});
 dialog.addEventListener('hidden.bs.modal',()=>{if(!pending)approved=false;});
 updateRecipients();
});
