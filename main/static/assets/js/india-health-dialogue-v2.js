// India Health Dialogue V2 Page JavaScript - Following Rural Economic Forum Structure

document.addEventListener('DOMContentLoaded', function() {
    console.log('India Health Dialogue V2 page loaded');
    
    // Initialize smooth animations on scroll
    initScrollAnimations();
    
    // Initialize card interactions
    initCardInteractions();
    
    // Initialize scroll-to-section functionality
    initScrollToSection();
    
    // Initialize dynamic visual effects
    addDynamicEffects();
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
    const animatedElements = document.querySelectorAll(
        '.ihd-v2-about-card, .ihd-v2-theme-card, .ihd-v2-sector-card, .ihd-v2-objective-card, .ihd-v2-pathway-card, .ihd-v2-partner-card, .ihd-v2-stat-card'
    );
    
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

function initCardInteractions() {
    // Add enhanced hover effects for about cards
    const aboutCards = document.querySelectorAll('.ihd-v2-about-card');
    aboutCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px) scale(1.02) rotateY(2deg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1) rotateY(0deg)';
        });
    });

    // Add enhanced hover effects for theme cards
    const themeCards = document.querySelectorAll('.ihd-v2-theme-card');
    themeCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px) scale(1.02) rotateY(2deg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1) rotateY(0deg)';
        });
    });

    // Add enhanced hover effects for sector cards
    const sectorCards = document.querySelectorAll('.ihd-v2-sector-card');
    sectorCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px) rotateX(5deg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) rotateX(0deg)';
        });
    });
    
    // Add click effects for objective cards
    const objectiveCards = document.querySelectorAll('.ihd-v2-objective-card');
    objectiveCards.forEach(card => {
        card.addEventListener('click', function() {
            // Add a pulse effect
            this.style.animation = 'ihd-pulse 0.3s ease';
            setTimeout(() => {
                this.style.animation = '';
            }, 300);
        });
    });

    // Add pathway card interactions
    const pathwayCards = document.querySelectorAll('.ihd-v2-pathway-card');
    pathwayCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px) scale(1.01)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });

    // Add partner card interactions
    const partnerCards = document.querySelectorAll('.ihd-v2-partner-card');
    partnerCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });

    // Add stat card interactions
    const statCards = document.querySelectorAll('.ihd-v2-stat-card');
    statCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) rotateY(5deg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) rotateY(0deg)';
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

// Add dynamic visual effects
function addDynamicEffects() {
    // Add floating animation to the IHD logo
    const logo = document.querySelector('.hero-logo');
    if (logo) {
        logo.style.animation = 'ihd-float 6s ease-in-out infinite';
    }
    
    // Add staggered animations to theme cards
    const themeCards = document.querySelectorAll('.ihd-v2-theme-card');
    themeCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.15}s`;
    });

    // Add staggered animations to objective cards
    const objectiveCards = document.querySelectorAll('.ihd-v2-objective-card');
    objectiveCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });

    // Add parallax effect to hero section
    initParallaxEffect();

    // Add number counting animation
    initNumberCounters();
}

function initParallaxEffect() {
    const hero = document.querySelector('.ihd-v2-hero');
    if (!hero) return;

    window.addEventListener('scroll', () => {
        const scrolled = window.pageYOffset;
        const parallax = scrolled * 0.5;
        
        if (scrolled < hero.offsetHeight) {
            hero.style.transform = `translateY(${parallax}px)`;
        }
    });
}

function initNumberCounters() {
    const statNumbers = document.querySelectorAll('.stat-number');
    
    const countUp = (element, target) => {
        let current = 0;
        const increment = target / 50; // 50 steps animation
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                element.textContent = target;
                clearInterval(timer);
            } else {
                element.textContent = Math.floor(current);
            }
        }, 30);
    };

    // Use intersection observer for number counting
    const numberObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const text = entry.target.textContent;
                if (text.includes('+')) {
                    const number = parseInt(text.replace(/[^\d]/g, ''));
                    if (number) {
                        entry.target.textContent = '0+';
                        countUp(entry.target, number);
                    }
                }
                numberObserver.unobserve(entry.target);
            }
        });
    });

    statNumbers.forEach(stat => {
        numberObserver.observe(stat);
    });
}

// Add CSS animations via JavaScript
const style = document.createElement('style');
style.textContent = `
    @keyframes ihd-float {
        0%, 100% { 
            transform: translateY(0px) rotateY(0deg); 
        }
        50% { 
            transform: translateY(-10px) rotateY(5deg); 
        }
    }
    
    @keyframes ihd-pulse {
        0% { 
            transform: scale(1); 
            box-shadow: 0 8px 25px rgba(59, 130, 246, 0.2);
        }
        50% { 
            transform: scale(1.05); 
            box-shadow: 0 12px 35px rgba(59, 130, 246, 0.4);
        }
        100% { 
            transform: scale(1); 
            box-shadow: 0 8px 25px rgba(59, 130, 246, 0.2);
        }
    }

    @keyframes ihd-glow {
        0%, 100% {
            box-shadow: 0 8px 25px rgba(59, 130, 246, 0.3);
        }
        50% {
            box-shadow: 0 12px 35px rgba(59, 130, 246, 0.5);
        }
    }
    
    .hero-logo {
        animation: ihd-float 6s ease-in-out infinite;
    }

    .ihd-v2-objective-card:hover {
        animation: ihd-glow 2s ease-in-out infinite;
    }

    .ihd-v2-btn-primary {
        position: relative;
        overflow: hidden;
    }

    .ihd-v2-btn-primary::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s;
    }

    .ihd-v2-btn-primary:hover::before {
        left: 100%;
    }

    /* Loading animation for cards */
    .ihd-v2-about-card,
    .ihd-v2-theme-card,
    .ihd-v2-sector-card,
    .ihd-v2-objective-card {
        opacity: 0;
        transform: translateY(20px);
        transition: opacity 0.6s ease, transform 0.6s ease;
    }

    /* Hover animations for images */
    .ihd-v2-card-image,
    .ihd-v2-theme-image,
    .ihd-v2-sector-image,
    .ihd-v2-pathway-image {
        overflow: hidden;
    }

    .ihd-v2-card-image img,
    .ihd-v2-theme-image img,
    .ihd-v2-sector-image img,
    .ihd-v2-pathway-image img {
        transition: transform 0.5s ease;
    }

    /* Enhanced button hover effects */
    .btn-primary-ihd-v2,
    .ihd-v2-btn-primary {
        position: relative;
        overflow: hidden;
        transform: perspective(1px) translateZ(0);
        transition: all 0.3s ease;
    }

    .btn-primary-ihd-v2:hover,
    .ihd-v2-btn-primary:hover {
        transform: translateY(-2px) scale(1.02);
    }
`;
document.head.appendChild(style);

// Initialize all effects when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Add a slight delay to ensure all elements are loaded
    setTimeout(() => {
        addDynamicEffects();
    }, 100);
});

// Add scroll progress indicator
function initScrollProgress() {
    const progressBar = document.createElement('div');
    progressBar.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 0;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #60a5fa);
        z-index: 9999;
        transition: width 0.1s ease;
    `;
    document.body.appendChild(progressBar);

    window.addEventListener('scroll', () => {
        const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
        const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = (winScroll / height) * 100;
        progressBar.style.width = scrolled + '%';
    });
}

// Initialize scroll progress indicator
document.addEventListener('DOMContentLoaded', initScrollProgress);