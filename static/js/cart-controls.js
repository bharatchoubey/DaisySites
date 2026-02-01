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
            if (addBtn) addBtn.style.display = 'none';
            if (counter) {
                counter.style.display = 'flex';
                counter.classList.add('show');
            }
        } else {
            if (counter) {
                counter.style.display = 'none';
                counter.classList.remove('show');
            }
            if (addBtn) addBtn.style.display = 'inline-flex';
        }
        
        if (addBtn) {
            addBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var csrfValue = getCSRFToken();
                if (!csrfValue) {
                    console.error('CSRF token not found');
                    alert('Please refresh the page and try again.');
                    return;
                }
                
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
                    var contentType = response.headers.get('content-type');
                    if (contentType && contentType.includes('application/json')) {
                        return response.json();
                    } else {
                        throw new Error('Server error');
                    }
                })
                .then(function(response) {
                    if (response.status === 401 || response.status === 403) {
                        window.location.href = '/accounts/login/';
                        return;
                    }
                    return response.json();
                })
                .then(function(data) {
                    if (!data) return;
                    
                    if (data.success) {
                        currentQty = 1;
                        if (qtyValue) qtyValue.textContent = currentQty;
                        if (addBtn) addBtn.style.display = 'none';
                        if (counter) {
                            counter.style.display = 'flex';
                            counter.classList.add('show');
                        }
                    } else if (data.error === 'login_required') {
                        window.location.href = '/accounts/login/';
                    } else {
                        console.error('Error:', data.message || 'Unknown error');
                        alert(data.message || 'Failed to add product to cart. Please try again.');
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
                    alert('An error occurred. Please refresh the page and try again.');
                });
            };
        }
        
        if (decreaseBtn) {
            decreaseBtn.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                var csrfValue = getCSRFToken();
                if (!csrfValue) {
                    console.error('CSRF token not found');
                    return;
                }
                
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
                            if (counter) {
                                counter.style.display = 'none';
                                counter.classList.remove('show');
                            }
                            if (addBtn) {
                                addBtn.style.display = 'inline-flex';
                            }
                        } else {
                            if (qtyValue) qtyValue.textContent = currentQty;
                            if (counter && !counter.classList.contains('show')) {
                                counter.style.display = 'flex';
                                counter.classList.add('show');
                            }
                        }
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
                if (!csrfValue) {
                    console.error('CSRF token not found');
                    return;
                }
                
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
                    }
                })
                .catch(function(error) {
                    console.error('Error:', error);
                });
            };
        }
    });
}
