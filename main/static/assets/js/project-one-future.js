// Project One Future - Elite JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all animations and interactions
    initializeProjectOneFuture();
});

function initializeProjectOneFuture() {
    // Initialize scroll animations
    initializeScrollAnimations();
    
    // Initialize particle animations
    initializeParticleAnimations();
    
    // Initialize hexagon animations
    initializeHexagonAnimations();
    
    // Initialize mission circle animations  
    initializeMissionAnimations();
    
    // Initialize feature card animations
    initializeFeatureAnimations();
    
    // Initialize objective card animations
    initializeObjectiveAnimations();
    
    // Initialize impact animations
    initializeImpactAnimations();
}

// Scroll-triggered animations
function initializeScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
            }
        });
    }, observerOptions);

    // Observe all sections
    const sections = document.querySelectorAll('section');
    sections.forEach(section => {
        observer.observe(section);
    });

    // Observe cards and special elements
    const cards = document.querySelectorAll('.pof-feature-card, .objective-card, .impact-card-elite, .human-welfare-card');
    cards.forEach(card => {
        observer.observe(card);
    });
}

// Enhanced particle animations
function initializeParticleAnimations() {
    const particles = document.querySelectorAll('.particle');
    
    particles.forEach((particle, index) => {
        // Add random size variation
        const size = Math.random() * 3 + 2;
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';
        
        // Add random opacity
        const opacity = Math.random() * 0.4 + 0.1;
        particle.style.opacity = opacity;
        
        // Add random animation delay
        const delay = Math.random() * 20;
        particle.style.animationDelay = `-${delay}s`;
        
        // Add mouse interaction
        particle.addEventListener('mouseenter', () => {
            particle.style.transform = `scale(${Math.random() * 2 + 1})`;
            particle.style.transition = 'transform 0.3s ease';
        });
        
        particle.addEventListener('mouseleave', () => {
            particle.style.transform = 'scale(1)';
        });
    });
}

// Hexagon segment animations
function initializeHexagonAnimations() {
    const hexagonSegments = document.querySelectorAll('.hexagon-segment');
    
    hexagonSegments.forEach((segment, index) => {
        // Add hover effects
        segment.addEventListener('mouseenter', () => {
            segment.style.transform = 'scale(1.1)';
            segment.style.filter = 'brightness(1.2)';
            segment.style.transition = 'all 0.3s ease';
        });
        
        segment.addEventListener('mouseleave', () => {
            segment.style.transform = 'scale(1)';
            segment.style.filter = 'brightness(1)';
        });
        
        // Add click animation
        segment.addEventListener('click', () => {
            segment.style.animation = 'none';
            setTimeout(() => {
                segment.style.animation = `pulse-segment 0.5s ease-in-out`;
            }, 10);
        });
    });
}

// Mission circle animations
function initializeMissionAnimations() {
    const missionRings = document.querySelectorAll('.mission-ring');
    const globeRings = document.querySelectorAll('.globe-ring');
    
    // Add interactive hover effects to mission rings
    missionRings.forEach(ring => {
        ring.addEventListener('mouseenter', () => {
            ring.style.borderColor = 'rgba(251, 191, 36, 0.6)';
            ring.style.borderWidth = '3px';
            ring.style.transition = 'all 0.3s ease';
        });
        
        ring.addEventListener('mouseleave', () => {
            ring.style.borderColor = 'rgba(255, 255, 255, 0.2)';
            ring.style.borderWidth = '2px';
        });
    });
    
    // Add interactive hover effects to globe rings
    globeRings.forEach(ring => {
        ring.addEventListener('mouseenter', () => {
            ring.style.borderColor = 'rgba(16, 185, 129, 0.6)';
            ring.style.borderWidth = '3px';
            ring.style.transition = 'all 0.3s ease';
        });
        
        ring.addEventListener('mouseleave', () => {
            ring.style.borderColor = 'rgba(16, 185, 129, 0.3)';
            ring.style.borderWidth = '2px';
        });
    });
}

// Feature card animations
function initializeFeatureAnimations() {
    const featureCards = document.querySelectorAll('.pof-feature-card');
    
    featureCards.forEach(card => {
        // Add staggered entrance animation
        const delay = Math.random() * 0.5;
        card.style.animationDelay = `${delay}s`;
        
        // Add enhanced hover effect
        card.addEventListener('mouseenter', () => {
            const icon = card.querySelector('.feature-icon');
            if (icon) {
                icon.style.transform = 'scale(1.1) rotate(5deg)';
                icon.style.transition = 'transform 0.3s ease';
            }
        });
        
        card.addEventListener('mouseleave', () => {
            const icon = card.querySelector('.feature-icon');
            if (icon) {
                icon.style.transform = 'scale(1) rotate(0deg)';
            }
        });
        
        // Add click ripple effect
        card.addEventListener('click', (e) => {
            createRippleEffect(e, card);
        });
    });
}

// Objective card animations
function initializeObjectiveAnimations() {
    const objectiveCards = document.querySelectorAll('.objective-card');
    
    objectiveCards.forEach((card, index) => {
        // Add staggered entrance
        card.style.animationDelay = `${index * 0.2}s`;
        
        // Add number pulsing animation
        const number = card.querySelector('.objective-number');
        if (number) {
            card.addEventListener('mouseenter', () => {
                number.style.animation = 'pulse 0.6s ease-in-out';
                setTimeout(() => {
                    number.style.animation = '';
                }, 600);
            });
        }
        
        // Add progressive reveal of list items
        const listItems = card.querySelectorAll('li');
        card.addEventListener('mouseenter', () => {
            listItems.forEach((item, itemIndex) => {
                setTimeout(() => {
                    item.style.opacity = '1';
                    item.style.transform = 'translateX(0)';
                    item.style.transition = 'all 0.3s ease';
                }, itemIndex * 100);
            });
        });
    });
}

// Impact animations
function initializeImpactAnimations() {
    const impactCards = document.querySelectorAll('.impact-card-elite');
    
    impactCards.forEach((card, index) => {
        // Add staggered entrance
        card.style.animationDelay = `${index * 0.3}s`;
        
        // Add icon rotation on hover
        const icon = card.querySelector('.impact-icon-elite');
        if (icon) {
            card.addEventListener('mouseenter', () => {
                icon.style.transform = 'rotate(360deg) scale(1.1)';
                icon.style.transition = 'transform 0.6s ease';
            });
            
            card.addEventListener('mouseleave', () => {
                icon.style.transform = 'rotate(0deg) scale(1)';
            });
        }
        
        // Add list item animation
        const listItems = card.querySelectorAll('li');
        card.addEventListener('mouseenter', () => {
            listItems.forEach((item, itemIndex) => {
                setTimeout(() => {
                    item.style.color = '#10b981';
                    item.style.transition = 'color 0.3s ease';
                }, itemIndex * 150);
            });
        });
        
        card.addEventListener('mouseleave', () => {
            listItems.forEach(item => {
                item.style.color = '#e2e8f0';
            });
        });
    });
}

// Utility function for ripple effect
function createRippleEffect(event, element) {
    const ripple = document.createElement('div');
    const rect = element.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const x = event.clientX - rect.left - size / 2;
    const y = event.clientY - rect.top - size / 2;
    
    ripple.style.cssText = `
        position: absolute;
        width: ${size}px;
        height: ${size}px;
        left: ${x}px;
        top: ${y}px;
        background: radial-gradient(circle, rgba(255,255,255,0.3) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
        animation: ripple 0.6s ease-out;
    `;
    
    element.style.position = 'relative';
    element.style.overflow = 'hidden';
    element.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
}

// Add CSS animations dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple {
        0% {
            transform: scale(0);
            opacity: 1;
        }
        100% {
            transform: scale(1);
            opacity: 0;
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.1);
        }
    }
    
    .animate-in {
        opacity: 1 !important;
        transform: translateY(0) !important;
        transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    section {
        opacity: 0;
        transform: translateY(30px);
    }
    
    .pof-feature-card,
    .objective-card,
    .impact-card-elite,
    .human-welfare-card {
        opacity: 0;
        transform: translateY(20px);
    }
`;

document.head.appendChild(style);

// Smooth scroll for navigation links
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

// Add scroll progress indicator
function addScrollProgress() {
    const progressBar = document.createElement('div');
    progressBar.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 0%;
        height: 4px;
        background: linear-gradient(90deg, #fbbf24, #f59e0b);
        z-index: 9999;
        transition: width 0.1s ease;
    `;
    
    document.body.appendChild(progressBar);
    
    window.addEventListener('scroll', () => {
        const scrollPercent = (window.scrollY / (document.documentElement.scrollHeight - window.innerHeight)) * 100;
        progressBar.style.width = scrollPercent + '%';
    });
}

// Initialize scroll progress
addScrollProgress();

// Add performance monitoring
function addPerformanceMonitoring() {
    // Monitor animation performance
    let animationCount = 0;
    const observer = new PerformanceObserver((list) => {
        list.getEntries().forEach((entry) => {
            if (entry.entryType === 'measure' && entry.name.includes('animation')) {
                animationCount++;
                if (animationCount > 100) {
                    // Reduce animation complexity if too many animations
                    document.body.classList.add('reduced-motion');
                }
            }
        });
    });
    
    observer.observe({ entryTypes: ['measure'] });
}

// Initialize performance monitoring
addPerformanceMonitoring();