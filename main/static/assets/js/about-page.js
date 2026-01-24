// About Page JavaScript - Pixel Perfect React Functionality Match

// Strategic Goals Carousel State
let aboutPageCurrentSlide = 0;
const aboutTotalSlides = 5;

// Initialize about page functionality
document.addEventListener('DOMContentLoaded', function() {
    initializeCarousel();
    initializeAnimations();
    initializeNewsletterForm();
    initializeObservers();
});

// Strategic Goals Carousel Functions
function initializeCarousel() {
    // Auto-advance carousel every 8 seconds
    setInterval(() => {
        nextSlide();
    }, 8000);
    
    // Initialize keyboard navigation
    document.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft') {
            previousSlide();
        } else if (e.key === 'ArrowRight') {
            nextSlide();
        }
    });
}

function nextSlide() {
    aboutPageCurrentSlide = (aboutPageCurrentSlide + 1) % aboutTotalSlides;
    updateCarousel();
}

function previousSlide() {
    aboutPageCurrentSlide = (aboutPageCurrentSlide - 1 + aboutTotalSlides) % aboutTotalSlides;
    updateCarousel();
}

function goToSlide(slideIndex) {
    aboutPageCurrentSlide = slideIndex;
    updateCarousel();
}

function updateCarousel() {
    // Update slides
    const slides = document.querySelectorAll('.carousel-slide');
    slides.forEach((slide, index) => {
        slide.classList.toggle('active', index === aboutPageCurrentSlide);
    });
    
    // Update indicators
    const indicators = document.querySelectorAll('.indicator');
    indicators.forEach((indicator, index) => {
        indicator.classList.toggle('active', index === aboutPageCurrentSlide);
    });
    
    // Update thumbnails
    const thumbnails = document.querySelectorAll('.thumbnail');
    thumbnails.forEach((thumbnail, index) => {
        thumbnail.classList.toggle('active', index === aboutPageCurrentSlide);
    });
}

// Animation Observers for scroll-triggered animations
function initializeObservers() {
    // Create intersection observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                
                // Trigger counter animations for stats
                if (entry.target.classList.contains('stat-value')) {
                    animateCounter(entry.target);
                }
            }
        });
    }, observerOptions);
    
    // Observe elements that need scroll animations
    const animatedElements = document.querySelectorAll([
        '.stat-item',
        '.mission-visual',
        '.mission-content',
        '.highlight-item',
        '.ecosystem-card',
        '.feature-item'
    ].join(','));
    
    animatedElements.forEach(el => observer.observe(el));
}

// Counter animation for statistics
function animateCounter(element) {
    const target = element.textContent;
    const number = parseInt(target.replace(/\D/g, ''));
    const suffix = target.replace(/[\d\s]/g, '');
    
    if (isNaN(number)) return;
    
    let current = 0;
    const increment = number / 50; // 50 steps for smooth animation
    const timer = setInterval(() => {
        current += increment;
        if (current >= number) {
            current = number;
            clearInterval(timer);
        }
        element.textContent = Math.floor(current) + suffix;
    }, 40); // 40ms intervals for 2-second total animation
}

// Advanced animations initialization
function initializeAnimations() {
    // Add staggered animation delays for grid items
    const statItems = document.querySelectorAll('.stat-item');
    statItems.forEach((item, index) => {
        item.style.animationDelay = `${index * 0.1}s`;
    });
    
    const highlightItems = document.querySelectorAll('.highlight-item');
    highlightItems.forEach((item, index) => {
        item.style.animationDelay = `${index * 0.1}s`;
    });
    
    const featureItems = document.querySelectorAll('.feature-item');
    featureItems.forEach((item, index) => {
        item.style.animationDelay = `${index * 0.1}s`;
    });
    
    // Initialize particle random positions
    const particles = document.querySelectorAll('.particle');
    particles.forEach(particle => {
        const randomX = Math.random() * 100;
        const randomY = Math.random() * 100;
        particle.style.left = randomX + '%';
        particle.style.top = randomY + '%';
        
        // Add random animation delays
        const randomDelay = Math.random() * 2;
        particle.style.animationDelay = randomDelay + 's';
    });
}

// Newsletter subscription functionality
function initializeNewsletterForm() {
    const form = document.querySelector('.newsletter-form');
    if (form) {
        form.addEventListener('submit', subscribeNewsletter);
    }
}

function subscribeNewsletter(event) {
    event.preventDefault();
    
    const form = event.target;
    const email = form.querySelector('input[type="email"]').value;
    const button = form.querySelector('.newsletter-button');
    
    if (!email || !isValidEmail(email)) {
        showNotification('Please enter a valid email address', 'error');
        return;
    }
    
    // Show loading state
    const originalText = button.innerHTML;
    button.innerHTML = 'Subscribing...';
    button.disabled = true;
    
    // Simulate API call (replace with actual endpoint)
    setTimeout(() => {
        // Reset button
        button.innerHTML = originalText;
        button.disabled = false;
        
        // Clear form
        form.querySelector('input[type="email"]').value = '';
        
        // Show success message
        showNotification('Thank you for subscribing! You\'ll receive updates from IChamber.', 'success');
    }, 2000);
}

// Email validation helper
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Notification system
function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => notification.remove());
    
    // Create notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-message">${message}</span>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
            </button>
        </div>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 10000;
        max-width: 400px;
        padding: 1rem;
        border-radius: 0.75rem;
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
        color: white;
        animation: slideInNotification 0.3s ease-out;
        ${type === 'success' ? 'background: linear-gradient(135deg, rgba(34, 197, 94, 0.2), rgba(59, 130, 246, 0.2));' : ''}
        ${type === 'error' ? 'background: linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(249, 115, 22, 0.2));' : ''}
        ${type === 'info' ? 'background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(147, 51, 234, 0.2));' : ''}
    `;
    
    // Add animation keyframes if not already added
    if (!document.querySelector('#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            @keyframes slideInNotification {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
            .notification-content {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 1rem;
            }
            .notification-close {
                background: none;
                border: none;
                color: white;
                cursor: pointer;
                padding: 0.25rem;
                border-radius: 0.25rem;
                transition: background-color 0.2s ease;
            }
            .notification-close:hover {
                background: rgba(255, 255, 255, 0.1);
            }
        `;
        document.head.appendChild(style);
    }
    
    // Add to document
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentElement) {
            notification.style.animation = 'slideInNotification 0.3s ease-out reverse';
            setTimeout(() => notification.remove(), 300);
        }
    }, 5000);
}

// Smooth scrolling for anchor links
document.addEventListener('click', function(e) {
    const link = e.target.closest('a[href^="#"]');
    if (link) {
        e.preventDefault();
        const targetId = link.getAttribute('href').substring(1);
        const targetElement = document.getElementById(targetId);
        
        if (targetElement) {
            targetElement.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    }
});

// Performance optimization: Throttled scroll handler
let scrollTimeout;
window.addEventListener('scroll', function() {
    if (scrollTimeout) {
        clearTimeout(scrollTimeout);
    }
    
    scrollTimeout = setTimeout(function() {
        // Handle parallax effects for background elements
        const scrolled = window.pageYOffset;
        const parallaxElements = document.querySelectorAll('.gradient-mesh-1, .gradient-mesh-2');
        
        parallaxElements.forEach(element => {
            const speed = element.classList.contains('gradient-mesh-1') ? 0.3 : 0.5;
            const yPos = -(scrolled * speed);
            element.style.transform = `translate3d(0, ${yPos}px, 0)`;
        });
    }, 10);
}, { passive: true });

// Handle window resize for responsive adjustments
window.addEventListener('resize', function() {
    // Recalculate particle positions on resize
    const particles = document.querySelectorAll('.particle');
    particles.forEach(particle => {
        const randomX = Math.random() * 100;
        const randomY = Math.random() * 100;
        particle.style.left = randomX + '%';
        particle.style.top = randomY + '%';
    });
});

// Accessibility improvements
document.addEventListener('keydown', function(e) {
    // Skip to main content
    if (e.key === 'Tab' && !e.shiftKey && document.activeElement === document.body) {
        e.preventDefault();
        const mainContent = document.querySelector('main');
        if (mainContent) {
            mainContent.focus();
        }
    }
});

// Loading state management
window.addEventListener('load', function() {
    // Add loaded class for any final animations
    document.body.classList.add('page-loaded');
    
    // Initialize any remaining animations
    setTimeout(() => {
        const delayedAnimations = document.querySelectorAll('[data-animate-delay]');
        delayedAnimations.forEach(element => {
            const delay = parseInt(element.dataset.animateDelay) || 0;
            setTimeout(() => {
                element.classList.add('animate-in');
            }, delay);
        });
    }, 100);
});

// Error handling for images
document.addEventListener('error', function(e) {
    if (e.target.tagName === 'IMG') {
        console.warn('Image failed to load:', e.target.src);
        // Could add fallback image logic here
        e.target.style.opacity = '0.5';
    }
}, true);

// Debug mode (only in development)
if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    window.aboutPageDebug = {
        currentSlide: () => aboutPageCurrentSlide,
        goToSlide: goToSlide,
        showNotification: showNotification,
        animateCounter: animateCounter
    };
    console.log('About page debug tools available at window.aboutPageDebug');
}