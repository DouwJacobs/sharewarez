
document.addEventListener('DOMContentLoaded', () => {
    const nav = document.querySelector('.admin-workspace-nav');
    if (!nav || !nav.classList.contains('admin-workspace-nav')) return;

    const picker = nav.querySelector('.admin-page-picker select');
    nav.querySelector('.admin-page-picker button').addEventListener('click', () => {
        if (picker.reportValidity()) window.location.assign(picker.value);
    });
    nav.classList.add('has-page-picker');
    const groups = [...nav.querySelectorAll('.admin-workspace-group')];
    groups.forEach(group => group.addEventListener('toggle', () => {
        if (!group.open) return;
        groups.forEach(other => {
            if (other !== group) other.open = false;
        });
    }));

    document.addEventListener('pointerdown', event => {
        if (!nav.contains(event.target)) groups.forEach(group => { group.open = false; });
    });
    nav.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        const group = groups.find(group => group.open);
        if (group) {
            group.open = false;
            group.querySelector('summary').focus();
        }
    });
});
