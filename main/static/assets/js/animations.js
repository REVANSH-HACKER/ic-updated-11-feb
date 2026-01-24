// Animation utilities and scroll-based animations for IChamber

// Animation Controller Class
class AnimationController {
    constructor() {
        this.observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };
        
        this.init();
    }

    init() {
        this.setupScrollAnimations();
        this.setupCounterAnimations();
        this.setupParallaxEffects();
        this.setupHoverAnimations();
        this.setupLoadingAnimations();
    }

    // Setup scroll-based reveal animations
    setupScrollAnimations() {
        const revealElements = document.querySelectorAll(
            '.scroll-reveal, .scroll-reveal-left, .scroll-reveal-right, .scroll-reveal-scale, .stagger-animation > *'
        );

        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animateElement(entry.target);
                    revealObserver.unobserve(entry.target);
                }
            });
        }, this.observerOptions);

        revealElements.forEach(el => {
            revealObserver.observe(el);
        });
    }

    // Animate individual elements based on their class
    animateElement(element) {
        if (element.classList.contains('scroll-reveal-left')) {
            element.style.animation = 'fadeInLeft 0.8s ease-out forwards';
        } else if (element.classList.contains('scroll-reveal-right')) {
            element.style.animation = 'fadeInRight 0.8s ease-out forwards';
        } else if (element.classList.contains('scroll-reveal-scale')) {
            element.style.animation = 'scaleIn 0.8s ease-out forwards';
        } else {
            element.style.animation = 'fadeInUp 0.8s ease-out forwards';
        }
        
        element.classList.add('revealed');
    }

    // Setup counter animations
    setupCounterAnimations() {
        const counters = document.querySelectorAll('.stat-number[data-target]');
        
        const counterObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animateCounter(entry.target);
                    counterObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        counters.forEach(counter => {
            counter.textContent = '0';
            counterObserver.observe(counter);
        });
    }

    // Animate counter numbers
    animateCounter(counter) {
        const target = parseInt(counter.getAttribute('data-target'));
        const duration = 2000; // 2 seconds
        const start = 0;
        const startTime = performance.now();

        const updateCounter = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing function (ease-out cubic)
            const easedProgress = 1 - Math.pow(1 - progress, 3);
            
            const current = Math.floor(start + (target - start) * easedProgress);
            counter.textContent = current.toLocaleString();
            
            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                counter.textContent = target.toLocaleString();
            }
        };

        requestAnimationFrame(updateCounter);
    }

    // Setup parallax effects
    setupParallaxEffects() {
        const parallaxElements = document.querySelectorAll('.hero-pattern, .particles');
        
        if (parallaxElements.length === 0) return;

        const handleParallax = () => {
            const scrolled = window.pageYOffset;
            const rate = scrolled * -0.5;
            
            parallaxElements.forEach(element => {
                if (element.classList.contains('hero-pattern')) {
                    element.style.transform = `translateY(${rate}px)`;
                } else if (element.classList.contains('particles')) {
                    element.style.transform = `translateY(${rate * 0.3}px)`;
                }
            });
        };

        // Throttle parallax for performance
        let ticking = false;
        window.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(() => {
                    handleParallax();
                    ticking = false;
                });
                ticking = true;
            }
        });
    }

    // Setup hover animations
    setupHoverAnimations() {
        // Card hover animations
        const hoverCards = document.querySelectorAll('.impact-card, .platform-card, .gallery-item');
        
        hoverCards.forEach(card => {
            card.addEventListener('mouseenter', () => {
                this.addHoverAnimation(card);
            });
            
            card.addEventListener('mouseleave', () => {
                this.removeHoverAnimation(card);
            });
        });

        // Button hover animations
        const buttons = document.querySelectorAll('.btn, .tab-btn');
        
        buttons.forEach(button => {
            button.addEventListener('mouseenter', () => {
                this.addButtonHoverAnimation(button);
            });
            
            button.addEventListener('mouseleave', () => {
                this.removeButtonHoverAnimation(button);
            });
        });
    }

    // Add hover animation to cards
    addHoverAnimation(element) {
        element.style.transform = 'translateY(-8px) scale(1.02)';
        element.style.boxShadow = '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)';
        
        const image = element.querySelector('img');
        if (image) {
            image.style.transform = 'scale(1.05)';
        }
    }

    // Remove hover animation from cards
    removeHoverAnimation(element) {
        element.style.transform = '';
        element.style.boxShadow = '';
        
        const image = element.querySelector('img');
        if (image) {
            image.style.transform = '';
        }
    }

    // Add button hover animation
    addButtonHoverAnimation(button) {
        button.style.transform = 'translateY(-2px)';
        
        const icon = button.querySelector('svg');
        if (icon) {
            icon.style.transform = 'translateX(4px)';
        }
    }

    // Remove button hover animation
    removeButtonHoverAnimation(button) {
        button.style.transform = '';
        
        const icon = button.querySelector('svg');
        if (icon) {
            icon.style.transform = '';
        }
    }

    // Setup loading animations
    setupLoadingAnimations() {
        // Add loading animation to forms
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                const submitButton = form.querySelector('button[type="submit"]');
                if (submitButton) {
                    this.addLoadingState(submitButton);
                    
                    // Remove loading state after form processing
                    setTimeout(() => {
                        this.removeLoadingState(submitButton);
                    }, 2000);
                }
            });
        });
    }

    // Add loading state to button
    addLoadingState(button) {
        button.classList.add('loading');
        button.disabled = true;
        
        const originalText = button.textContent;
        button.setAttribute('data-original-text', originalText);
        button.innerHTML = `
            <span class="loading-spinner"></span>
            Processing...
        `;
    }

    // Remove loading state from button
    removeLoadingState(button) {
        button.classList.remove('loading');
        button.disabled = false;
        
        const originalText = button.getAttribute('data-original-text');
        if (originalText) {
            button.textContent = originalText;
            button.removeAttribute('data-original-text');
        }
    }

    // Text animation utilities
    animateText(element, animationType = 'typewriter') {
        const text = element.textContent;
        element.textContent = '';
        
        if (animationType === 'typewriter') {
            this.typewriterAnimation(element, text);
        } else if (animationType === 'reveal') {
            this.textRevealAnimation(element, text);
        }
    }

    // Typewriter animation
    typewriterAnimation(element, text) {
        let index = 0;
        const speed = 50;
        
        const type = () => {
            if (index < text.length) {
                element.textContent += text.charAt(index);
                index++;
                setTimeout(type, speed);
            }
        };
        
        type();
    }

    // Text reveal animation
    textRevealAnimation(element, text) {
        const words = text.split(' ');
        element.innerHTML = words.map(word => 
            `<span class="word" style="opacity: 0; transform: translateY(20px);">${word}</span>`
        ).join(' ');
        
        const wordElements = element.querySelectorAll('.word');
        
        wordElements.forEach((word, index) => {
            setTimeout(() => {
                word.style.transition = 'all 0.6s ease';
                word.style.opacity = '1';
                word.style.transform = 'translateY(0)';
            }, index * 100);
        });
    }

    // Progress bar animation
    animateProgressBar(progressBar, percentage) {
        const fill = progressBar.querySelector('.progress-fill');
        if (fill) {
            fill.style.width = '0%';
            setTimeout(() => {
                fill.style.width = `${percentage}%`;
            }, 100);
        }
    }

    // Ripple effect
    createRippleEffect(element, event) {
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
            background: rgba(255, 255, 255, 0.5);
            border-radius: 50%;
            transform: scale(0);
            animation: ripple 0.6s linear;
            pointer-events: none;
        `;
        
        element.style.position = 'relative';
        element.style.overflow = 'hidden';
        element.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }

    // Stagger animation for multiple elements
    staggerAnimation(elements, animationType = 'fadeInUp', delay = 100) {
        elements.forEach((element, index) => {
            setTimeout(() => {
                element.style.animation = `${animationType} 0.8s ease-out forwards`;
            }, index * delay);
        });
    }

    // Morphing animation
    morphElement(element, targetStyles, duration = 300) {
        const startStyles = window.getComputedStyle(element);
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Apply easing
            const easedProgress = 1 - Math.pow(1 - progress, 3);
            
            // Apply styles (simplified for basic properties)
            Object.keys(targetStyles).forEach(property => {
                if (property === 'transform') {
                    element.style.transform = targetStyles[property];
                } else {
                    element.style[property] = targetStyles[property];
                }
            });
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    // Particle system
    createParticles(container, count = 20) {
        for (let i = 0; i < count; i++) {
            const particle = document.createElement('div');
            particle.className = 'particle';
            
            // Random positioning and animation
            particle.style.cssText = `
                left: ${Math.random() * 100}%;
                top: ${Math.random() * 100}%;
                animation-delay: ${Math.random() * 6}s;
                animation-duration: ${6 + Math.random() * 4}s;
            `;
            
            container.appendChild(particle);
        }
    }

    // Cleanup animations
    cleanup() {
        // Remove all observers and event listeners
        if (this.revealObserver) {
            this.revealObserver.disconnect();
        }
        if (this.counterObserver) {
            this.counterObserver.disconnect();
        }
    }
}

// Page transition animations
class PageTransitions {
    constructor() {
        this.transitionDuration = 300;
    }

    // Fade transition
    fadeTransition(oldContent, newContent, callback) {
        oldContent.style.transition = `opacity ${this.transitionDuration}ms ease`;
        oldContent.style.opacity = '0';
        
        setTimeout(() => {
            if (callback) callback();
            newContent.style.opacity = '0';
            newContent.style.transition = `opacity ${this.transitionDuration}ms ease`;
            
            setTimeout(() => {
                newContent.style.opacity = '1';
            }, 50);
        }, this.transitionDuration);
    }

    // Slide transition
    slideTransition(oldContent, newContent, direction = 'left', callback) {
        const slideDistance = direction === 'left' ? '-100%' : '100%';
        
        oldContent.style.transition = `transform ${this.transitionDuration}ms ease`;
        oldContent.style.transform = `translateX(${slideDistance})`;
        
        setTimeout(() => {
            if (callback) callback();
            newContent.style.transform = `translateX(${direction === 'left' ? '100%' : '-100%'})`;
            newContent.style.transition = `transform ${this.transitionDuration}ms ease`;
            
            setTimeout(() => {
                newContent.style.transform = 'translateX(0)';
            }, 50);
        }, this.transitionDuration);
    }

    // Scale transition
    scaleTransition(oldContent, newContent, callback) {
        oldContent.style.transition = `transform ${this.transitionDuration}ms ease, opacity ${this.transitionDuration}ms ease`;
        oldContent.style.transform = 'scale(0.8)';
        oldContent.style.opacity = '0';
        
        setTimeout(() => {
            if (callback) callback();
            newContent.style.transform = 'scale(1.2)';
            newContent.style.opacity = '0';
            newContent.style.transition = `transform ${this.transitionDuration}ms ease, opacity ${this.transitionDuration}ms ease`;
            
            setTimeout(() => {
                newContent.style.transform = 'scale(1)';
                newContent.style.opacity = '1';
            }, 50);
        }, this.transitionDuration);
    }
}

// Performance optimizations
class AnimationOptimizer {
    constructor() {
        this.reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        this.isLowEndDevice = this.detectLowEndDevice();
    }

    detectLowEndDevice() {
        // Simple heuristics for low-end device detection
        const connection = navigator.connection;
        const memoryLimit = navigator.deviceMemory;
        
        if (connection && connection.effectiveType && connection.effectiveType.includes('2g')) {
            return true;
        }
        
        if (memoryLimit && memoryLimit < 4) {
            return true;
        }
        
        return false;
    }

    shouldAnimate() {
        return !this.reducedMotion && !this.isLowEndDevice;
    }

    optimizeForDevice(animationConfig) {
        if (this.isLowEndDevice) {
            // Reduce animation complexity for low-end devices
            animationConfig.duration = Math.min(animationConfig.duration, 200);
            animationConfig.easing = 'ease';
            delete animationConfig.blur;
            delete animationConfig.shadow;
        }
        
        if (this.reducedMotion) {
            // Minimal animations for reduced motion preference
            animationConfig.duration = 1;
            animationConfig.easing = 'linear';
        }
        
        return animationConfig;
    }
}

// Initialize animation system
document.addEventListener('DOMContentLoaded', function() {
    const optimizer = new AnimationOptimizer();
    
    if (optimizer.shouldAnimate()) {
        window.animationController = new AnimationController();
        window.pageTransitions = new PageTransitions();
    }
    
    window.animationOptimizer = optimizer;
});

// Export for external use
window.AnimationController = AnimationController;
window.PageTransitions = PageTransitions;
window.AnimationOptimizer = AnimationOptimizer;