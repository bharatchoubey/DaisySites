/**
 * DaisySites - Register Page JavaScript
 * Handles date of birth picker and age calculation
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize datepicker for date of birth
    var dobPicker = document.querySelector('#date_of_birth');
    
    if (dobPicker) {
        var today = new Date();
        var maxDate = new Date(today.getFullYear() - 18, today.getMonth(), today.getDate()); // Must be at least 18
        var minDate = new Date(today.getFullYear() - 120, today.getMonth(), today.getDate()); // Max 120 years old
        
        M.Datepicker.init(dobPicker, {
            format: 'yyyy-mm-dd',
            maxDate: maxDate,
            minDate: minDate,
            yearRange: [1900, today.getFullYear() - 18],
            defaultDate: new Date(1990, 0, 1),
            setDefaultDate: false,
            autoClose: true,
            onSelect: function(date) {
                calculateAge(date);
            }
        });
    }
    
    // Calculate age function
    function calculateAge(birthDate) {
        var today = new Date();
        var age = today.getFullYear() - birthDate.getFullYear();
        var monthDiff = today.getMonth() - birthDate.getMonth();
        
        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
            age--;
        }
        
        var ageField = document.getElementById('calculated_age');
        if (ageField) {
            ageField.value = age + ' years';
        }
    }
});
