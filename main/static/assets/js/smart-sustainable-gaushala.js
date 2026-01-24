// Smart Sustainable Gaushala - Enhanced Elite JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('Smart Sustainable Gaushala Elite System Initialized');
    
    // Wait for GSAP to load
    if (typeof gsap !== 'undefined') {
        // Initialize all components
        initializeSSGAnimations();
        initializeSSGInteractions();
        initializeSSGScrollEffects();
        initializeSSGPerformanceMonitoring();
        initializeAdvancedVisualEffects();
        initializeSmartScrolling();
    } else {
        console.warn('GSAP not loaded, using fallback animations');
        initializeFallbackAnimations();
    }
});

// Enhanced SSG Animations
function initializeSSGAnimations() {
    // Set initial states for enhanced entrance animation
    gsap.set('.ssg-logo', { scale: 0, rotation: -180, opacity: 0 });
    gsap.set('.hero-badge', { y: -30, opacity: 0 });
    gsap.set('.hero-title .title-line', { x: -100, opacity: 0 });
    gsap.set('.hero-description', { y: 30, opacity: 0 });
    gsap.set('.hero-actions', { y: 40, opacity: 0 });
    gsap.set('.stat-item', { y: 50, opacity: 0, scale: 0.8 });
    
    // Enhanced Hero entrance animation
    const heroTl = gsap.timeline({ delay: 0.3 });
    
    heroTl
        .to('.hero-badge', {
            y: 0,
            opacity: 1,
            duration: 0.6,
            ease: 'back.out(1.7)'
        })
        .to('.ssg-logo', {
            scale: 1,
            rotation: 0,
            opacity: 1,
            duration: 1.4,
            ease: 'back.out(2)'
        }, '-=0.3')
        .to('.hero-title .title-line', {
            x: 0,
            opacity: 1,
            duration: 0.8,
            stagger: 0.15,
            ease: 'power3.out'
        }, '-=0.8')
        .to('.hero-description', {
            y: 0,
            opacity: 1,
            duration: 0.6,
            ease: 'power2.out'
        }, '-=0.4')
        .to('.hero-actions', {
            y: 0,
            opacity: 1,
            duration: 0.6,
            ease: 'power2.out'
        }, '-=0.3')
        .to('.stat-item', {
            y: 0,
            opacity: 1,
            scale: 1,
            duration: 0.7,
            stagger: 0.1,
            ease: 'back.out(1.7)'
        }, '-=0.4');
    
    // Enhanced continuous animations
    gsap.to('.cow-svg', {
        y: -12,
        rotation: 3,
        duration: 3,
        ease: 'sine.inOut',
        yoyo: true,
        repeat: -1
    });
    
    // Enhanced green glow with color shift
    gsap.to('.green-glow', {
        scale: 1.3,
        opacity: 0.4,
        duration: 4,
        ease: 'sine.inOut',
        yoyo: true,
        repeat: -1
    });
    
    // Logo backdrop pulsing
    gsap.to('.logo-backdrop', {
        scale: 1.1,
        opacity: 0.25,
        duration: 2,
        ease: 'sine.inOut',
        yoyo: true,
        repeat: -1
    });
    
    // Create enhanced particle systems
    createSSGParticles();
    createFloatingElements();
}

// Advanced Visual Effects
function initializeAdvancedVisualEffects() {
    // Parallax effect for background elements
    gsap.to('.premium-orbs .orb-1', {
        y: -50,
        x: 30,
        scrollTrigger: {
            trigger: '.ssg-hero',
            start: 'top bottom',
            end: 'bottom top',
            scrub: 1
        }
    });
    
    gsap.to('.premium-orbs .orb-2', {
        y: 80,
        x: -40,
        scrollTrigger: {
            trigger: '.ssg-hero',
            start: 'top bottom',
            end: 'bottom top',
            scrub: 2
        }
    });
    
    // Interactive cursor glow effect
    createCursorGlow();
}

// Smart Scrolling with Performance Optimization
function initializeSmartScrolling() {
    // Smooth scroll for internal links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                gsap.to(window, {
                    duration: 1.5,
                    scrollTo: {
                        y: targetElement,
                        offsetY: 80
                    },
                    ease: 'power2.inOut'
                });
            }
        });
    });
}

// Create enhanced floating elements
function createFloatingElements() {
    const floatingContainer = document.querySelector('.floating-particles');
    if (!floatingContainer) return;
    
    // Create fewer, more optimized particles for better performance
    for (let i = 0; i < 8; i++) {
        const element = document.createElement('div');
        element.className = 'floating-element';
        element.style.cssText = `
            position: absolute;
            width: ${Math.random() * 4 + 2}px;
            height: ${Math.random() * 4 + 2}px;
            background: radial-gradient(circle, rgba(34, 197, 94, 0.6), transparent);
            border-radius: 50%;
            pointer-events: none;
            opacity: ${Math.random() * 0.4 + 0.1};
        `;
        
        floatingContainer.appendChild(element);
        
        gsap.set(element, {
            x: Math.random() * window.innerWidth,
            y: Math.random() * window.innerHeight
        });
        
        gsap.to(element, {
            x: `+=${Math.random() * 100 - 50}`,
            y: `+=${Math.random() * 100 - 50}`,
            duration: Math.random() * 8 + 4,
            ease: 'sine.inOut',
            yoyo: true,
            repeat: -1
        });
    }
}

// Interactive cursor glow
function createCursorGlow() {
    let cursor = document.createElement('div');
    cursor.className = 'cursor-glow';
    cursor.style.cssText = `
        position: fixed;
        width: 20px;
        height: 20px;
        background: radial-gradient(circle, rgba(34, 197, 94, 0.3), transparent);
        border-radius: 50%;
        pointer-events: none;
        z-index: 9999;
        mix-blend-mode: screen;
        transition: transform 0.1s ease;
    `;
    document.body.appendChild(cursor);
    
    document.addEventListener('mousemove', (e) => {
        gsap.to(cursor, {
            x: e.clientX - 10,
            y: e.clientY - 10,
            duration: 0.1
        });
    });
    
    // Enhanced glow on interactive elements
    document.querySelectorAll('a, button, .stat-item, .goal-card').forEach(el => {
        el.addEventListener('mouseenter', () => {
            gsap.to(cursor, { scale: 2, duration: 0.3 });
        });
        el.addEventListener('mouseleave', () => {
            gsap.to(cursor, { scale: 1, duration: 0.3 });
        });
    });
}

// Fallback animations for when GSAP isn't available
function initializeFallbackAnimations() {
    // Simple CSS-based animations as fallback
    const elements = document.querySelectorAll('.stat-item, .goal-card, .slide-item');
    elements.forEach(el => {
        el.style.transition = 'transform 0.3s ease, opacity 0.3s ease';
        el.addEventListener('mouseenter', () => {
            el.style.transform = 'translateY(-5px)';
        });
        el.addEventListener('mouseleave', () => {
            el.style.transform = 'translateY(0)';
        });
    });
}

// Create optimized green particles
function createSSGParticles() {
    const particleContainer = document.querySelector('.floating-particles');
    if (!particleContainer) return;
    
    // Reduced particle count for better performance
    for (let i = 0; i < 12; i++) {
        const particle = document.createElement('div');
        particle.className = 'ssg-particle';
        particle.style.cssText = `
            position: absolute;
            width: ${Math.random() * 5 + 3}px;
            height: ${Math.random() * 5 + 3}px;
            background: radial-gradient(circle, rgba(34, 197, 94, 0.6), transparent);
            border-radius: 50%;
            pointer-events: none;
            opacity: ${Math.random() * 0.4 + 0.2};
        `;
        
        particleContainer.appendChild(particle);
        
        // Optimized particle animation
        gsap.set(particle, {
            x: Math.random() * window.innerWidth,
            y: Math.random() * window.innerHeight
        });
        
        gsap.to(particle, {
            x: `+=${Math.random() * 150 - 75}`,
            y: `+=${Math.random() * 150 - 75}`,
            duration: Math.random() * 8 + 6,
            ease: 'sine.inOut',
            yoyo: true,
            repeat: -1
        });
    }
}

// Enhanced SSG Interactions
function initializeSSGInteractions() {
    // Goal cards hover effects
    const goalCards = document.querySelectorAll('.goal-card');
    goalCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            gsap.to(this, {
                scale: 1.05,
                duration: 0.3,
                ease: 'power2.out'
            });
            
            gsap.to(this.querySelector('.goal-icon svg'), {
                rotation: 360,
                duration: 0.8,
                ease: 'power2.out'
            });
        });
        
        card.addEventListener('mouseleave', function() {
            gsap.to(this, {
                scale: 1,
                duration: 0.3,
                ease: 'power2.out'
            });
        });
    });
    
    // Slide items enhanced interactions
    const slideItems = document.querySelectorAll('.slide-item');
    slideItems.forEach(slide => {
        slide.addEventListener('mouseenter', function() {
            gsap.to(this.querySelector('.slide-image'), {
                scale: 1.1,
                duration: 0.5,
                ease: 'power2.out'
            });
            
            gsap.to(this.querySelector('.slide-overlay'), {
                y: 0,
                opacity: 1,
                duration: 0.3,
                ease: 'power2.out'
            });
        });
        
        slide.addEventListener('mouseleave', function() {
            gsap.to(this.querySelector('.slide-image'), {
                scale: 1,
                duration: 0.5,
                ease: 'power2.out'
            });
            
            gsap.to(this.querySelector('.slide-overlay'), {
                y: '50%',
                opacity: 0.8,
                duration: 0.3,
                ease: 'power2.out'
            });
        });
    });
    
    // Button ripple effects
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            createRippleEffect(e, this);
        });
    });
}

// Enhanced scroll effects
function initializeSSGScrollEffects() {
    // Register ScrollTrigger
    gsap.registerPlugin(ScrollTrigger);
    
    // Section animations
    const sections = document.querySelectorAll('section:not(.ssg-hero)');
    sections.forEach(section => {
        gsap.fromTo(section.children, {
            y: 60,
            opacity: 0
        }, {
            y: 0,
            opacity: 1,
            duration: 0.8,
            stagger: 0.2,
            ease: 'power2.out',
            scrollTrigger: {
                trigger: section,
                start: 'top 80%',
                end: 'bottom 20%',
                toggleActions: 'play none none reverse'
            }
        });
    });
    
    // Parallax effects for green rings
    gsap.to('.green-rings', {
        y: -100,
        rotation: 45,
        scrollTrigger: {
            trigger: '.ssg-hero',
            start: 'top top',
            end: 'bottom top',
            scrub: 1
        }
    });
    
    // Stats counter animation
    const statNumbers = document.querySelectorAll('.stat-number');
    statNumbers.forEach(stat => {
        const finalNumber = stat.textContent;
        const numericValue = parseInt(finalNumber.replace(/[^0-9]/g, ''));
        
        gsap.fromTo(stat, {
            textContent: 0
        }, {
            textContent: numericValue,
            duration: 2,
            ease: 'power2.out',
            snap: { textContent: 1 },
            scrollTrigger: {
                trigger: stat,
                start: 'top 80%',
                toggleActions: 'play none none reset'
            },
            onUpdate: function() {
                stat.textContent = Math.ceil(this.targets()[0].textContent) + '+';
            }
        });
    });
}

// Ripple effect for buttons
function createRippleEffect(event, element) {
    const ripple = document.createElement('span');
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
        background: radial-gradient(circle, rgba(255,255,255,0.3), transparent);
        border-radius: 50%;
        pointer-events: none;
        transform: scale(0);
        animation: ripple-effect 0.6s ease-out forwards;
    `;
    
    element.style.position = 'relative';
    element.style.overflow = 'hidden';
    element.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
}

// Performance monitoring
function initializeSSGPerformanceMonitoring() {
    // Monitor animation performance
    let frameCount = 0;
    let lastTime = performance.now();
    
    function checkPerformance() {
        frameCount++;
        const currentTime = performance.now();
        
        if (currentTime - lastTime >= 1000) {
            const fps = Math.round((frameCount * 1000) / (currentTime - lastTime));
            
            if (fps < 30) {
                console.warn('SSG: Low FPS detected:', fps);
                // Reduce animation complexity if needed
                reduceAnimationComplexity();
            }
            
            frameCount = 0;
            lastTime = currentTime;
        }
        
        requestAnimationFrame(checkPerformance);
    }
    
    requestAnimationFrame(checkPerformance);
}

// Reduce animation complexity for better performance
function reduceAnimationComplexity() {
    const particles = document.querySelectorAll('.ssg-particle');
    particles.forEach((particle, index) => {
        if (index % 2 === 0) {
            particle.style.display = 'none';
        }
    });
    
    console.log('SSG: Animation complexity reduced for better performance');
}

// Keyboard navigation support
document.addEventListener('keydown', function(e) {
    if (e.key === 'Tab') {
        document.body.classList.add('keyboard-navigation');
    }
});

document.addEventListener('mousedown', function() {
    document.body.classList.remove('keyboard-navigation');
});

// CSS for ripple animation
const rippleCSS = `
@keyframes ripple-effect {
    0% {
        transform: scale(0);
        opacity: 1;
    }
    100% {
        transform: scale(2);
        opacity: 0;
    }
}

.keyboard-navigation .btn:focus {
    outline: 2px solid var(--ssg-green);
    outline-offset: 2px;
}
`;

const style = document.createElement('style');
style.textContent = rippleCSS;
document.head.appendChild(style);

// Export for potential module use
window.SSGAnimations = {
    initializeSSGAnimations,
    initializeSSGInteractions,
    initializeSSGScrollEffects,
    createRippleEffect
};

console.log('🐄 Smart Sustainable Gaushala Elite System Initialized');