/**
 * Indrajit Ghosh - Portfolio Website JS Utilities
 */

document.addEventListener('DOMContentLoaded', function() {
    // 1. Scroll-responsive Navigation Bar
    const mainNav = document.getElementById('mainNav');
    
    function checkScroll() {
        if (window.scrollY > 50) {
            mainNav.classList.add('scrolled');
        } else {
            mainNav.classList.remove('scrolled');
        }
    }
    
    // Check initial scroll state
    checkScroll();
    
    // Add scroll listener
    window.addEventListener('scroll', checkScroll);

    // 2. Auto-dismiss Flash Alerts
    // Automatically close alert banners after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            // Using Bootstrap's built-in alert close mechanism
            const closeButton = alert.querySelector('.btn-close');
            if (closeButton) {
                // Check if Bootstrap is available
                if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
                    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                    bsAlert.close();
                } else {
                    // Fallback to vanilla fade & remove
                    alert.style.opacity = '0';
                    alert.style.transition = 'opacity 0.6s ease';
                    setTimeout(() => alert.remove(), 600);
                }
            }
        }, 5000);
    });

    // 3. Simple Form Submitting State Indication
    const contactForm = document.querySelector('form');
    if (contactForm) {
        contactForm.addEventListener('submit', function() {
            const submitBtn = contactForm.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Sending...';
            }
        });
    }
});
