// India Health Dialogue - Basic Interactivity
document.addEventListener('DOMContentLoaded', function() {
    console.log('IHD JavaScript loaded successfully');

    // Tab functionality for Knowledge Hub
    const tabButtons = document.querySelectorAll('.wef-tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all tabs
            tabButtons.forEach(tab => tab.classList.remove('active'));
            // Add active class to clicked tab
            this.classList.add('active');
            
            console.log('Tab switched to:', this.dataset.tab);
        });
    });

    // Search functionality (basic)
    const searchInput = document.querySelector('input[type="text"]');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            console.log('Search query:', this.value);
            // Add search functionality here if needed
        });
    }

    // Filter tags functionality
    const filterTags = document.querySelectorAll('.filter-tag');
    filterTags.forEach(tag => {
        tag.addEventListener('click', function() {
            // Toggle active state
            this.classList.toggle('active');
            console.log('Filter toggled:', this.textContent);
        });
    });

    // Mobile menu toggle (if exists)
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mainNav = document.querySelector('.main-nav');
    
    if (mobileMenuBtn && mainNav) {
        mobileMenuBtn.addEventListener('click', function() {
            mainNav.classList.toggle('mobile-open');
            console.log('Mobile menu toggled');
        });
    }

    // Smooth scrolling for anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Button hover effects
    const ctaButtons = document.querySelectorAll('.btn, .cta-btn, .ihd-btn-primary');
    ctaButtons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Console success message
    console.log('✅ India Health Dialogue page fully loaded and interactive!');
});

// Export for potential use in other scripts
window.IHD = {
    version: '1.0.0',
    initialized: true
};