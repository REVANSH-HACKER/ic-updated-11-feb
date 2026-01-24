// India Investment Hub - Clean & Professional JavaScript
// Simple, effective animations and interactions

document.addEventListener('DOMContentLoaded', function() {
    console.log('India Investment Hub - Elite Experience Initialized');
    
    // Initialize advanced features
    initAdvancedAnimations();
    initSophisticatedInteractions();
    initScrollToSection();
    initParticleSystem();
    initMouseTracker();
    initParallaxEffects();
    initIntersectionAnimations();
    addFloatingLogo();
    
    // Performance optimization
    initLazyLoading();
});

function initAdvancedAnimations() {
    // Advanced intersection observer with sophisticated animations
    const observerOptions = {
        threshold: [0, 0.1, 0.5, 1],
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && entry.intersectionRatio > 0.1) {
                const element = entry.target;
                const delay = element.dataset.delay || 0;
                
                setTimeout(() => {
                    element.classList.add('animate-in');
                    element.style.opacity = '1';
                    element.style.transform = 'translateY(0) rotateX(0) rotateY(0) scale(1)';
                }, delay);
            }
        });
    }, observerOptions);

    // Enhanced animated elements with staggered delays
    const animatedElements = document.querySelectorAll('.iih-about-card, .iih-theme-card, .iih-sector-card, .iih-objective-card, .iih-ecosystem-card');
    animatedElements.forEach((el, index) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(40px) rotateX(10deg) scale(0.95)';
        el.style.transition = 'all 0.8s cubic-bezier(0.16, 1, 0.3, 1)';
        el.dataset.delay = index * 100;
        observer.observe(el);
    });
}

function initIntersectionAnimations() {
    // Advanced reveal animations for metrics
    const metricsObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counters = entry.target.querySelectorAll('[data-count]');
                counters.forEach(counter => animateCounter(counter));
            }
        });
    }, { threshold: 0.5 });

    const metricsSection = document.querySelector('.iih-metrics');
    if (metricsSection) {
        metricsObserver.observe(metricsSection);
    }
}

function animateCounter(element) {
    const target = element.dataset.count;
    const increment = target / 100;
    let current = 0;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        element.textContent = formatNumber(Math.floor(current));
    }, 20);
}

function formatNumber(num) {
    if (num >= 1000000000) return (num / 1000000000).toFixed(1) + 'B';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
}

function initSophisticatedInteractions() {
    // Advanced 3D card interactions with mouse tracking
    const cards = document.querySelectorAll('.iih-about-card, .iih-theme-card, .iih-sector-card');
    
    cards.forEach(card => {
        card.addEventListener('mousemove', handleCardMouseMove);
        card.addEventListener('mouseenter', handleCardMouseEnter);
        card.addEventListener('mouseleave', handleCardMouseLeave);
    });
    
    // Enhanced ecosystem card interactions
    const ecosystemCards = document.querySelectorAll('.iih-ecosystem-card');
    ecosystemCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.03) translateZ(20px)';
            this.style.transition = 'all 0.6s cubic-bezier(0.16, 1, 0.3, 1)';
            // Add parallax effect to content
            const content = this.querySelector('div[style*="z-index: 2"]');
            if (content) {
                content.style.transform = 'translateZ(10px) translateY(-5px)';
                content.style.transition = 'transform 0.6s cubic-bezier(0.16, 1, 0.3, 1)';
            }
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
            const content = this.querySelector('div[style*="z-index: 2"]');
            if (content) {
                content.style.transform = 'translateZ(0) translateY(0)';
            }
        });
    });
    
    // Magnetic effect for objective cards
    const objectiveCards = document.querySelectorAll('.iih-objective-card');
    objectiveCards.forEach(card => {
        card.addEventListener('mousemove', handleMagneticEffect);
        card.addEventListener('mouseleave', resetMagneticEffect);
        card.addEventListener('click', handleObjectiveCardClick);
    });
}

function handleCardMouseMove(e) {
    const card = e.currentTarget;
    const rect = card.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;
    const rotateX = (y - centerY) / 10;
    const rotateY = (centerX - x) / 10;
    
    card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.05, 1.05, 1.05) translateZ(20px)`;
}

function handleCardMouseEnter(e) {
    const card = e.currentTarget;
    card.style.transition = 'none';
    card.style.transformStyle = 'preserve-3d';
}

function handleCardMouseLeave(e) {
    const card = e.currentTarget;
    card.style.transition = 'all 0.6s cubic-bezier(0.16, 1, 0.3, 1)';
    card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1) translateZ(0px)';
}

function handleMagneticEffect(e) {
    const card = e.currentTarget;
    const rect = card.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;
    const distance = Math.sqrt(x * x + y * y);
    const maxDistance = 100;
    
    if (distance < maxDistance) {
        const strength = (maxDistance - distance) / maxDistance;
        const moveX = x * strength * 0.3;
        const moveY = y * strength * 0.3;
        
        card.style.transform = `translate(${moveX}px, ${moveY}px) scale(1.05)`;
    }
}

function resetMagneticEffect(e) {
    const card = e.currentTarget;
    card.style.transform = 'translate(0px, 0px) scale(1)';
    card.style.transition = 'transform 0.4s cubic-bezier(0.16, 1, 0.3, 1)';
}

function handleObjectiveCardClick(e) {
    const card = e.currentTarget;
    // Create ripple effect
    const ripple = document.createElement('div');
    ripple.style.position = 'absolute';
    ripple.style.borderRadius = '50%';
    ripple.style.background = 'rgba(59, 130, 246, 0.6)';
    ripple.style.transform = 'scale(0)';
    ripple.style.animation = 'ripple 0.6s linear';
    ripple.style.left = e.offsetX - 10 + 'px';
    ripple.style.top = e.offsetY - 10 + 'px';
    ripple.style.width = ripple.style.height = '20px';
    
    card.style.position = 'relative';
    card.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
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

function addFloatingLogo() {
    // Add floating animation to the IIH logo
    const logo = document.querySelector('.iih-logo-image');
    if (logo) {
        logo.style.animation = 'float 6s ease-in-out infinite';
    }
    
    // Add staggered animations to theme cards
    const themeCards = document.querySelectorAll('.iih-theme-card');
    themeCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.style.animation = 'slideInUp 0.8s ease forwards';
    });
    
    // Add staggered animations to about cards
    const aboutCards = document.querySelectorAll('.iih-about-card');
    aboutCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.15}s`;
        card.style.animation = 'slideInUp 0.8s ease forwards';
    });
    
    // Add staggered animations to ecosystem cards
    const ecosystemCards = document.querySelectorAll('.iih-ecosystem-card');
    ecosystemCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.2}s`;
        card.style.animation = 'slideInUp 1s ease forwards';
    });
}

// Advanced particle system with performance safeguards
function initParticleSystem() {
    // Skip on mobile devices or if user prefers reduced motion
    if (window.innerWidth < 768 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        return;
    }
    
    // Feature detection
    if (!window.requestAnimationFrame || !document.createElement('canvas').getContext) {
        return;
    }
    
    const canvas = document.createElement('canvas');
    canvas.style.position = 'fixed';
    canvas.style.top = '0';
    canvas.style.left = '0';
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '1';
    canvas.style.opacity = '0.3';
    document.body.appendChild(canvas);
    
    const ctx = canvas.getContext('2d');
    let particles = [];
    let mouseX = 0, mouseY = 0;
    let animationId;
    let isVisible = true;
    
    // Performance monitoring
    let lastTime = 0;
    let frameCount = 0;
    let fps = 60;
    
    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    
    function createParticle() {
        return {
            x: Math.random() * canvas.width,
            y: Math.random() * canvas.height,
            vx: (Math.random() - 0.5) * 0.5,
            vy: (Math.random() - 0.5) * 0.5,
            size: Math.random() * 2 + 1,
            opacity: Math.random() * 0.5 + 0.1
        };
    }
    
    function animate(currentTime) {
        // FPS monitoring and throttling
        if (currentTime - lastTime < 1000 / 60) {
            animationId = requestAnimationFrame(animate);
            return;
        }
        
        frameCount++;
        if (frameCount % 60 === 0) {
            fps = 1000 / (currentTime - lastTime);
            if (fps < 30) {
                // Reduce particle count if performance is poor
                particles = particles.slice(0, Math.max(10, particles.length * 0.8));
            }
        }
        
        lastTime = currentTime;
        
        if (!isVisible) {
            animationId = requestAnimationFrame(animate);
            return;
        }
        
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        particles.forEach((particle, index) => {
            // Mouse interaction
            const dx = mouseX - particle.x;
            const dy = mouseY - particle.y;
            const distance = Math.sqrt(dx * dx + dy * dy);
            
            if (distance < 100) {
                const force = (100 - distance) / 100;
                particle.vx += dx * force * 0.001;
                particle.vy += dy * force * 0.001;
            }
            
            particle.x += particle.vx;
            particle.y += particle.vy;
            
            // Boundary checking
            if (particle.x < 0 || particle.x > canvas.width) particle.vx *= -1;
            if (particle.y < 0 || particle.y > canvas.height) particle.vy *= -1;
            
            // Draw particle
            ctx.beginPath();
            ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(59, 130, 246, ${particle.opacity})`;
            ctx.fill();
        });
        
        animationId = requestAnimationFrame(animate);
    }
    
    // Initialize particles (fewer on lower-end devices)
    const particleCount = window.innerWidth > 1200 ? 50 : 25;
    for (let i = 0; i < particleCount; i++) {
        particles.push(createParticle());
    }
    
    resizeCanvas();
    animate(0);
    
    // Event listeners with throttling
    let resizeTimeout;
    window.addEventListener('resize', () => {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(resizeCanvas, 100);
    });
    
    let mouseMoveTimeout;
    document.addEventListener('mousemove', (e) => {
        clearTimeout(mouseMoveTimeout);
        mouseMoveTimeout = setTimeout(() => {
            mouseX = e.clientX;
            mouseY = e.clientY;
        }, 16); // ~60fps throttle
    });
    
    // Pause when page is not visible
    document.addEventListener('visibilitychange', () => {
        isVisible = !document.hidden;
    });
    
    // Cleanup function
    return () => {
        if (animationId) {
            cancelAnimationFrame(animationId);
        }
        if (canvas.parentNode) {
            canvas.parentNode.removeChild(canvas);
        }
    };
}

function initMouseTracker() {
    document.addEventListener('mousemove', (e) => {
        const mouseX = (e.clientX / window.innerWidth) * 100;
        const mouseY = (e.clientY / window.innerHeight) * 100;
        
        document.documentElement.style.setProperty('--mouse-x', mouseX + '%');
        document.documentElement.style.setProperty('--mouse-y', mouseY + '%');
        
        document.body.classList.add('mouse-active');
    });
    
    document.addEventListener('mouseleave', () => {
        document.body.classList.remove('mouse-active');
    });
}

function initParallaxEffects() {
    // Skip if user prefers reduced motion
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        return;
    }
    
    let ticking = false;
    
    function updateParallax() {
        const scrolled = window.pageYOffset;
        const parallaxElements = document.querySelectorAll('.iih-ecosystem-card');
        
        parallaxElements.forEach((element, index) => {
            const speed = 0.05 + (index * 0.02); // Reduced intensity
            const yPos = -(scrolled * speed);
            element.style.transform = `translateY(${yPos}px)`;
        });
        
        ticking = false;
    }
    
    function requestTick() {
        if (!ticking) {
            requestAnimationFrame(updateParallax);
            ticking = true;
        }
    }
    
    window.addEventListener('scroll', requestTick, { passive: true });
}

function initLazyLoading() {
    const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
}

// Enhanced CSS animations added via JavaScript - Elite Design System
const style = document.createElement('style');
style.textContent = `
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        33% { transform: translateY(-8px) rotate(0.5deg); }
        66% { transform: translateY(4px) rotate(-0.5deg); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7); }
        70% { transform: scale(1.05); box-shadow: 0 0 0 20px rgba(59, 130, 246, 0); }
        100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }
    
    @keyframes slideInUp {
        0% { 
            opacity: 0; 
            transform: translateY(50px) rotateX(20deg) scale(0.9); 
        }
        100% { 
            opacity: 1; 
            transform: translateY(0) rotateX(0deg) scale(1); 
        }
    }
    
    @keyframes ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    @keyframes glow {
        0%, 100% { filter: drop-shadow(0 0 5px rgba(59, 130, 246, 0.5)); }
        50% { filter: drop-shadow(0 0 20px rgba(59, 130, 246, 0.8)); }
    }
    
    .animate-in {
        animation: slideInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    
    .iih-logo-image {
        animation: float 6s ease-in-out infinite, glow 3s ease-in-out infinite;
        transform-style: preserve-3d;
    }
    
    /* Advanced hover states */
    .iih-about-card,
    .iih-theme-card,
    .iih-sector-card,
    .iih-objective-card {
        transform-style: preserve-3d;
        backface-visibility: hidden;
    }
    
    /* Magnetic effect */
    .iih-objective-card {
        transition: transform 0.1s ease-out;
    }
    
    /* Glass morphism enhancements */
    .glass-effect {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: 
            0 8px 32px rgba(0, 0, 0, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.5);
    }
    
    /* Loading states */
    .lazy {
        filter: blur(5px);
        transition: filter 0.3s;
    }
    
    /* Performance optimizations */
    * {
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }
    
    /* Advanced shadows */
    .elite-shadow {
        box-shadow: 
            0 2px 4px rgba(0, 0, 0, 0.1),
            0 8px 16px rgba(0, 0, 0, 0.1),
            0 16px 32px rgba(0, 0, 0, 0.1);
    }
    
    /* Smooth transitions */
    .smooth-transition {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
`;
document.head.appendChild(style);