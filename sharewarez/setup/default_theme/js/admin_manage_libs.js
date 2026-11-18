document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.library-cover-thumbnail[data-fallback-src]').forEach(image => {
        const fallback = () => { image.src = image.dataset.fallbackSrc; };
        image.addEventListener('error', fallback, {once:true});
        if (image.complete && !image.naturalWidth) fallback();
    });
    // Move action menus to the document layer while open. The responsive table
    // must clip its contents to retain rounded corners, but that should not
    // clip Bootstrap's floating dropdown menu.
    document.querySelectorAll('[data-library-actions]').forEach(dropdown => {
        const menu = dropdown.querySelector('.dropdown-menu');
        let marker = null;

        dropdown.addEventListener('show.bs.dropdown', () => {
            marker = document.createComment('library-actions-menu');
            menu.before(marker);
            document.body.appendChild(menu);
            menu.classList.add('library-actions-menu-portal');
        });

        dropdown.addEventListener('hidden.bs.dropdown', () => {
            menu.classList.remove('library-actions-menu-portal');
            if (marker?.isConnected) marker.replaceWith(menu);
            marker = null;
        });
    });

    const tbody = document.querySelector('#librariesTable tbody');
    const rows = () => [...tbody.querySelectorAll('tr[data-library-uuid]')];
    let confirmed = rows(), reorderPending = false;
    const status = document.getElementById('libraryOrderStatus');
    function boundaries() {
        rows().forEach((row,index,array) => {
            row.querySelector('[data-library-move="up"]').disabled = reorderPending || index === 0;
            row.querySelector('[data-library-move="down"]').disabled = reorderPending || index === array.length - 1;
        });
    }
    async function saveOrder(focused) {
        if (reorderPending) return;
        reorderPending = true; boundaries(); sortable?.option('disabled', true);
        status.setAttribute('role', 'status'); status.textContent = 'Saving library order…';
        try {
            const response = await fetch('/api/reorder_libraries', {method:'POST',headers:CSRFUtils.getHeaders({'Content-Type':'application/json'}),body:JSON.stringify({order:rows().map(row=>row.dataset.libraryUuid)})});
            const data = await response.json();
            if (!response.ok || data.status !== 'success') throw Error(data.message || 'Could not save library order.');
            confirmed = rows(); status.textContent = 'Library order saved.';
        } catch (error) { confirmed.forEach(row=>tbody.append(row)); status.setAttribute('role','alert'); status.textContent = error.message; }
        finally {
            reorderPending = false; boundaries(); sortable?.option('disabled', false);
            if (focused) {
                if (focused.disabled) (focused.closest('tr').querySelector('[data-library-move]:not(:disabled)') || focused.closest('tr').querySelector('.drag-handle')).focus();
                else focused.focus();
            }
        }
    }
    const sortable = window.Sortable && rows().length > 1 ? new Sortable(tbody, {handle:'.drag-handle',dataIdAttr:'data-library-uuid',animation:matchMedia('(prefers-reduced-motion: reduce)').matches?0:150,onEnd:()=>saveOrder(document.activeElement)}) : null;
    tbody.addEventListener('click',event=>{
        const button=event.target.closest('[data-library-move]');if(!button||reorderPending)return;
        const row=button.closest('tr');
        if(button.dataset.libraryMove==='up'&&row.previousElementSibling)tbody.insertBefore(row,row.previousElementSibling);
        if(button.dataset.libraryMove==='down'&&row.nextElementSibling)tbody.insertBefore(row.nextElementSibling,row);
        saveOrder(button);
    });
    boundaries();

    // Existing delete functionality
    const spinner = document.getElementById('deleteSpinner');
    var confirmDeleteButton = document.getElementById('confirmDeleteButton');
    let deletionPending = false;
    var deleteForm = document.createElement('form');
    deleteForm.method = 'post';
    deleteForm.style.display = 'none'; // Ensure the form isn't visible on the page.
    document.body.appendChild(deleteForm);
    var csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrf_token';
    csrfInput.value = CSRFUtils.getToken(); // Ensure CSRF token is pulled from CSRFUtils
    deleteForm.appendChild(csrfInput);

    var body = document.querySelector('.admin-manage-libraries-page');
    var deleteAllUrl = body.getAttribute('data-delete-url');
    var baseDeleteUrl = body.getAttribute('data-base-delete-url');
    var baseProgressUrl = body.getAttribute('data-progress-url');
    var baseCheckProgressUrl = body.getAttribute('data-check-progress-url');

    // Handle individual delete buttons
    document.querySelectorAll('.delete-btn').forEach(button => {
        button.addEventListener('click', function() {
            if (deletionPending) return;
            var libraryUuid = this.getAttribute('data-library-uuid');
            document.querySelector('#deleteWarningModal .modal-body').textContent = 'Remove this library and its game records? Related library data will be removed. This action cannot be undone.';
            deleteForm.action = baseDeleteUrl + libraryUuid;
            confirmDeleteButton.textContent = 'Confirm Delete';

            // show modal
            var deleteWarningModal = bootstrap.Modal.getOrCreateInstance(document.getElementById('deleteWarningModal'));
            deleteWarningModal.show();

            confirmDeleteButton.onclick = async function() {
                if (deletionPending) return;
                deletionPending = true;
                confirmDeleteButton.disabled = true;
                // Hide the modal
                deleteWarningModal.hide();
                // Show the spinner with initial progress
                spinner.style.display = 'flex';
                try {
                    const response = await fetch(deleteForm.action, {method:'POST',headers:CSRFUtils.getHeaders(),body:new FormData(deleteForm)});
                    const data = await response.json();
                    if (!response.ok || data.status !== 'started') throw Error(data.message || 'Could not delete this library.');
                    startProgressTracking(data.job_id);
                } catch (error) {
                    deletionPending = false;
                    confirmDeleteButton.disabled = false;
                    spinner.style.display = 'none';
                    $.notify(error.message, 'error');
                    tbody.querySelector(`[data-library-uuid="${CSS.escape(libraryUuid)}"] .library-actions-toggle`)?.focus();
                }
                
                const progressText = document.getElementById('progressText');
                const progressBar = document.getElementById('progressBar');
                const progressFill = document.getElementById('progressFill');
                const progressCounter = document.getElementById('progressCounter');
                
                progressText.textContent = 'Starting deletion...';
                progressBar.style.display = 'block';
                progressFill.style.width = '0%';
                progressCounter.textContent = '0/0';
                
                // Start the deletion with AJAX instead of form submit
                fetch(deleteForm.action, {
                    method: 'POST',
                    headers: CSRFUtils.getHeaders({
                        'Content-Type': 'application/x-www-form-urlencoded'
                    }),
                    body: new URLSearchParams(new FormData(deleteForm))
                })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'started') {
                        // Start listening for progress updates
                        startProgressTracking(data.job_id);
                    } else {
                        throw new Error(data.message || 'Failed to start deletion');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    spinner.style.display = 'none';
                    $.notify('Error starting deletion: ' + error.message, 'error');
                });
            };
        });
    });

    // Handle delete all libraries button
    var deleteAllGamesBtn = document.getElementById('deleteAllGamesBtn');
    if (deleteAllGamesBtn) {
        deleteAllGamesBtn.addEventListener('click', function() {
            document.querySelector('#deleteWarningModal .modal-body').textContent = 'Are you sure you want to delete all libraries? This action cannot be undone.';
            deleteForm.action = deleteAllUrl;
            confirmDeleteButton.textContent = 'Confirm Delete All Libraries';

            var deleteWarningModal = new bootstrap.Modal(document.getElementById('deleteWarningModal'));
            deleteWarningModal.show();
            
            confirmDeleteButton.onclick = function() {
                // Hide the modal
                deleteWarningModal.hide();
                // Show the spinner
                spinner.style.display = 'flex';
                
                // Submit the form
                deleteForm.onsubmit = function() {
                    return true;
                };
                
                setTimeout(() => {
                    deleteForm.submit();
                }, 100);
            };
        });
    }

    // Function to track progress via Server-Sent Events
    function startProgressTracking(jobId) {
        console.log('Starting progress tracking for job:', jobId);
        const progressText = document.getElementById('progressText');
        const progressBar = document.getElementById('progressBar');
        const progressFill = document.getElementById('progressFill');
        const progressCounter = document.getElementById('progressCounter');
        const spinner = document.getElementById('deleteSpinner');
        
        const eventSource = new EventSource(baseProgressUrl + jobId);
        
        eventSource.onmessage = function(event) {
            try {
                const data = JSON.parse(event.data);
                console.log('Progress update:', data);
                
                // Handle initial connection confirmation
                if (data.status === 'connected') {
                    console.log('Progress tracking connected successfully');
                    return;
                }
                
                // Update progress text
                if (data.current_game) {
                    progressText.textContent = (data.message || 'Processing...') + '\n' + data.current_game;
                } else {
                    progressText.textContent = data.message || 'Processing...';
                }

                // Update progress bar if we have progress info
                if (data.total > 0) {
                    const percentage = Math.round((data.current / data.total) * 100);
                    progressFill.style.width = percentage + '%';
                    progressCounter.textContent = `${data.current}/${data.total}`;
                    
                    // Show progress bar once we have data
                    if (progressBar.style.display === 'none') {
                        progressBar.style.display = 'block';
                    }
                }
                
                // Handle completion
                if (data.status === 'completed') {
                    eventSource.close();
                    progressFill.style.width = '100%';
                    setTimeout(() => {
                        spinner.style.display = 'none';
                        if (data.games_failed === 0) {
                            $.notify(data.message, 'success');
                        } else {
                            $.notify(data.message, 'warning');
                        }
                        // Refresh the page to show updated library list
                        window.location.reload();
                    }, 2000);
                }
                
                // Handle errors
                if (data.status === 'error') {
                    deletionPending = false;
                    confirmDeleteButton.disabled = false;
                    eventSource.close();
                    spinner.style.display = 'none';
                    $.notify('Error: ' + data.message, 'error');
                }
                
            } catch (error) {
                console.error('Error parsing progress data:', error, 'Raw event:', event.data);
            }
        };
        
        eventSource.onerror = function(error) {
            console.error('SSE Error:', error);
            console.log('EventSource readyState:', eventSource.readyState);
            console.log('Falling back to polling mechanism...');
            eventSource.close();
            
            // Fall back to polling
            startPollingFallback(jobId);
        };
    }

    // Fallback polling mechanism if SSE fails
    function startPollingFallback(jobId) {
        console.log('Starting fallback polling for job:', jobId);
        const progressText = document.getElementById('progressText');
        const progressBar = document.getElementById('progressBar');
        const progressFill = document.getElementById('progressFill');
        const progressCounter = document.getElementById('progressCounter');
        const spinner = document.getElementById('deleteSpinner');
        
        progressText.textContent = 'Using fallback progress tracking...';
        
        function pollProgress() {
            fetch(baseCheckProgressUrl + jobId)
                .then(response => response.json())
                .then(data => {
                    console.log('Fallback progress update:', data);
                    
                    if (data.status === 'not_found') {
                        console.log('Job completed or not found, stopping polling');
                        return;
                    }
                    
                    // Update progress text
                    if (data.current_game) {
                        progressText.textContent = (data.message || 'Processing...') + '\n' + data.current_game;
                    } else {
                        progressText.textContent = data.message || 'Processing...';
                    }

                    // Update progress bar if we have progress info
                    if (data.total > 0) {
                        const percentage = Math.round((data.current / data.total) * 100);
                        progressFill.style.width = percentage + '%';
                        progressCounter.textContent = `${data.current}/${data.total}`;
                        
                        // Show progress bar once we have data
                        if (progressBar.style.display === 'none') {
                            progressBar.style.display = 'block';
                        }
                    }
                    
                    // Handle completion
                    if (data.status === 'completed') {
                        progressFill.style.width = '100%';
                        setTimeout(() => {
                            spinner.style.display = 'none';
                            if (data.games_failed === 0) {
                                $.notify(data.message, 'success');
                            } else {
                                $.notify(data.message, 'warning');
                            }
                            // Refresh the page to show updated library list
                            window.location.reload();
                        }, 2000);
                        return;
                    }
                    
                    // Handle errors
                    if (data.status === 'error') {
                        deletionPending = false;
                        confirmDeleteButton.disabled = false;
                        spinner.style.display = 'none';
                        $.notify('Error: ' + data.message, 'error');
                        return;
                    }
                    
                    // Continue polling
                    setTimeout(pollProgress, 1000);
                })
                .catch(error => {
                    console.error('Polling error:', error);
                    spinner.style.display = 'none';
                    $.notify('Progress tracking failed', 'error');
                });
        }
        
        // Start polling
        setTimeout(pollProgress, 500);
    }

    // Handle bulk refresh library images
    document.querySelectorAll('.bulk-refresh-lib-images').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const libraryUuid = this.getAttribute('data-library-uuid');
            const libraryName = this.getAttribute('data-library-name');

            if (!confirm(`Are you sure you want to trigger bulk image refresh for all games in "${libraryName}"?`)) {
                return;
            }

            if (this.disabled) return;
            this.disabled = true;
            fetch(`/admin/api/library/${libraryUuid}/refresh_images`, {
                method: 'POST',
                headers: CSRFUtils.getHeaders({
                    'Content-Type': 'application/json'
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    $.notify(data.message, 'success');
                } else {
                    $.notify('Error: ' + data.message, 'error');
                }
            })
            .catch(err => {
                console.error('Error starting bulk refresh:', err);
                $.notify('Failed to start bulk image refresh.', 'error');
            }).finally(() => { this.disabled = false; });
        });
    });

    // Handle bulk refresh of library metadata and supplemental content.
    document.querySelectorAll('.bulk-refresh-lib-metadata').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const libraryUuid = this.getAttribute('data-library-uuid');
            const libraryName = this.getAttribute('data-library-name');

            if (!confirm(`Refresh metadata for every game in "${libraryName}"? This can take several minutes.`)) {
                return;
            }

            this.disabled = true;
            fetch(`/admin/api/library/${libraryUuid}/refresh_metadata`, {
                method: 'POST',
                headers: CSRFUtils.getHeaders({
                    'Content-Type': 'application/json'
                })
            })
            .then(async response => {
                const data = await response.json();
                if (!response.ok || !data.success) {
                    throw new Error(data.message || 'Could not start bulk metadata refresh.');
                }
                $.notify(data.message, 'success');
            })
            .catch(error => {
                console.error('Error starting bulk metadata refresh:', error);
                $.notify(error.message || 'Failed to start bulk metadata refresh.', 'error');
            })
            .finally(() => {
                this.disabled = false;
            });
        });
    });
});
