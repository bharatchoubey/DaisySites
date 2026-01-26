/**
 * DaisySites - Messages/Toast JavaScript
 * Shows Django messages as Materialize toasts
 */

function showMessages(messages) {
    if (!messages || messages.length === 0) return;
    
    document.addEventListener('DOMContentLoaded', function() {
        messages.forEach(function(msg) {
            var colorClass = 'blue';
            if (msg.tags === 'error') {
                colorClass = 'red';
            } else if (msg.tags === 'success') {
                colorClass = 'green';
            } else if (msg.tags === 'warning') {
                colorClass = 'orange';
            }
            
            M.toast({
                html: msg.text,
                classes: colorClass
            });
        });
    });
}
