// Mobile Horizontal Scroll Enhancement
// Fixes video jumping and adds smooth scroll snap

document.addEventListener('DOMContentLoaded', function() {

    // ============================================
    // 1. Add scroll detection to show/hide indicators
    // ============================================

    const scrollContainers = document.querySelectorAll(
        '.impact-grid, .platform-grid, .strategic-agenda-grid, ' +
        '.perspectives-grid, .insights-grid, .spotlight-container, ' +
        '.ref-cards-grid, .ihd-pillars-grid'
    );

    scrollContainers.forEach(container => {
        container.addEventListener('scroll', function() {
            if (this.scrollLeft > 10) {
                this.classList.add('scrolled');
            }
        }, { passive: true });
    });

    // ============================================
    // 2. Fix Leading Voices - ONE video at a time
    // ============================================

    const videoContainers = document.querySelectorAll(
        '.leading-voices-container, .videos-carousel, .video-grid'
    );

    videoContainers.forEach(container => {
        let isScrolling = false;
        let scrollTimeout;

        container.addEventListener('scroll', function() {
            if (isScrolling) return;

            // Clear timeout
            clearTimeout(scrollTimeout);

            // Set timeout to snap after scrolling stops
            scrollTimeout = setTimeout(() => {
                const scrollPos = this.scrollLeft;
                const containerWidth = this.offsetWidth;
                const cardWidth = this.querySelector('.video-card, .leading-voice-card, .carousel-item')?.offsetWidth || containerWidth;

                if (cardWidth > 0) {
                    // Calculate which card we're closest to
                    const currentCard = Math.round(scrollPos / cardWidth);
                    const targetScroll = currentCard * cardWidth;

                    // Smooth scroll to nearest card
                    isScrolling = true;
                    this.scrollTo({
                        left: targetScroll,
                        behavior: 'smooth'
                    });

                    setTimeout(() => {
                        isScrolling = false;
                    }, 500);
                }
            }, 150);
        }, { passive: true });

        // Prevent default scroll behavior that causes jumping
        container.addEventListener('touchstart', function(e) {
            this.dataset.touchStart = e.touches[0].clientX;
        }, { passive: true });

        container.addEventListener('touchend', function(e) {
            const touchEnd = e.changedTouches[0].clientX;
            const touchStart = parseFloat(this.dataset.touchStart || 0);
            const diff = touchStart - touchEnd;

            // If swipe is significant, scroll one video
            if (Math.abs(diff) > 50) {
                const cardWidth = this.querySelector('.video-card, .leading-voice-card, .carousel-item')?.offsetWidth || this.offsetWidth;
                const currentScroll = this.scrollLeft;
                const currentCard = Math.floor(currentScroll / cardWidth);

                let targetCard = currentCard;
                if (diff > 0) {
                    // Swiped left - go to next video
                    targetCard = currentCard + 1;
                } else {
                    // Swiped right - go to previous video
                    targetCard = Math.max(0, currentCard - 1);
                }

                this.scrollTo({
                    left: targetCard * cardWidth,
                    behavior: 'smooth'
                });
            }
        }, { passive: true });
    });

    // ============================================
    // 3. Smooth scroll for all horizontal containers
    // ============================================

    const horizontalScrolls = document.querySelectorAll(
        '[class*="grid"], [class*="container"], [class*="carousel"]'
    );

    horizontalScrolls.forEach(element => {
        // Skip transform-based carousels (they use translateX, not native scroll)
        if (element.classList.contains('carousel-container') ||
            element.classList.contains('carousel-track') ||
            element.classList.contains('strategy-goals-carousel') ||
            element.classList.contains('strategy-goals-track') ||
            element.id === 'featuresCarouselTrack' ||
            element.id === 'strategyGoalsTrack') {
            return;
        }
        // Check if element has horizontal scroll
        if (element.scrollWidth > element.clientWidth) {
            element.style.scrollBehavior = 'smooth';
            element.style.webkitOverflowScrolling = 'touch';
        }
    });

    // ============================================
    // 4. Add swipe indicators for first-time users
    // ============================================

    function addSwipeIndicator(container) {
        if (container.scrollWidth > container.clientWidth) {
            const indicator = document.createElement('div');
            indicator.className = 'swipe-indicator';
            indicator.innerHTML = '← Swipe →';
            indicator.style.cssText = `
                position: absolute;
                bottom: 10px;
                left: 50%;
                transform: translateX(-50%);
                font-size: 0.75rem;
                color: rgba(255, 255, 255, 0.7);
                background: rgba(0, 0, 0, 0.5);
                padding: 0.25rem 0.75rem;
                border-radius: 1rem;
                pointer-events: none;
                animation: fadeOut 3s forwards;
                z-index: 10;
            `;

            // Only add if container has position relative/absolute
            const position = window.getComputedStyle(container).position;
            if (position === 'static') {
                container.style.position = 'relative';
            }

            container.appendChild(indicator);

            // Remove after fade out
            setTimeout(() => {
                indicator.remove();
            }, 3000);
        }
    }

    // Add indicators to main sections (only if not scrolled before)
    const mainContainers = document.querySelectorAll(
        '.platform-grid, .strategic-agenda-grid, .perspectives-grid, .spotlight-container'
    );

    mainContainers.forEach(container => {
        const hasSeenIndicator = localStorage.getItem('swipeIndicatorSeen');
        if (!hasSeenIndicator) {
            setTimeout(() => {
                addSwipeIndicator(container);
            }, 1000);
        }

        // Mark as seen after first scroll
        container.addEventListener('scroll', function() {
            localStorage.setItem('swipeIndicatorSeen', 'true');
        }, { once: true, passive: true });
    });

    // ============================================
    // 5. Prevent carousel auto-advance on mobile
    // ============================================

    const carousels = document.querySelectorAll('[data-ride="carousel"], .carousel');
    carousels.forEach(carousel => {
        if (window.innerWidth < 768) {
            // Disable auto-rotation
            carousel.setAttribute('data-interval', 'false');

            // If Bootstrap carousel, pause it
            if (typeof bootstrap !== 'undefined' && bootstrap.Carousel) {
                const bsCarousel = bootstrap.Carousel.getInstance(carousel);
                if (bsCarousel) {
                    bsCarousel.pause();
                }
            }
        }
    });

    // ============================================
    // 6. Accessibility - Keyboard navigation
    // ============================================

    scrollContainers.forEach(container => {
        container.setAttribute('tabindex', '0');
        container.setAttribute('role', 'region');
        container.setAttribute('aria-label', 'Scrollable content');

        container.addEventListener('keydown', function(e) {
            const cardWidth = this.querySelector('[class*="card"]')?.offsetWidth || 280;

            if (e.key === 'ArrowLeft') {
                e.preventDefault();
                this.scrollBy({ left: -cardWidth, behavior: 'smooth' });
            } else if (e.key === 'ArrowRight') {
                e.preventDefault();
                this.scrollBy({ left: cardWidth, behavior: 'smooth' });
            }
        });
    });

    // ============================================
    // 7. Performance - Debounce resize events
    // ============================================

    let resizeTimeout;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {
            // Recalculate scroll positions on orientation change
            scrollContainers.forEach(container => {
                const currentCard = Math.round(container.scrollLeft / container.offsetWidth);
                container.scrollLeft = currentCard * container.offsetWidth;
            });
        }, 250);
    });

    // ============================================
    // 8. Debug - Log scroll info (remove in production)
    // ============================================

    if (window.location.search.includes('debug=1')) {
        console.log('Mobile Scroll Enhancement Loaded');
        console.log('Scroll Containers:', scrollContainers.length);
        console.log('Video Containers:', videoContainers.length);

        scrollContainers.forEach((container, index) => {
            container.addEventListener('scroll', function() {
                console.log(`Container ${index} scrolled to:`, this.scrollLeft);
            }, { passive: true });
        });
    }
});

// ============================================
// 9. Add CSS animation for fade out
// ============================================

const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        0%, 70% { opacity: 1; }
        100% { opacity: 0; }
    }

    .swipe-indicator {
        animation: fadeOut 3s forwards;
    }
`;
document.head.appendChild(style);
