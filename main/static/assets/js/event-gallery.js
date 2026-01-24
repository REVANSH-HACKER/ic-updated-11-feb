// Event Gallery Page JavaScript - Professional Elite Implementation

document.addEventListener('DOMContentLoaded', function() {
    console.log('Event Gallery page initialized');
    
    // Initialize components
    initializeNavigation();
    initializeEventFilters();
    initializeEventModals();
    
    // Mobile menu functionality
    function initializeNavigation() {
        const hamburgerMenu = document.getElementById('hamburgerMenu');
        const mobileMenuOverlay = document.getElementById('mobileMenuOverlay');
        const mobileMenuClose = document.getElementById('mobileMenuClose');
        
        if (hamburgerMenu && mobileMenuOverlay) {
            hamburgerMenu.addEventListener('click', function() {
                mobileMenuOverlay.classList.add('active');
                hamburgerMenu.classList.add('active');
            });
        }
        
        if (mobileMenuClose && mobileMenuOverlay) {
            mobileMenuClose.addEventListener('click', function() {
                mobileMenuOverlay.classList.remove('active');
                hamburgerMenu.classList.remove('active');
            });
        }
        
        // Close mobile menu when clicking outside
        if (mobileMenuOverlay) {
            mobileMenuOverlay.addEventListener('click', function(e) {
                if (e.target === mobileMenuOverlay) {
                    mobileMenuOverlay.classList.remove('active');
                    hamburgerMenu.classList.remove('active');
                }
            });
        }
    }
    
    // Event filter functionality
    function initializeEventFilters() {
        const filterTabs = document.querySelectorAll('.event-filter-tab');
        const eventItems = document.querySelectorAll('.event-gallery-item');
        
        filterTabs.forEach(tab => {
            tab.addEventListener('click', function() {
                const category = this.getAttribute('data-category');
                
                // Update active tab
                filterTabs.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
                
                // Filter events
                eventItems.forEach(item => {
                    const itemCategory = item.getAttribute('data-category');
                    
                    if (category === 'all' || itemCategory === category) {
                        item.classList.remove('hidden');
                        setTimeout(() => {
                            item.style.opacity = '1';
                            item.style.transform = 'scale(1)';
                        }, 50);
                    } else {
                        item.style.opacity = '0';
                        item.style.transform = 'scale(0.95)';
                        setTimeout(() => {
                            item.classList.add('hidden');
                        }, 300);
                    }
                });
            });
        });
    }
    
    // Event modal functionality
    function initializeEventModals() {
        // Placeholder for modal functionality
        // This would be implemented when modals are needed
        console.log('Event modals initialized');
    }
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add scroll animation effects
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe event cards for animation
    document.querySelectorAll('.event-gallery-card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });
});

// Global modal functions (if needed)
function openEventModal(eventId) {
    console.log('Opening event modal for:', eventId);
    // Modal implementation would go here
}

function closeEventModal() {
    console.log('Closing event modal');
    // Modal close implementation would go here
}