/* Project ONE FUTURE - Elite JavaScript Enhancements */

// Console log for debugging
console.log('Project ONE FUTURE Elite System Initialized');

// Performance monitoring
let pofFrameCount = 0;
let pofLastTime = performance.now();

function monitorPerformance() {
    const now = performance.now();
    pofFrameCount++;
    
    if (now - pofLastTime >= 1000) {
        const fps = pofFrameCount;
        pofFrameCount = 0;
        pofLastTime = now;
        
        if (fps < 30) {
            console.warn('POF: Low FPS detected:', fps);
            // Reduce animation complexity for better performance
            document.body.classList.add('reduced-motion');
            console.log('POF: Animation complexity reduced for better performance');
        }
    }
    
    requestAnimationFrame(monitorPerformance);
}

// Start performance monitoring
requestAnimationFrame(monitorPerformance);

// Elite GSAP Animations
document.addEventListener('DOMContentLoaded', function() {
    // Register ScrollTrigger plugin
    gsap.registerPlugin(ScrollTrigger);

    // Elite Hero Animations
    const heroTimeline = gsap.timeline();
    
    // Animate hero elements
    heroTimeline.from('.hero-badge', {
        y: 30,
        opacity: 0,
        duration: 0.8,
        ease: 'power2.out'
    }, '-=0.5')
    .from('.hero-title .title-line', {
        y: 50,
        opacity: 0,
        duration: 1,
        stagger: 0.2,
        ease: 'power3.out'
    }, '-=0.3')
    .from('.hero-description', {
        y: 30,
        opacity: 0,
        duration: 0.8,
        ease: 'power2.out'
    }, '-=0.2')
    .from('.detailed-description', {
        y: 30,
        opacity: 0,
        duration: 0.8,
        ease: 'power2.out'
    }, '-=0.1')
    .from('.hero-actions .btn', {
        y: 30,
        opacity: 0,
        duration: 0.6,
        stagger: 0.1,
        ease: 'power2.out'
    }, '-=0.2')
    .from('.sustainability-stats .stat-item', {
        y: 50,
        opacity: 0,
        duration: 0.8,
        stagger: 0.1,
        ease: 'power2.out'
    }, '-=0.3');

    // Floating orbs animation
    gsap.to('.sustainability-orbs .orb', {
        y: -20,
        duration: 4,
        ease: 'power2.inOut',
        stagger: 0.5,
        repeat: -1,
        yoyo: true
    });


    // Background pattern animations
    gsap.to('.premium-grid-pattern', {
        backgroundPosition: '40px 40px',
        duration: 30,
        ease: 'none',
        repeat: -1
    });

    // Scroll-triggered animations for sections
    gsap.utils.toArray('.vision-mission-card').forEach((card, index) => {
        gsap.from(card, {
            y: 80,
            opacity: 0,
            duration: 1,
            ease: 'power3.out',
            scrollTrigger: {
                trigger: card,
                start: 'top 80%',
                end: 'bottom 20%',
                toggleActions: 'play none none reverse'
            },
            delay: index * 0.2
        });
    });

    gsap.utils.toArray('.feature-card').forEach((card, index) => {
        gsap.from(card, {
            y: 60,
            opacity: 0,
            duration: 0.8,
            ease: 'power2.out',
            scrollTrigger: {
                trigger: card,
                start: 'top 85%',
                end: 'bottom 20%',
                toggleActions: 'play none none reverse'
            },
            delay: index * 0.1
        });
    });

    // Ecosystem section animation
    gsap.from('.ecosystem-text', {
        x: -80,
        opacity: 0,
        duration: 1.2,
        ease: 'power3.out',
        scrollTrigger: {
            trigger: '.ecosystem-section',
            start: 'top 70%',
            end: 'bottom 30%',
            toggleActions: 'play none none reverse'
        }
    });

    gsap.from('.ecosystem-image', {
        x: 80,
        opacity: 0,
        duration: 1.2,
        ease: 'power3.out',
        scrollTrigger: {
            trigger: '.ecosystem-section',
            start: 'top 70%',
            end: 'bottom 30%',
            toggleActions: 'play none none reverse'
        }
    });

    // Section headers animation
    gsap.utils.toArray('.section-header').forEach(header => {
        gsap.from(header.querySelector('.section-title'), {
            y: 50,
            opacity: 0,
            duration: 1,
            ease: 'power3.out',
            scrollTrigger: {
                trigger: header,
                start: 'top 80%',
                end: 'bottom 20%',
                toggleActions: 'play none none reverse'
            }
        });

        gsap.from(header.querySelector('.section-subtitle'), {
            y: 30,
            opacity: 0,
            duration: 0.8,
            ease: 'power2.out',
            scrollTrigger: {
                trigger: header,
                start: 'top 80%',
                end: 'bottom 20%',
                toggleActions: 'play none none reverse'
            },
            delay: 0.2
        });
    });

    // Enhanced button hover effects
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            gsap.to(this, {
                scale: 1.05,
                duration: 0.3,
                ease: 'power2.out'
            });
        });

        button.addEventListener('mouseleave', function() {
            gsap.to(this, {
                scale: 1,
                duration: 0.3,
                ease: 'power2.out'
            });
        });
    });

    // Enhanced card hover effects
    const cards = document.querySelectorAll('.vision-mission-card, .feature-card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            gsap.to(this, {
                y: -10,
                duration: 0.4,
                ease: 'power2.out'
            });
        });

        card.addEventListener('mouseleave', function() {
            gsap.to(this, {
                y: 0,
                duration: 0.4,
                ease: 'power2.out'
            });
        });
    });

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                gsap.to(window, {
                    duration: 1.5,
                    scrollTo: target,
                    ease: 'power2.inOut'
                });
            }
        });
    });

    // Progressive enhancement for reduced motion
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        document.body.classList.add('reduced-motion');
        console.log('POF: Reduced motion enabled for accessibility');
    }

    // Intersection observer for lazy loading enhancements
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('in-view');
            }
        });
    }, observerOptions);

    // Observe all major sections
    document.querySelectorAll('section').forEach(section => {
        observer.observe(section);
    });

    // Enhanced scroll indicator
    const scrollIndicator = document.querySelector('.scroll-indicator');
    if (scrollIndicator) {
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const windowHeight = window.innerHeight;
            
            if (scrolled > windowHeight * 0.5) {
                gsap.to(scrollIndicator, {
                    opacity: 0,
                    duration: 0.3,
                    ease: 'power2.out'
                });
            } else {
                gsap.to(scrollIndicator, {
                    opacity: 1,
                    duration: 0.3,
                    ease: 'power2.out'
                });
            }
        });
    }

    // Dynamic statistics counter animation
    const statsNumbers = document.querySelectorAll('.stat-number');
    statsNumbers.forEach(stat => {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const text = entry.target.textContent;
                    const number = parseInt(text.replace(/[^\d]/g, ''));
                    const suffix = text.replace(/[\d]/g, '');
                    
                    gsap.fromTo(entry.target, {
                        textContent: 0
                    }, {
                        textContent: number,
                        duration: 2,
                        ease: 'power2.out',
                        snap: { textContent: 1 },
                        onUpdate: function() {
                            entry.target.textContent = Math.ceil(this.targets()[0].textContent) + suffix;
                        }
                    });
                    
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });
        
        observer.observe(stat);
    });
});

// Error handling and fallbacks
window.addEventListener('error', function(e) {
    console.warn('POF: Animation error caught and handled:', e.message);
});

// Cleanup function for when leaving the page
window.addEventListener('beforeunload', function() {
    // Clean up any running animations
    gsap.killTweensOf('*');
    console.log('POF: Animations cleaned up');
});

// Export for potential module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        init: function() {
            console.log('POF: Module initialized');
        }
    };
}