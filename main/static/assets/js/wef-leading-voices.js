// WEF Leading Voices Functionality - Professional Implementation
class WEFLeadingVoices {
    constructor() {
        this.currentSlide = 0;
        this.totalSlides = 0;
        this.cardsPerSlide = 4;
        this.isTransitioning = false;
        this.container = null;
        this.slideWidth = 100;
        this.init();
    }

    init() {
        this.container = document.querySelector('.wef-leading-voices-section');
        if (!this.container) {
            console.warn('WEF Leading Voices section not found');
            return;
        }
        this.calculateLayout();
        this.bindEvents();
        this.updateNavigation();
        this.addKeyboardSupport();
        this.addSwipeSupport();
        
        // Handle window resize
        window.addEventListener('resize', () => {
            this.calculateLayout();
            this.updateCarousel();
        });
    }

    bindEvents() {
        // Bind small play button clicks for in-frame playback
        document.querySelectorAll('.wef-play-button-small').forEach((button, index) => {
            button.addEventListener('click', (e) => {
                e.stopPropagation();
                const card = button.closest('.wef-voice-card');
                const video = card.querySelector('.wef-video-element');
                this.playVideoInFrame(video, button);
            });
        });

        // Bind navigation dots
        document.querySelectorAll('.wef-dot').forEach((dot, index) => {
            dot.addEventListener('click', () => {
                this.goToSlide(index);
            });
        });

        // Add navigation arrows functionality
        const prevBtn = document.getElementById('wefNavPrev');
        const nextBtn = document.getElementById('wefNavNext');
        
        if (prevBtn) {
            prevBtn.addEventListener('click', () => {
                this.previousSlide();
            });
        }
        
        if (nextBtn) {
            nextBtn.addEventListener('click', () => {
                this.nextSlide();
            });
        }

        // Handle video events with performance optimization
        document.querySelectorAll('.wef-video-element').forEach(video => {
            // Lazy load videos when they come into view
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const videoElement = entry.target;
                        if (videoElement.dataset.src) {
                            videoElement.src = videoElement.dataset.src;
                            videoElement.load();
                            delete videoElement.dataset.src;
                        }
                        observer.unobserve(videoElement);
                    }
                });
            }, { threshold: 0.1 });
            
            observer.observe(video);
            
            // Error handling
            video.addEventListener('error', (e) => {
                console.warn('Video loading error:', e);
                const container = video.closest('.wef-video-container');
                if (container) {
                    container.classList.add('video-error');
                }
            });
            
            video.addEventListener('play', () => {
                // Hide play button and overlay when video starts playing
                const button = video.parentElement.querySelector('.wef-play-button-small');
                const overlay = video.parentElement.querySelector('.wef-video-overlay');
                if (button) {
                    button.style.display = 'none';
                }
                if (overlay) {
                    overlay.style.display = 'none';
                }
            });

            video.addEventListener('pause', () => {
                // Show play button and overlay when video is paused
                const button = video.parentElement.querySelector('.wef-play-button-small');
                const overlay = video.parentElement.querySelector('.wef-video-overlay');
                if (button) {
                    button.style.display = 'flex';
                }
                if (overlay) {
                    overlay.style.display = 'block';
                }
            });

            video.addEventListener('ended', () => {
                // Show play button and overlay when video ends
                const button = video.parentElement.querySelector('.wef-play-button-small');
                const overlay = video.parentElement.querySelector('.wef-video-overlay');
                if (button) {
                    button.style.display = 'flex';
                }
                if (overlay) {
                    overlay.style.display = 'block';
                }
            });
        });
    }

    playVideoInFrame(video, button) {
        // Pause all other videos first
        document.querySelectorAll('.wef-video-element').forEach(otherVideo => {
            if (otherVideo !== video) {
                otherVideo.pause();
            }
        });

        // Toggle play/pause for the clicked video
        if (video.paused) {
            video.play().catch(error => {
                console.error('Error playing video:', error);
            });
        } else {
            video.pause();
        }
    }

    goToSlide(slideIndex) {
        if (slideIndex >= 0 && slideIndex < this.totalSlides) {
            this.currentSlide = slideIndex;
            this.updateCarousel();
            
            // Pause all videos when switching slides
            document.querySelectorAll('.wef-video-element').forEach(video => {
                video.pause();
            });
        }
    }

    previousSlide() {
        if (this.currentSlide > 0) {
            this.currentSlide--;
            this.updateCarousel();
        }
    }

    nextSlide() {
        if (this.currentSlide < this.totalSlides - 1) {
            this.currentSlide++;
            this.updateCarousel();
        }
    }

    updateCarousel() {
        if (this.isTransitioning) return;
        
        const carousel = document.getElementById('wefVoicesGrid');
        if (carousel) {
            this.isTransitioning = true;
            const translateX = -this.currentSlide * this.slideWidth;
            carousel.style.transform = `translateX(${translateX}%)`;
            
            
            // Reset transition flag after animation completes
            setTimeout(() => {
                this.isTransitioning = false;
            }, 500);
        }
        
        this.updateNavigation();
    }

    updateNavigation() {
        // Update dots
        document.querySelectorAll('.wef-dot').forEach((dot, index) => {
            const isActive = index === this.currentSlide;
            dot.classList.toggle('active', isActive);
        });
        
        // Update arrows with proper disabled state
        const prevBtn = document.getElementById('wefNavPrev');
        const nextBtn = document.getElementById('wefNavNext');
        
        if (prevBtn) {
            const isDisabled = this.currentSlide === 0;
            prevBtn.disabled = isDisabled;
            prevBtn.style.opacity = isDisabled ? '0.3' : '1';
        }
        
        if (nextBtn) {
            const isDisabled = this.currentSlide === this.totalSlides - 1;
            nextBtn.disabled = isDisabled;
            nextBtn.style.opacity = isDisabled ? '0.3' : '1';
        }
    }

    // Professional keyboard navigation support
    addKeyboardSupport() {
        this.container.addEventListener('keydown', (e) => {
            // Only respond when focus is within the carousel
            if (!this.container.contains(document.activeElement)) return;
            
            switch (e.key) {
                case 'ArrowLeft':
                    e.preventDefault();
                    this.previousSlide();
                    break;
                case 'ArrowRight':
                    e.preventDefault();
                    this.nextSlide();
                    break;
                case 'Home':
                    e.preventDefault();
                    this.goToSlide(0);
                    break;
                case 'End':
                    e.preventDefault();
                    this.goToSlide(this.totalSlides - 1);
                    break;
            }
        });
    }

    // Professional swipe/touch support
    addSwipeSupport() {
        let startX = 0;
        let startY = 0;
        let isDragging = false;
        
        const carousel = this.container.querySelector('.wef-voices-carousel-container');
        if (!carousel) return;
        
        const handleStart = (clientX, clientY) => {
            startX = clientX;
            startY = clientY;
            isDragging = true;
        };
        
        const handleEnd = (clientX, clientY) => {
            if (!isDragging) return;
            
            const diffX = startX - clientX;
            const diffY = startY - clientY;
            
            // Only respond to horizontal swipes that are significant
            if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 50) {
                if (diffX > 0) {
                    this.nextSlide();
                } else {
                    this.previousSlide();
                }
            }
            
            isDragging = false;
        };
        
        // Touch events
        carousel.addEventListener('touchstart', (e) => {
            const touch = e.touches[0];
            handleStart(touch.clientX, touch.clientY);
        }, { passive: true });
        
        carousel.addEventListener('touchend', (e) => {
            const touch = e.changedTouches[0];
            handleEnd(touch.clientX, touch.clientY);
        }, { passive: true });
        
        // Mouse events for desktop drag
        carousel.addEventListener('mousedown', (e) => {
            handleStart(e.clientX, e.clientY);
            e.preventDefault();
        });
        
        carousel.addEventListener('mouseup', (e) => {
            handleEnd(e.clientX, e.clientY);
        });
        
        // Prevent context menu on long press
        carousel.addEventListener('contextmenu', (e) => {
            if (isDragging) {
                e.preventDefault();
            }
        });
    }

    // Calculate responsive layout dynamically
    calculateLayout() {
        const width = window.innerWidth;
        const carousel = document.getElementById('wefVoicesGrid');
        const slides = carousel ? carousel.querySelectorAll('.wef-voices-slide') : [];
        const cards = carousel ? carousel.querySelectorAll('.wef-voice-card') : [];
        const totalCards = cards.length;
        
        // Determine cards per slide based on viewport
        if (width <= 480) {
            this.cardsPerSlide = 1;
        } else if (width <= 768) {
            this.cardsPerSlide = 2;
        } else if (width <= 1024) {
            this.cardsPerSlide = 3;
        } else {
            this.cardsPerSlide = 4;
        }
        
        // Calculate total slides and dimensions
        this.totalSlides = Math.ceil(totalCards / this.cardsPerSlide);
        this.slideWidth = 100; // Each slide is 100% width
        
        // Update carousel and slide dimensions
        if (carousel) {
            carousel.style.width = `${this.totalSlides * 100}%`;
        }
        
        // Update individual slide widths
        slides.forEach(slide => {
            slide.style.width = `${100 / this.totalSlides}%`;
        });
        
        // Update card widths within slides
        cards.forEach((card, index) => {
            const slideIndex = Math.floor(index / this.cardsPerSlide);
            card.style.width = `calc(${100 / this.cardsPerSlide}% - ${(this.cardsPerSlide - 1) * 1.5 / this.cardsPerSlide}rem)`;
        });
        
        // Update dots
        this.updateDots();
        
        // Ensure current slide is within bounds
        if (this.currentSlide >= this.totalSlides) {
            this.currentSlide = Math.max(0, this.totalSlides - 1);
        }
    }
    
    // Update navigation dots based on slide count
    updateDots() {
        const dotsContainer = document.querySelector('.wef-navigation-dots');
        if (!dotsContainer) return;
        
        // Clear existing dots and event listeners
        dotsContainer.innerHTML = '';
        
        // Use event delegation for robustness
        if (!dotsContainer.dataset.hasListener) {
            dotsContainer.addEventListener('click', (e) => {
                const dot = e.target.closest('.wef-dot');
                if (dot) {
                    const slideIndex = parseInt(dot.dataset.slide, 10);
                    if (!isNaN(slideIndex)) {
                        this.goToSlide(slideIndex);
                    }
                }
            });
            dotsContainer.dataset.hasListener = 'true';
        }
        
        // Create new dots
        for (let i = 0; i < this.totalSlides; i++) {
            const dot = document.createElement('button');
            dot.className = `wef-dot ${i === this.currentSlide ? 'active' : ''}`;
            dot.setAttribute('data-slide', i.toString());
            
            dotsContainer.appendChild(dot);
        }
    }
    
}

// Initialize when page loads
let wefVoices;
document.addEventListener('DOMContentLoaded', function() {
    wefVoices = new WEFLeadingVoices();
});