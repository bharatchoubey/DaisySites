/**
 * DaisySites - Cart Controls JavaScript
 * Handles Add to Cart functionality with quantity controls
 */

// Get CSRF token from cookies (Django's default method)
function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function getCSRFToken() {
    // Try to get from meta tag first
    var metaToken = document.querySelector('meta[name=csrf-token]');
    if (metaToken) {
        return metaToken.getAttribute('content');
    }
    
    // Try to get from hidden input
    var inputToken = document.querySelector('[name=csrfmiddlewaretoken]');
    if (inputToken) {
        return inputToken.value;
    }
    
    // Get from cookie (Django's default)
    return getCookie('csrftoken');
}

/**
 * Update the cart badge in navbar (desktop + mobile)
 */
function updateCartBadge(count) {
    // Desktop badge
    var desktopBadge = document.getElementById('cart-badge');
    var desktopLink = document.querySelector('.nav-cart-link');
    // Mobile badge
    var mobileBadge = document.querySelector('.sidenav-badge');
    var mobileLink = document.querySelector('.sidenav .cart-badge') ?
        document.querySelector('.sidenav .cart-badge').parentElement : null;

    if (count > 0) {
        // Desktop
        if (desktopBadge) {
            desktopBadge.textContent = count;
            desktopBadge.style.animation = 'none';
            desktopBadge.offsetHeight; // trigger reflow
            desktopBadge.style.animation = '';
        } else if (desktopLink) {
            var badge = document.createElement('span');
            badge.className = 'cart-badge';
            badge.id = 'cart-badge';
            badge.textContent = count;
            desktopLink.appendChild(badge);
        }
        // Mobile
        if (mobileBadge) {
            mobileBadge.textContent = count;
        }
    } else {
        // Remove badges when cart is empty
        if (desktopBadge) desktopBadge.remove();
        if (mobileBadge) mobileBadge.remove();
    }
}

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
        
        function showCounter() {
            if (addBtn) addBtn.classList.add('hidden');
            if (counter) counter.classList.add('show');
        }
        
        function showAddBtn() {
            if (counter) counter.classList.remove('show');
            // Small delay to let counter fade before showing add btn
            setTimeout(function() {
                if (addBtn) addBtn.classList.remove('hidden');
            }, 80);
        }
        
        // If product is already in cart, show the counter
        if (currentQty > 0) {
            if (qtyValue) qtyValue.textContent = currentQty;
            showCounter();
        } else {
            if (counter) counter.classList.remove('show');
            if (addBtn) addBtn.classList.remove('hidden');
        }
        
        if (addBtn) {
            addBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var csrfValue = getCSRFToken();
                if (!csrfValue) {
                    alert('Please refresh the page and try again.');
                    return false;
                }
                
                // Disable button during request
                addBtn.disabled = true;
                addBtn.style.opacity = '0.6';
                addBtn.style.cursor = 'wait';
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=1&csrfmiddlewaretoken=' + csrfValue,
                    credentials: 'same-origin'
                })
                .then(function(response) {
                    if (response.status === 401 || response.status === 403) {
                        window.location.href = '/accounts/login/';
                        return null;
                    }
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(function(data) {
                    if (!data) return;
                    
                    addBtn.disabled = false;
                    addBtn.style.opacity = '1';
                    addBtn.style.cursor = 'pointer';
                    
                    if (data.success) {
                        currentQty = 1;
                        if (qtyValue) qtyValue.textContent = currentQty;
                        showCounter();
                        if (data.cart_count !== undefined) updateCartBadge(data.cart_count);
                    } else if (data.error === 'login_required') {
                        window.location.href = '/accounts/login/';
                    } else {
                        alert(data.message || 'Failed to add product to cart. Please try again.');
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
                    addBtn.disabled = false;
                    addBtn.style.opacity = '1';
                    addBtn.style.cursor = 'pointer';
                    alert('An error occurred. Please try again.');
                });
                
                return false;
            };
        }
        
        if (decreaseBtn) {
            decreaseBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var csrfValue = getCSRFToken();
                if (!csrfValue) return;
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=-1&csrfmiddlewaretoken=' + csrfValue,
                    credentials: 'same-origin'
                })
                .then(function(response) {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(function(data) {
                    if (data.success) {
                        currentQty--;
                        if (currentQty <= 0) {
                            currentQty = 0;
                            showAddBtn();
                        } else {
                            if (qtyValue) qtyValue.textContent = currentQty;
                        }
                        if (data.cart_count !== undefined) updateCartBadge(data.cart_count);
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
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
                
                var csrfValue = getCSRFToken();
                if (!csrfValue) return;
                
                fetch('/cart/add/' + productId + '/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfValue
                    },
                    body: 'quantity=1&csrfmiddlewaretoken=' + csrfValue,
                    credentials: 'same-origin'
                })
                .then(function(response) {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(function(data) {
                    if (data.success) {
                        currentQty++;
                        if (qtyValue) qtyValue.textContent = currentQty;
                        if (data.cart_count !== undefined) updateCartBadge(data.cart_count);
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
                });
            };
        }
    });
}
