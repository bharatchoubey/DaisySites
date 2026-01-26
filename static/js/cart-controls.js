/**
 * DaisySites - Cart Controls JavaScript
 * Handles Add to Cart functionality with quantity controls
 */

function initCartControls(cartItems) {
    var controls = document.querySelectorAll('.cart-control');
    
    controls.forEach(function(control) {
        var productId = control.dataset.productId;
        var addBtn = control.querySelector('.add-to-cart-btn');
        var counter = control.querySelector('.qty-counter');
        var qtyValue = control.querySelector('.qty-value');
        var decreaseBtn = control.querySelector('.qty-decrease');
        var increaseBtn = control.querySelector('.qty-increase');
        
        // Initialize with cart data from server
        var currentQty = cartItems[productId] || 0;
        
        // If product is already in cart, show the counter
        if (currentQty > 0) {
            qtyValue.textContent = currentQty;
            addBtn.style.display = 'none';
            counter.style.display = 'flex';
        }
        
        if (addBtn) {
            addBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var token = document.querySelector('[name=csrfmiddlewaretoken]');
                var csrfValue = token ? token.value : '';
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=1&csrfmiddlewaretoken=' + csrfValue
                })
                .then(function(response) {
                    var contentType = response.headers.get('content-type');
                    if (contentType && contentType.includes('application/json')) {
                        return response.json();
                    } else {
                        throw new Error('Server error');
                    }
                })
                .then(function(data) {
                    if (data.success) {
                        currentQty = 1;
                        qtyValue.textContent = currentQty;
                        addBtn.style.display = 'none';
                        counter.style.display = 'flex';
                    } else if (data.error === 'login_required') {
                        window.location.href = '/accounts/login/';
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
                });
            };
        }
        
        if (decreaseBtn) {
            decreaseBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var token = document.querySelector('[name=csrfmiddlewaretoken]');
                var csrfValue = token ? token.value : '';
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=-1&csrfmiddlewaretoken=' + csrfValue
                })
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        currentQty--;
                        if (currentQty <= 0) {
                            currentQty = 0;
                            counter.style.display = 'none';
                            addBtn.style.display = 'inline-flex';
                        } else {
                            qtyValue.textContent = currentQty;
                        }
                    }
                });
            };
        }
        
        if (increaseBtn) {
            increaseBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                if (currentQty >= 5) {
                    return;
                }
                
                var token = document.querySelector('[name=csrfmiddlewaretoken]');
                var csrfValue = token ? token.value : '';
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=1&csrfmiddlewaretoken=' + csrfValue
                })
                .then(function(response) { return response.json(); })
                .then(function(data) {
                    if (data.success) {
                        currentQty++;
                        qtyValue.textContent = currentQty;
                    }
                });
            };
        }
    });
}
