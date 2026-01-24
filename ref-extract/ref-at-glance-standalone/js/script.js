// REF at Glance - Carousel and Gallery JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initRefGlanceCarousel();
    initImageGallery();
});

// REF at Glance Carousel
function initRefGlanceCarousel() {
    const carouselImages = document.querySelector('.ref-carousel-images');
    const cards = document.querySelectorAll('.ref-carousel-card');
    const dots = document.querySelectorAll('.ref-dot');
    const prevBtn = document.querySelector('.ref-arrow-prev');
    const nextBtn = document.querySelector('.ref-arrow-next');
    const titleEl = document.querySelector('.ref-carousel-title');
    const descEl = document.querySelector('.ref-carousel-description');
    
    if (!cards.length || !dots.length) return;
    
    let currentIndex = 0;
    const totalSlides = cards.length;
    
    // Event data for all 9 India Chamber events
    const events = [
        {
            title: "MOA Signing between India Chamber and ICMR",
            description: "A landmark memorandum of agreement signing between India Chamber and Indian Council of Medical Research (ICMR), establishing strategic collaboration for advancing healthcare and medical research initiatives across India."
        },
        {
            title: "IHD Summit",
            description: "The India Health Dialogue Summit brought together healthcare leaders, policymakers, and industry experts to discuss transformative healthcare solutions and collaborative opportunities for advancing India's health infrastructure."
        },
        {
            title: "MOU with IMA",
            description: "Strategic partnership formalized between India Chamber and Indian Medical Association (IMA), fostering collaboration on healthcare advocacy, medical education, and public health initiatives across the nation."
        },
        {
            title: "Launch of India Manufacturing Dialogue",
            description: "A flagship initiative launched to promote India's manufacturing sector, bringing together industry leaders and policymakers to discuss strategies for boosting domestic manufacturing and Make in India goals."
        },
        {
            title: "Roundtable with Maharashtra Government",
            description: "High-level roundtable discussions with Maharashtra Government officials focusing on state-level economic development, industrial policies, and collaborative initiatives for business growth."
        },
        {
            title: "Dialogue with Sh. Paras Paswan UM for Food Processing, GOI",
            description: "An insightful dialogue with Hon'ble Union Minister Shri Paras Paswan, discussing the future of food processing industry in India, policy frameworks, and opportunities for growth in the sector."
        },
        {
            title: "Stakeholder Meeting on Smart and Sustainable Gaushalas",
            description: "A pioneering stakeholder meeting focused on modernizing cow shelters with sustainable practices, integrating technology and traditional wisdom for animal welfare and rural economic development."
        },
        {
            title: "Rural Economic Forum",
            description: "The flagship annual summit bringing together policymakers, entrepreneurs, and thought leaders to shape the future of rural India. Setting the global agenda for ruralisation and sustainability."
        },
        {
            title: "CEO Roundtable",
            description: "An exclusive gathering of top business leaders and CEOs to discuss strategic priorities, industry challenges, and collaborative solutions for driving India's economic growth and global competitiveness."
        }
    ];
    
    function updateCarousel(index) {
        // Update active card
        cards.forEach((card, i) => {
            card.classList.remove('active', 'prev', 'next');
            const position = i - index;
            
            if (position === 0) {
                card.classList.add('active');
                card.style.transform = 'translateX(0) scale(1)';
                card.style.opacity = '1';
                card.style.zIndex = '10';
            } else if (position === -1 || (index === 0 && i === totalSlides - 1)) {
                card.classList.add('prev');
                card.style.transform = 'translateX(-30%) scale(0.85)';
                card.style.opacity = '0.5';
                card.style.zIndex = '5';
            } else if (position === 1 || (index === totalSlides - 1 && i === 0)) {
                card.classList.add('next');
                card.style.transform = 'translateX(30%) scale(0.85)';
                card.style.opacity = '0.5';
                card.style.zIndex = '5';
            } else {
                card.style.transform = 'translateX(0) scale(0.7)';
                card.style.opacity = '0';
                card.style.zIndex = '1';
            }
        });
        
        // Update dots
        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === index);
        });
        
        // Update content with animation
        if (titleEl && descEl && events[index]) {
            titleEl.style.opacity = '0';
            descEl.style.opacity = '0';
            
            setTimeout(() => {
                titleEl.textContent = events[index].title;
                descEl.textContent = events[index].description;
                titleEl.style.opacity = '1';
                descEl.style.opacity = '1';
            }, 200);
        }
        
        currentIndex = index;
    }
    
    function goToSlide(index) {
        if (index < 0) index = totalSlides - 1;
        if (index >= totalSlides) index = 0;
        updateCarousel(index);
    }
    
    function nextSlide() {
        goToSlide(currentIndex + 1);
    }
    
    function prevSlide() {
        goToSlide(currentIndex - 1);
    }
    
    // Event listeners
    if (prevBtn) prevBtn.addEventListener('click', prevSlide);
    if (nextBtn) nextBtn.addEventListener('click', nextSlide);
    
    dots.forEach((dot, i) => {
        dot.addEventListener('click', () => goToSlide(i));
    });
    
    // Keyboard navigation
    document.addEventListener('keydown', (e) => {
        const carouselSection = document.querySelector('.ref-at-glance');
        if (carouselSection) {
            const rect = carouselSection.getBoundingClientRect();
            const isInView = rect.top < window.innerHeight && rect.bottom > 0;
            
            if (isInView) {
                if (e.key === 'ArrowLeft') prevSlide();
                if (e.key === 'ArrowRight') nextSlide();
            }
        }
    });
    
    // Touch/swipe support
    let touchStartX = 0;
    let touchEndX = 0;
    
    if (carouselImages) {
        carouselImages.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
        });
        
        carouselImages.addEventListener('touchend', (e) => {
            touchEndX = e.changedTouches[0].screenX;
            const diff = touchStartX - touchEndX;
            
            if (Math.abs(diff) > 50) {
                if (diff > 0) nextSlide();
                else prevSlide();
            }
        });
    }
    
    // Auto-play (every 6 seconds)
    let autoplayInterval = setInterval(nextSlide, 6000);
    
    // Pause on hover
    const carousel = document.querySelector('.ref-glance-carousel');
    if (carousel) {
        carousel.addEventListener('mouseenter', () => {
            clearInterval(autoplayInterval);
        });
        
        carousel.addEventListener('mouseleave', () => {
            autoplayInterval = setInterval(nextSlide, 6000);
        });
    }
    
    // Initialize first slide
    updateCarousel(0);
}

// Image Gallery Slider
function initImageGallery() {
    const modal = document.getElementById('galleryModal');
    const galleryImage = document.getElementById('galleryImage');
    const currentIndexEl = document.getElementById('galleryCurrentIndex');
    const totalCountEl = document.getElementById('galleryTotalCount');
    const dotsContainer = document.getElementById('galleryDots');
    const closeBtn = document.querySelector('.gallery-close');
    const prevBtn = document.querySelector('.gallery-prev');
    const nextBtn = document.querySelector('.gallery-next');
    const backdrop = document.querySelector('.gallery-modal-backdrop');
    
    if (!modal) return;
    
    let currentImages = [];
    let currentGalleryIndex = 0;
    
    // Find all carousel cards with gallery data
    const galleryCards = document.querySelectorAll('.ref-carousel-card[data-gallery]');
    
    galleryCards.forEach(card => {
        card.classList.add('has-gallery');
        
        card.addEventListener('click', function(e) {
            if (this.classList.contains('active')) {
                e.preventDefault();
                e.stopPropagation();
                const imagesAttr = this.getAttribute('data-images');
                if (imagesAttr) {
                    currentImages = imagesAttr.split(',').map(img => img.trim());
                    currentGalleryIndex = 0;
                    openGallery();
                }
            }
        });
    });
    
    function openGallery() {
        if (currentImages.length === 0) return;
        
        totalCountEl.textContent = currentImages.length;
        
        dotsContainer.innerHTML = '';
        currentImages.forEach((_, i) => {
            const dot = document.createElement('span');
            dot.className = 'gallery-dot' + (i === 0 ? ' active' : '');
            dot.addEventListener('click', () => goToImage(i));
            dotsContainer.appendChild(dot);
        });
        
        updateGalleryImage();
        
        modal.style.display = 'flex';
        setTimeout(() => {
            modal.classList.add('active');
        }, 10);
        
        document.body.style.overflow = 'hidden';
    }
    
    function closeGallery() {
        modal.classList.remove('active');
        setTimeout(() => {
            modal.style.display = 'none';
        }, 300);
        document.body.style.overflow = '';
    }
    
    function updateGalleryImage() {
        galleryImage.style.opacity = '0';
        galleryImage.style.transform = 'scale(0.95)';
        
        setTimeout(() => {
            galleryImage.src = currentImages[currentGalleryIndex];
            galleryImage.style.opacity = '1';
            galleryImage.style.transform = 'scale(1)';
        }, 150);
        
        currentIndexEl.textContent = currentGalleryIndex + 1;
        
        const dots = dotsContainer.querySelectorAll('.gallery-dot');
        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === currentGalleryIndex);
        });
    }
    
    function goToImage(index) {
        if (index < 0) index = currentImages.length - 1;
        if (index >= currentImages.length) index = 0;
        currentGalleryIndex = index;
        updateGalleryImage();
    }
    
    function nextImage() {
        goToImage(currentGalleryIndex + 1);
    }
    
    function prevImage() {
        goToImage(currentGalleryIndex - 1);
    }
    
    // Event listeners
    if (closeBtn) closeBtn.addEventListener('click', closeGallery);
    if (backdrop) backdrop.addEventListener('click', closeGallery);
    if (prevBtn) prevBtn.addEventListener('click', prevImage);
    if (nextBtn) nextBtn.addEventListener('click', nextImage);
    
    // Keyboard navigation
    document.addEventListener('keydown', (e) => {
        if (!modal.classList.contains('active')) return;
        
        if (e.key === 'Escape') closeGallery();
        if (e.key === 'ArrowLeft') prevImage();
        if (e.key === 'ArrowRight') nextImage();
    });
    
    // Touch/swipe support
    let touchStartX = 0;
    let touchEndX = 0;
    
    modal.addEventListener('touchstart', (e) => {
        touchStartX = e.changedTouches[0].screenX;
    });
    
    modal.addEventListener('touchend', (e) => {
        touchEndX = e.changedTouches[0].screenX;
        const diff = touchStartX - touchEndX;
        
        if (Math.abs(diff) > 50) {
            if (diff > 0) nextImage();
            else prevImage();
        }
    });
}
