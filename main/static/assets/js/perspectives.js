// Perspectives Section JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Add click handlers for each spotlight item
    const spotlightItems = document.querySelectorAll('.spotlight-featured, .spotlight-secondary, .spotlight-small');
    
    spotlightItems.forEach(item => {
        item.addEventListener('click', function(e) {
            // Get the category and title for navigation
            const category = this.querySelector('.spotlight-category').textContent;
            const title = this.querySelector('.spotlight-featured-title, .spotlight-title-text').textContent;
            
            // You can add navigation logic here
            console.log('Clicked on:', category, '-', title);
            
            // Example: Navigate to article page
            // window.location.href = `/articles/${category.toLowerCase().replace(/\s+/g, '-')}`;
        });
        
        // Add keyboard accessibility
        item.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.click();
            }
        });
        
        // Make items focusable for accessibility
        item.setAttribute('tabindex', '0');
        item.setAttribute('role', 'button');
    });
    
    // Handle "More Stories" link
    const moreStoriesLink = document.querySelector('.spotlight-more-link');
    if (moreStoriesLink) {
        moreStoriesLink.addEventListener('click', function(e) {
            e.preventDefault();
            // Add your navigation logic here
            console.log('Navigate to more stories page');
            // window.location.href = '/perspectives';
        });
    }
    
    // Lazy loading for images (optional)
    const images = document.querySelectorAll('.spotlight-image img');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.src; // Trigger load if not already loaded
                observer.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
    
    // Add smooth scroll behavior for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href && href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
});

// Optional: Add dynamic content loading
function loadMorePerspectives() {
    // Simulate loading more content
    const moreContent = [
        {
            category: "TECHNOLOGY",
            title: "The future of sustainable tech in emerging markets",
            image: "https://images.unsplash.com/photo-1518709268805-4e9042af2176",
            type: "small"
        },
        {
            category: "POLICY",
            title: "How new policies are shaping global trade",
            image: "https://images.unsplash.com/photo-1590736969955-71cc94901144",
            type: "small"
        }
    ];
    
    const smallGrid = document.querySelector('.spotlight-small-grid');
    
    moreContent.forEach(item => {
        const article = document.createElement('article');
        article.className = 'spotlight-small';
        article.innerHTML = `
            <div class="spotlight-image">
                <img src="${item.image}" alt="${item.category}">
            </div>
            <div class="spotlight-content">
                <div class="spotlight-category">${item.category}</div>
                <h3 class="spotlight-title-text">${item.title}</h3>
            </div>
        `;
        
        smallGrid.appendChild(article);
    });
}

// Optional: Auto-refresh content every 30 seconds
setInterval(() => {
    // Add logic to refresh content if needed
    console.log('Checking for new perspectives...');
}, 30000);