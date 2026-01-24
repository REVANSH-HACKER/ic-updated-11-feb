// WEF Leading Voices Carousel - Matches HTML structure
let currentSlide = 0;
const totalSlides = 2; // We have 2 slides in the HTML

document.addEventListener('DOMContentLoaded', function() {
    initializeWEFCarousel();

    // Auto-resize on window resize
    window.addEventListener('resize', function() {
        updateWEFCarousel();
    });

    // Add click handlers to video cards for playback
    setupVideoPlayback();
});

function initializeWEFCarousel() {
    const prevBtn = document.getElementById('wefNavPrev');
    const nextBtn = document.getElementById('wefNavNext');
    const dots = document.querySelectorAll('.wef-dot');

    // Set up click handlers for navigation buttons
    if (prevBtn) {
        prevBtn.addEventListener('click', function() {
            navigateSlide('prev');
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener('click', function() {
            navigateSlide('next');
        });
    }

    // Set up click handlers for dots
    dots.forEach((dot, index) => {
        dot.addEventListener('click', function() {
            goToSlide(index);
        });
    });

    // Initial update
    updateWEFCarousel();
}

function navigateSlide(direction) {
    if (direction === 'next' && currentSlide < totalSlides - 1) {
        currentSlide++;
    } else if (direction === 'prev' && currentSlide > 0) {
        currentSlide--;
    }
    updateWEFCarousel();
}

function goToSlide(slideIndex) {
    if (slideIndex >= 0 && slideIndex < totalSlides) {
        currentSlide = slideIndex;
        updateWEFCarousel();
    }
}

function updateWEFCarousel() {
    const grid = document.getElementById('wefVoicesGrid');
    const prevBtn = document.getElementById('wefNavPrev');
    const nextBtn = document.getElementById('wefNavNext');
    const dots = document.querySelectorAll('.wef-dot');

    if (!grid) {
        console.error('WEF Carousel: Grid element not found!');
        return;
    }

    // Ensure grid is visible
    grid.style.display = 'flex';
    grid.style.visibility = 'visible';

    // Calculate the width to translate
    // Each slide should be 50% of the grid width (grid is 200% wide, slide is 50%)
    const containerWidth = grid.parentElement.offsetWidth;
    const translateX = -currentSlide * containerWidth;

    // Apply transform
    grid.style.transform = `translateX(${translateX}px)`;

    console.log('WEF Carousel Update:', {
        currentSlide,
        containerWidth,
        translateX,
        gridWidth: grid.offsetWidth
    });

    // Update navigation button states
    if (prevBtn) {
        if (currentSlide === 0) {
            prevBtn.disabled = true;
            prevBtn.style.opacity = '0.3';
            prevBtn.style.cursor = 'not-allowed';
        } else {
            prevBtn.disabled = false;
            prevBtn.style.opacity = '1';
            prevBtn.style.cursor = 'pointer';
        }
    }

    if (nextBtn) {
        if (currentSlide === totalSlides - 1) {
            nextBtn.disabled = true;
            nextBtn.style.opacity = '0.3';
            nextBtn.style.cursor = 'not-allowed';
        } else {
            nextBtn.disabled = false;
            nextBtn.style.opacity = '1';
            nextBtn.style.cursor = 'pointer';
        }
    }

    // Update dots
    dots.forEach((dot, index) => {
        if (index === currentSlide) {
            dot.classList.add('active');
            dot.setAttribute('aria-selected', 'true');
            dot.setAttribute('tabindex', '0');
        } else {
            dot.classList.remove('active');
            dot.setAttribute('aria-selected', 'false');
            dot.setAttribute('tabindex', '-1');
        }
    });
}

// Touch/swipe support for mobile
let touchStartX = 0;
let touchEndX = 0;

document.addEventListener('touchstart', function(e) {
    const carousel = e.target.closest('.wef-voices-container-wrapper');
    if (carousel) {
        touchStartX = e.changedTouches[0].screenX;
    }
}, { passive: true });

document.addEventListener('touchend', function(e) {
    const carousel = e.target.closest('.wef-voices-container-wrapper');
    if (carousel) {
        touchEndX = e.changedTouches[0].screenX;
        handleSwipe();
    }
}, { passive: true });

function handleSwipe() {
    const swipeThreshold = 50; // minimum distance for a swipe
    const diff = touchStartX - touchEndX;

    if (Math.abs(diff) > swipeThreshold) {
        if (diff > 0) {
            // Swipe left - go to next slide
            navigateSlide('next');
        } else {
            // Swipe right - go to previous slide
            navigateSlide('prev');
        }
    }
}

// Keyboard navigation
document.addEventListener('keydown', function(e) {
    const carousel = document.querySelector('.wef-voices-container-wrapper');
    if (carousel && document.activeElement.closest('.wef-voices-container-wrapper')) {
        if (e.key === 'ArrowLeft') {
            e.preventDefault();
            navigateSlide('prev');
        } else if (e.key === 'ArrowRight') {
            e.preventDefault();
            navigateSlide('next');
        }
    }
});

// Video modal functionality
function openVideoModal(videoSrc) {
    const modal = document.createElement('div');
    modal.className = 'wef-video-modal';
    modal.innerHTML = `
        <div class="wef-modal-overlay" onclick="closeWEFVideoModal()"></div>
        <div class="wef-modal-content">
            <button class="wef-modal-close" onclick="closeWEFVideoModal()">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
            </button>
            <video controls autoplay class="wef-modal-video">
                <source src="${videoSrc}" type="video/mp4">
                Your browser does not support the video tag.
            </video>
        </div>
    `;

    document.body.appendChild(modal);
    document.body.style.overflow = 'hidden';

    // Add escape key listener
    document.addEventListener('keydown', handleModalEscape);
}

function closeWEFVideoModal() {
    const modal = document.querySelector('.wef-video-modal');
    if (modal) {
        modal.remove();
        document.body.style.overflow = '';
        document.removeEventListener('keydown', handleModalEscape);
    }
}

function handleModalEscape(e) {
    if (e.key === 'Escape') {
        closeWEFVideoModal();
    }
}

// Setup video playback handlers
function setupVideoPlayback() {
    const videoCards = document.querySelectorAll('.wef-voice-card');

    videoCards.forEach(card => {
        const video = card.querySelector('.wef-video-element');
        const playButton = card.querySelector('.wef-play-button-small');
        const overlay = card.querySelector('.wef-video-overlay');

        if (!video) return; // Skip "coming soon" card

        // Click on play button
        if (playButton) {
            playButton.addEventListener('click', function(e) {
                e.stopPropagation();
                toggleVideoPlayback(video);
            });
        }

        // Click on overlay
        if (overlay) {
            overlay.addEventListener('click', function(e) {
                e.stopPropagation();
                toggleVideoPlayback(video);
            });
        }

        // Click on video container
        const videoContainer = card.querySelector('.wef-video-container');
        if (videoContainer) {
            videoContainer.addEventListener('click', function(e) {
                // Only if not clicking directly on video element (which has native controls)
                if (e.target === videoContainer || e.target === overlay || e.target.closest('.wef-play-button-small')) {
                    e.stopPropagation();
                    toggleVideoPlayback(video);
                }
            });
        }
    });
}

function toggleVideoPlayback(video) {
    if (video.paused) {
        // Pause all other videos first
        document.querySelectorAll('.wef-video-element').forEach(v => {
            if (v !== video) {
                v.pause();
            }
        });

        video.play();
        console.log('Playing video:', video.src);
    } else {
        video.pause();
        console.log('Pausing video:', video.src);
    }
}

// Make functions globally available
window.openVideoModal = openVideoModal;
window.closeWEFVideoModal = closeWEFVideoModal;
window.navigateSlide = navigateSlide;
window.goToSlide = goToSlide;
