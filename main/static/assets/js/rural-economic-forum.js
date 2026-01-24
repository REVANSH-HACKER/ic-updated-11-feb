// Rural Economic Forum Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('Rural Economic Forum page loaded');
    
    // Initialize smooth animations on scroll
    initScrollAnimations();
    
    // Initialize card interactions
    initCardInteractions();
    
    // Initialize scroll-to-section functionality
    initScrollToSection();
});

function initScrollAnimations() {
    // Create intersection observer for fade-in animations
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

    // Observe all animated elements
    const animatedElements = document.querySelectorAll('.ref-about-card, .ref-theme-card, .ref-sector-card, .ref-objective-card');
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

function initCardInteractions() {
    // Add enhanced hover effects for cards
    const cards = document.querySelectorAll('.ref-about-card, .ref-theme-card, .ref-sector-card');
    
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05) rotateY(5deg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1) rotateY(0deg)';
        });
    });
    
    // Add click effects for objective cards
    const objectiveCards = document.querySelectorAll('.ref-objective-card');
    objectiveCards.forEach(card => {
        card.addEventListener('click', function() {
            // Add a pulse effect
            this.style.animation = 'pulse 0.3s ease';
            setTimeout(() => {
                this.style.animation = '';
            }, 300);
        });
    });
}

function initScrollToSection() {
    // Smooth scroll functionality for internal links
    const links = document.querySelectorAll('a[href^="#"]');
    
    links.forEach(link => {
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
}

// Add some dynamic visual effects
function addDynamicEffects() {
    // Add floating animation to the REF logo
    const logo = document.querySelector('.ref-logo-image');
    if (logo) {
        logo.style.animation = 'float 6s ease-in-out infinite';
    }
    
    // Add staggered animations to theme cards
    const themeCards = document.querySelectorAll('.ref-theme-card');
    themeCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });
}

// CSS animations added via JavaScript
const style = document.createElement('style');
style.textContent = `
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .ref-logo-image {
        animation: float 6s ease-in-out infinite;
    }
`;
document.head.appendChild(style);

// Initialize dynamic effects when page loads
document.addEventListener('DOMContentLoaded', addDynamicEffects);