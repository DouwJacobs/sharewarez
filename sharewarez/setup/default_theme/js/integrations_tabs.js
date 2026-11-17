/* Derive all supported integration destinations from the actual tab controls. */
document.addEventListener('DOMContentLoaded', () => {
    const buttons = Array.from(document.querySelectorAll('#integrationTabs button[data-bs-toggle="tab"]'));
    const destinations = new Map(buttons.map(button => [button.getAttribute('data-bs-target'), button]));
    const aliases = {'#smtp':'#email', '#metadata':'#igdb'};
    function navigate() {
        const hash = aliases[window.location.hash] || window.location.hash;
        const flash = document.querySelector('.integrations-page')?.dataset.initialIntegrationTab;
        const target = destinations.has(hash) ? hash : destinations.has(flash) ? flash : buttons[0]?.getAttribute('data-bs-target');
        if (!target) return;
        if (window.location.hash !== target) history.replaceState(null, '', target);
        bootstrap.Tab.getOrCreateInstance(destinations.get(target)).show();
    }
    buttons.forEach(button => button.addEventListener('shown.bs.tab', event => {
        const hash = event.target.getAttribute('data-bs-target');
        if (window.location.hash !== hash) history.pushState(null, '', hash);
    }));
    window.addEventListener('hashchange', navigate);
    window.addEventListener('popstate', navigate);
    navigate();

    const owners = new Map([...document.querySelectorAll('[data-integration-owner]')].map(root => [root.dataset.integrationOwner, root]));
    // Keep only value fingerprints in the coordinator, including for credentials.
    const fingerprint = value => {
        let a = 2166136261, b = 5381;
        for (const character of String(value)) { a = Math.imul(a ^ character.charCodeAt(0), 16777619); b = Math.imul(b, 33) ^ character.charCodeAt(0); }
        return [a >>> 0, b >>> 0, String(value).length].join(':');
    };
    const snapshot = owner => {
        const root = owners.get(owner);
        return root ? [...root.querySelectorAll('input,select,textarea')].filter(input => input.type !== 'hidden' && input.type !== 'file').map(input => fingerprint(input.type === 'checkbox' ? input.checked : input.value)).join('|') : '';
    };
    const baseline = new Map([...owners.keys()].map(owner => [owner, snapshot(owner)]));
    const dirty = owner => snapshot(owner) !== baseline.get(owner);
    let submitting = false;
    window.IntegrationDrafts = {snapshot, ack(owner, submitted) { baseline.set(owner, submitted ?? snapshot(owner)); }, dirty};
    window.addEventListener('beforeunload', event => {
        if (!submitting && [...owners.keys()].some(dirty)) { event.preventDefault(); event.returnValue = ''; }
    });
    owners.get('discord-connection')?.addEventListener('submit', event => {
        if ([...owners.keys()].some(owner => owner !== 'discord-connection' && dirty(owner)) && !window.confirm('Saving this connection reloads the page. Unsaved changes in other integrations will be lost.')) { event.preventDefault(); return; }
        submitting = true;
    });
});
