document.addEventListener('DOMContentLoaded', () => {
    const editElement = document.getElementById('editUserModal'), deleteElement = document.getElementById('deleteConfirmModal');
    if (!editElement || !deleteElement) return;
    const editModal = bootstrap.Modal.getOrCreateInstance(editElement), deleteModal = bootstrap.Modal.getOrCreateInstance(deleteElement);
    const form = document.getElementById('editUserForm'), save = document.getElementById('saveUserChanges'), remove = document.getElementById('confirmDelete');
    const field = id => document.getElementById(id);
    const message = document.createElement('p'); message.setAttribute('role', 'status'); form.append(message);
    const deleteMessage = document.createElement('p'); deleteMessage.setAttribute('role', 'alert'); deleteElement.querySelector('.modal-body').append(deleteMessage);
    let target = null, trigger = null, pending = false, loading = false, loadedTarget = null;
    const restoreFocus = () => {
        const surviving = trigger?.isConnected ? trigger : document.querySelector(`.edit-user[data-user-id="${target}"]`);
        if (surviving) surviving.focus(); else { const heading = document.querySelector('main h1'); heading.tabIndex = -1; heading.focus(); }
    };
    editElement.addEventListener('hidden.bs.modal', restoreFocus); deleteElement.addEventListener('hidden.bs.modal', restoreFocus);
    document.addEventListener('click', async event => {
        const button = event.target.closest('.edit-user,.delete-user');
        if (!button || loading || pending) return;
        target = button.dataset.userId; trigger = button;
        if (button.classList.contains('delete-user')) {
            deleteMessage.textContent = '';
            deleteElement.querySelector('.modal-body').firstChild.textContent = `Permanently delete ${button.closest('tr').children[1].textContent.trim()} and their account data? `;
            deleteModal.show(); return;
        }
        loading = true; button.disabled = true; loadedTarget = null; save.disabled = true;
        form.reset(); field('editUserId').value = '';
        try {
            const response = await fetch(`/admin/api/user/${target}`), data = await response.json();
            if (!response.ok || data.error) throw Error(data.error || data.message || 'Could not load this account.');
            field('editUserId').value = target; field('editEmail').value = data.email;
            field('editRole').value = data.role; field('editState').checked = data.state;
            field('editEmailVerified').checked = data.is_email_verified;
            field('editAutoFulfillTorrentRequests').checked = data.can_auto_fulfill_torrent_requests === true;
            field('editAbout').value = data.about || '';
            field('editMonthlyDownloadQuotaGb').value = data.monthly_download_quota_gb ?? '';
            field('editPassword').value = ''; message.textContent = ''; loadedTarget = target; save.disabled = false; editModal.show();
        } catch (error) { message.textContent = error.message; editModal.show(); }
        finally { loading = false; button.disabled = false; }
    });
    async function refreshRows() {
        const response = await fetch(location.href), html = new DOMParser().parseFromString(await response.text(), 'text/html');
        const replacement = html.querySelector('.users-management-panel tbody');
        if (replacement) document.querySelector('.users-management-panel tbody').replaceWith(replacement);
        else if (response.redirected) location.assign(response.url);
    }
    async function mutate(deleting) {
        if (pending || (!deleting && loadedTarget !== target)) return;
        if (!deleting && !form.reportValidity()) return;
        const quota = field('editMonthlyDownloadQuotaGb').value;
        const data = {email:field('editEmail').value,role:field('editRole').value,state:field('editState').checked,is_email_verified:field('editEmailVerified').checked,can_auto_fulfill_torrent_requests:field('editAutoFulfillTorrentRequests').checked,password:field('editPassword').value,about:field('editAbout').value,monthly_download_quota_gb:quota === '' ? null : Number(quota)};
        pending = true; save.disabled = remove.disabled = true;
        form.querySelectorAll('input,select,textarea').forEach(input => { input.disabled = true; });
        (deleting ? deleteMessage : message).textContent = deleting ? 'Deleting account…' : 'Saving account…';
        try {
            const response = await fetch(`/admin/api/user/${target}`, {method:deleting?'DELETE':'PUT',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),...(!deleting?{body:JSON.stringify(data)}:{})});
            const result = await response.json();
            if (!response.ok || !result.success) throw Error(result.message || result.error || 'Could not update the account. Try again.');
            await refreshRows(); (deleting ? deleteModal : editModal).hide();
        } catch (error) { const result = deleting ? deleteMessage : message; result.setAttribute('role','alert'); result.textContent = error.message; }
        finally { pending = false; save.disabled = remove.disabled = false; form.querySelectorAll('input,select,textarea').forEach(input => { input.disabled = false; }); }
    }
    save.addEventListener('click', () => mutate(false)); remove.addEventListener('click', () => mutate(true));
});
