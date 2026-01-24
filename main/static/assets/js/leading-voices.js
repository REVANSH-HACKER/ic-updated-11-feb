// Leading Voices Carousel Functionality
let leadingVoicesCurrentSlide = 0;
let leadingVoicesTotalSlides = 2; // 4 cards per slide, so 8 cards = 2 slides
let cardsPerView = 4;
let cardWidth = 380 + 24; // card width + gap

// Initialize carousel on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeCarousel();
    updateCarousel();
    
    // Auto-resize on window resize
    window.addEventListener('resize', function() {
        handleResponsive();
        updateCarousel();
    });
});

function initializeCarousel() {
    handleResponsive();
    const indicators = document.getElementById('carouselIndicators');
    if (indicators) {
        indicators.innerHTML = '';
        for (let i = 0; i < leadingVoicesTotalSlides; i++) {
            const indicator = document.createElement('div');
            indicator.className = `carousel-indicator ${i === 0 ? 'active' : ''}`;
            indicator.onclick = () => goToSlide(i);
            indicators.appendChild(indicator);
        }
    }
}

function handleResponsive() {
    const width = window.innerWidth;
    if (width <= 480) {
        cardsPerView = 1;
        cardWidth = 280 + 24;
        leadingVoicesTotalSlides = 8;
    } else if (width <= 768) {
        cardsPerView = 2;
        cardWidth = 300 + 24;
        leadingVoicesTotalSlides = 4;
    } else if (width <= 1024) {
        cardsPerView = 3;
        cardWidth = 340 + 24;
        leadingVoicesTotalSlides = Math.ceil(8 / 3);
    } else {
        cardsPerView = 4;
        cardWidth = 380 + 24;
        leadingVoicesTotalSlides = 2;
    }
}

function updateCarousel() {
    const track = document.getElementById('leadingVoicesTrack');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const indicators = document.querySelectorAll('.carousel-indicator');
    
    if (track) {
        const translateX = -leadingVoicesCurrentSlide * (cardWidth * cardsPerView);
        track.style.transform = `translateX(${translateX}px)`;
    }
    
    // Update navigation buttons
    if (prevBtn) {
        prevBtn.classList.toggle('disabled', leadingVoicesCurrentSlide === 0);
    }
    if (nextBtn) {
        nextBtn.classList.toggle('disabled', leadingVoicesCurrentSlide === leadingVoicesTotalSlides - 1);
    }
    
    // Update indicators
    indicators.forEach((indicator, index) => {
        indicator.classList.toggle('active', index === leadingVoicesCurrentSlide);
    });
}

function slideCarousel(direction) {
    if (direction === 'next' && leadingVoicesCurrentSlide < leadingVoicesTotalSlides - 1) {
        leadingVoicesCurrentSlide++;
    } else if (direction === 'prev' && leadingVoicesCurrentSlide > 0) {
        leadingVoicesCurrentSlide--;
    }
    updateCarousel();
}

function goToSlide(slideIndex) {
    if (slideIndex >= 0 && slideIndex < leadingVoicesTotalSlides) {
        leadingVoicesCurrentSlide = slideIndex;
        updateCarousel();
    }
}

function playVideo(videoSrc) {
    console.log('Playing video:', videoSrc);
    
    // Create video modal
    const modal = document.createElement('div');
    modal.id = 'videoModal';
    modal.className = 'video-modal';
    modal.innerHTML = `
        <div class="video-modal-overlay" onclick="closeVideoModal()"></div>
        <div class="video-modal-content">
            <button class="video-modal-close" onclick="closeVideoModal()">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
            </button>
            <video controls autoplay class="video-modal-player">
                <source src="${videoSrc}" type="video/mp4">
                Your browser does not support the video tag.
            </video>
        </div>
    `;
    
    document.body.appendChild(modal);
    document.body.style.overflow = 'hidden';
    
    // Add event listener for escape key
    document.addEventListener('keydown', handleVideoModalEscape);
}

function closeVideoModal() {
    const modal = document.getElementById('videoModal');
    if (modal) {
        modal.remove();
        document.body.style.overflow = '';
        document.removeEventListener('keydown', handleVideoModalEscape);
    }
}

function handleVideoModalEscape(e) {
    if (e.key === 'Escape') {
        closeVideoModal();
    }
}

// Touch/swipe support for mobile
let startX = 0;
let startY = 0;
let currentX = 0;
let currentY = 0;
let isDragging = false;

document.addEventListener('touchstart', handleTouchStart, { passive: true });
document.addEventListener('touchmove', handleTouchMove, { passive: true });
document.addEventListener('touchend', handleTouchEnd, { passive: true });

// Mouse drag support for desktop
document.addEventListener('mousedown', handleMouseStart);
document.addEventListener('mousemove', handleMouseMove);
document.addEventListener('mouseup', handleMouseEnd);

function handleTouchStart(e) {
    startX = e.touches[0].clientX;
    startY = e.touches[0].clientY;
    isDragging = true;
}

function handleMouseStart(e) {
    // Only activate on carousel area
    if (e.target.closest('.leading-voices-carousel')) {
        startX = e.clientX;
        startY = e.clientY;
        isDragging = true;
    }
}

function handleTouchMove(e) {
    if (!isDragging) return;
    currentX = e.touches[0].clientX;
    currentY = e.touches[0].clientY;
}

function handleMouseMove(e) {
    if (!isDragging) return;
    currentX = e.clientX;
    currentY = e.clientY;
}

function handleTouchEnd() {
    handleEnd();
}

function handleMouseEnd() {
    handleEnd();
}

function handleEnd() {
    if (!isDragging) return;
    
    const diffX = startX - currentX;
    const diffY = startY - currentY;
    
    // Only process horizontal swipes
    if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 50) {
        if (diffX > 0) {
            // Swipe left - go to next slide
            slideCarousel('next');
        } else {
            // Swipe right - go to previous slide
            slideCarousel('prev');
        }
    }
    
    isDragging = false;
    startX = 0;
    startY = 0;
    currentX = 0;
    currentY = 0;
}

// Keyboard navigation
document.addEventListener('keydown', function(e) {
    if (document.activeElement.closest('.leading-voices-carousel')) {
        if (e.key === 'ArrowLeft') {
            e.preventDefault();
            slideCarousel('prev');
        } else if (e.key === 'ArrowRight') {
            e.preventDefault();
            slideCarousel('next');
        }
    }
});

// Auto-play functionality (optional)
let autoPlayInterval;
let isAutoPlaying = false;

function startAutoPlay() {
    if (isAutoPlaying) return;
    
    isAutoPlaying = true;
    autoPlayInterval = setInterval(() => {
        if (leadingVoicesCurrentSlide < leadingVoicesTotalSlides - 1) {
            slideCarousel('next');
        } else {
            leadingVoicesCurrentSlide = 0;
            updateCarousel();
        }
    }, 5000); // Change slide every 5 seconds
}

function stopAutoPlay() {
    if (!isAutoPlaying) return;
    
    isAutoPlaying = false;
    clearInterval(autoPlayInterval);
}

// Optional: Start auto-play after page loads
// setTimeout(startAutoPlay, 3000);

// Stop auto-play on user interaction
document.addEventListener('click', function(e) {
    if (e.target.closest('.leading-voices-carousel')) {
        stopAutoPlay();
    }
});