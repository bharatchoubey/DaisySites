/**
 * DaisySites - Main JavaScript File
 * Materialize CSS initializations
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // Sidenav (Mobile Navigation)
    var sidenavElems = document.querySelectorAll('.sidenav');
    M.Sidenav.init(sidenavElems);
    
    // Dropdowns
    var dropdownElems = document.querySelectorAll('.dropdown-trigger');
    M.Dropdown.init(dropdownElems, {
        coverTrigger: false,
        constrainWidth: false
    });
    
    // Select Elements
    var selectElems = document.querySelectorAll('select');
    M.FormSelect.init(selectElems);
    
    // Datepicker
    var datepickerElems = document.querySelectorAll('.datepicker');
    M.Datepicker.init(datepickerElems, {
        format: 'yyyy-mm-dd',
        minDate: new Date(),
        autoClose: true
    });
    
    // Timepicker
    var timepickerElems = document.querySelectorAll('.timepicker');
    M.Timepicker.init(timepickerElems, {
        twelveHour: true,
        autoClose: true
    });
    
    // Modals
    var modalElems = document.querySelectorAll('.modal');
    M.Modal.init(modalElems);
    
    // Tooltips
    var tooltipElems = document.querySelectorAll('.tooltipped');
    M.Tooltip.init(tooltipElems);
    
    // Materialbox (Image Zoom)
    var materialboxElems = document.querySelectorAll('.materialboxed');
    M.Materialbox.init(materialboxElems);
    
    // Collapsible
    var collapsibleElems = document.querySelectorAll('.collapsible');
    M.Collapsible.init(collapsibleElems);
    
    // Hero Carousel (Home Page)
    var heroCarouselElems = document.querySelectorAll('.hero-carousel');
    if (heroCarouselElems.length > 0) {
        M.Carousel.init(heroCarouselElems, {
            fullWidth: true,
            indicators: true,
            duration: 300,
            numVisible: 1
        });
        
        // Auto-slide every 5 seconds
        var heroCarousel = M.Carousel.getInstance(document.querySelector('.hero-carousel'));
        if (heroCarousel) {
            setInterval(function() {
                heroCarousel.next();
            }, 5000);
        }
    }
    
    // Auto-resize textareas
    var textareas = document.querySelectorAll('textarea');
    textareas.forEach(function(textarea) {
        M.textareaAutoResize(textarea);
    });
    
    // Update text fields (for pre-filled values)
    M.updateTextFields();
    
});
