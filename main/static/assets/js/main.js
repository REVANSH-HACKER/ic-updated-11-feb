// IChamber Main JavaScript - Converted from React to Vanilla JS

// Global Variables
let isSearchOpen = false;
let isMobileMenuOpen = false;
let activeTab = null;
let currentPage = '/';

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize Application
function initializeApp() {
    setupEventListeners();
    initializeAnimations();
    initializeTabs();
    initializeCounters();
    initializeScrollReveal();
    handleRouting();
}

// Event Listeners Setup
function setupEventListeners() {
    // Search functionality
    const searchBtn = document.getElementById('search-btn');
    const searchModal = document.getElementById('search-modal');
    const closeSearch = document.getElementById('close-search');
    const searchInput = document.getElementById('search-input');

    if (searchBtn) {
        searchBtn.addEventListener('click', openSearch);
    }
    
    if (closeSearch) {
        closeSearch.addEventListener('click', closeSearchModal);
    }
    
    if (searchModal) {
        searchModal.addEventListener('click', function(e) {
            if (e.target === searchModal) {
                closeSearchModal();
            }
        });
    }

    if (searchInput) {
        searchInput.addEventListener('input', handleSearch);
    }

    // Mobile menu functionality
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    
    // Hamburger menu functionality
    const hamburgerMenu = document.getElementById('hamburger');
    const sidebar = document.getElementById('sidebar');
    const closeSidebar = document.getElementById('closeSidebar');

    if (hamburgerMenu) {
        hamburgerMenu.addEventListener('click', toggleSidebar);
    }

    if (closeSidebar) {
        closeSidebar.addEventListener('click', closeSidebarMenu);
    }

    // Sidebar dropdown functionality
    const sidebarDropdownBtns = document.querySelectorAll('.sidebar-dropdown-btn');
    sidebarDropdownBtns.forEach(btn => {
        btn.addEventListener('click', toggleSidebarDropdown);
    });

    // Sidebar nested dropdown functionality (for REF events)
    const sidebarNestedBtns = document.querySelectorAll('.sidebar-nested-btn');
    sidebarNestedBtns.forEach(btn => {
        btn.addEventListener('click', toggleSidebarNestedDropdown);
    });

    // Close sidebar when clicking outside
    document.addEventListener('click', function(e) {
        if (sidebar && !sidebar.contains(e.target) && (!hamburgerMenu || !hamburgerMenu.contains(e.target))) {
            closeSidebarMenu();
        }
    });

    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', toggleMobileMenu);
    }

    if (mobileMenu) {
        mobileMenu.addEventListener('click', function(e) {
            if (e.target.classList.contains('mobile-nav-link')) {
                closeMobileMenu();
            }
        });
    }

    // Tab functionality
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabName = this.getAttribute('data-tab');
            switchTab(tabName);
        });
    });

    // Newsletter form
    const newsletterForm = document.getElementById('newsletter-form');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', handleNewsletterSubmit);
    }

    // Video play buttons
    const videoPlayButtons = document.querySelectorAll('.video-play-btn, .video-play-button');
    videoPlayButtons.forEach(btn => {
        btn.addEventListener('click', handleVideoPlay);
    });

    // Gallery items
    const galleryItems = document.querySelectorAll('.gallery-item');
    galleryItems.forEach(item => {
        item.addEventListener('click', function() {
            const imgSrc = this.querySelector('img').src;
            const title = this.querySelector('h3').textContent;
            openLightbox(imgSrc, title);
        });
    });

    // Scroll events
    window.addEventListener('scroll', handleScroll);

    // Keyboard events
    document.addEventListener('keydown', handleKeyDown);

    // Resize events
    window.addEventListener('resize', handleResize);
}

// Search Functions
function openSearch() {
    const searchModal = document.getElementById('search-modal');
    const searchInput = document.getElementById('search-input');
    
    if (searchModal) {
        searchModal.classList.add('active');
        isSearchOpen = true;
        document.body.style.overflow = 'hidden';
        
        if (searchInput) {
            setTimeout(() => searchInput.focus(), 100);
        }
    }
}

function closeSearchModal() {
    const searchModal = document.getElementById('search-modal');
    
    if (searchModal) {
        searchModal.classList.remove('active');
        isSearchOpen = false;
        document.body.style.overflow = '';
    }
}

function handleSearch(e) {
    const query = e.target.value.toLowerCase();
    const searchResults = document.getElementById('search-results');
    
    if (!searchResults) return;
    
    if (query.length < 2) {
        searchResults.innerHTML = '';
        return;
    }

    // Mock search data - in real implementation, this would be an API call
    const searchData = [
        { title: 'Policy Advocacy Platform', url: '/platforms/policy-advocacy/', description: 'Government liaison services and policy impact analysis' },
        { title: 'Certificate of Origin Services', url: '/platforms/certificate-origin/', description: 'Digital and traditional COO services' },
        { title: 'Rural Economic Forum', url: '/rural-economic-forum/', description: 'Transforming rural India through economic innovation' },
        { title: 'About IChamber', url: '/about/', description: 'Learn about our mission and vision' },
        { title: 'Member Directory', url: '/member-directory/', description: 'Connect with our member network' },
        { title: 'Events & Programs', url: '/events/', description: 'Upcoming workshops and seminars' }
    ];

    const filteredResults = searchData.filter(item => 
        item.title.toLowerCase().includes(query) || 
        item.description.toLowerCase().includes(query)
    );

    if (filteredResults.length === 0) {
        searchResults.innerHTML = '<p class="search-no-results">No results found</p>';
        return;
    }

    const resultsHTML = filteredResults.map(item => `
        <div class="search-result-item">
            <h4><a href="${item.url}">${item.title}</a></h4>
            <p>${item.description}</p>
        </div>
    `).join('');

    searchResults.innerHTML = resultsHTML;
}

// Mobile Menu Functions
function toggleMobileMenu() {
    const mobileMenu = document.getElementById('mobile-menu');
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    
    if (isMobileMenuOpen) {
        closeMobileMenu();
    } else {
        openMobileMenu();
    }
}

function openMobileMenu() {
    const mobileMenu = document.getElementById('mobile-menu');
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    
    if (mobileMenu) {
        mobileMenu.classList.add('active');
        isMobileMenuOpen = true;
        document.body.style.overflow = 'hidden';
    }

    if (mobileMenuBtn) {
        mobileMenuBtn.classList.add('active');
    }
}

function closeMobileMenu() {
    const mobileMenu = document.getElementById('mobile-menu');
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    
    if (mobileMenu) {
        mobileMenu.classList.remove('active');
        isMobileMenuOpen = false;
        document.body.style.overflow = '';
    }

    if (mobileMenuBtn) {
        mobileMenuBtn.classList.remove('active');
    }
}

// Tab Functions
function initializeTabs() {
    // Initialize any tab-related functionality
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');
    
    // Set initial state - first tab active if exists
    if (tabButtons.length > 0 && !activeTab) {
        const firstTab = tabButtons[0].getAttribute('data-tab');
        if (firstTab) {
            activeTab = firstTab;
            tabButtons[0].classList.add('active');
            const firstPanel = document.getElementById(`${firstTab}-panel`);
            if (firstPanel) {
                firstPanel.classList.add('active');
            }
        }
    }
}

function switchTab(tabName) {
    // React version behavior: toggle on/off like activeTab state
    const isCurrentlyActive = activeTab === tabName;
    
    // If clicking the same tab, toggle it off (set to null)
    if (isCurrentlyActive) {
        activeTab = null;
    } else {
        activeTab = tabName;
    }
    
    // Update tab buttons - remove all active states first
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.getAttribute('data-tab') === tabName && !isCurrentlyActive) {
            btn.classList.add('active');
        }
    });
    
    // Update tab panels - hide all first, then show active if any
    const tabPanels = document.querySelectorAll('.tab-panel');
    tabPanels.forEach(panel => {
        panel.classList.remove('active');
        if (panel.id === `${tabName}-panel` && !isCurrentlyActive) {
            panel.classList.add('active');
        }
    });
}

// Animation Functions
function initializeAnimations() {
    // Add animation classes to elements as they come into view
    const animatedElements = document.querySelectorAll('.animate-on-scroll');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });

    animatedElements.forEach(el => observer.observe(el));
}

// Counter Animation
function initializeCounters() {
    const counters = document.querySelectorAll('.stat-number');
    
    const animateCounter = (counter) => {
        const dataTarget = counter.getAttribute('data-target');
        
        // Skip animation if no data-target attribute or if it's not a number
        if (!dataTarget) {
            return;
        }
        
        const target = parseInt(dataTarget);
        
        // Skip animation for non-numeric values
        if (isNaN(target)) {
            return;
        }
        
        const increment = target / 100;
        let current = 0;
        
        const updateCounter = () => {
            current += increment;
            if (current < target) {
                counter.textContent = Math.floor(current);
                requestAnimationFrame(updateCounter);
            } else {
                counter.textContent = target;
            }
        };
        
        updateCounter();
    };

    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateCounter(entry.target);
                counterObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(counter => counterObserver.observe(counter));
}

// Scroll Reveal
function initializeScrollReveal() {
    const revealElements = document.querySelectorAll('.scroll-reveal, .scroll-reveal-left, .scroll-reveal-right, .scroll-reveal-scale');
    
    const revealObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                revealObserver.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.15,
        rootMargin: '0px 0px -50px 0px'
    });

    revealElements.forEach(el => revealObserver.observe(el));
}

// Newsletter Functions
function handleNewsletterSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const email = formData.get('email') || e.target.querySelector('input[type="email"]').value;
    
    if (!isValidEmail(email)) {
        showNotification('Please enter a valid email address', 'error');
        return;
    }
    
    // Mock API call - in real implementation, this would be an actual API
    showNotification('Thank you for subscribing! You will receive updates soon.', 'success');
    e.target.reset();
}

function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Video Functions
function handleVideoPlay(e) {
    e.preventDefault();
    
    // Mock video player - in real implementation, this would open an actual video
    showNotification('Video player would open here', 'info');
}

// Lightbox Functions
function openLightbox(imageSrc, title) {
    // Create lightbox modal
    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox-modal';
    lightbox.innerHTML = `
        <div class="lightbox-content">
            <button class="lightbox-close">&times;</button>
            <img src="${imageSrc}" alt="${title}" class="lightbox-image">
            <div class="lightbox-info">
                <h3>${title}</h3>
            </div>
        </div>
    `;
    
    document.body.appendChild(lightbox);
    document.body.style.overflow = 'hidden';
    
    // Add event listeners
    const closeBtn = lightbox.querySelector('.lightbox-close');
    closeBtn.addEventListener('click', closeLightbox);
    
    lightbox.addEventListener('click', function(e) {
        if (e.target === lightbox) {
            closeLightbox();
        }
    });
    
    // Animate in
    setTimeout(() => lightbox.classList.add('active'), 10);
}

function closeLightbox() {
    const lightbox = document.querySelector('.lightbox-modal');
    if (lightbox) {
        lightbox.classList.remove('active');
        setTimeout(() => {
            lightbox.remove();
            document.body.style.overflow = '';
        }, 300);
    }
}

// Notification System
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => notification.classList.add('show'), 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Scroll Handler
function handleScroll() {
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    
    // Header scroll effect
    const header = document.getElementById('header');
    if (header) {
        if (scrollTop > 100) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    }
    
    // Parallax effects for hero background
    const heroPattern = document.querySelector('.hero-pattern');
    if (heroPattern) {
        const offset = scrollTop * 0.5;
        heroPattern.style.transform = `translateY(${offset}px)`;
    }
}

// Keyboard Handler
function handleKeyDown(e) {
    // Escape key
    if (e.key === 'Escape') {
        if (isSearchOpen) {
            closeSearchModal();
        }
        if (isMobileMenuOpen) {
            closeMobileMenu();
        }
        closeLightbox();
    }
    
    // Search shortcut (Ctrl/Cmd + K)
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        openSearch();
    }
}

// Resize Handler
function handleResize() {
    // Close mobile menu on desktop
    if (window.innerWidth >= 768 && isMobileMenuOpen) {
        closeMobileMenu();
    }
}

// Routing Functions - DISABLED: Let Django handle all navigation
function handleRouting() {
    // DISABLED - Do not intercept link clicks
    // Let browser handle navigation normally (Django routing)
    // This was causing the issue where clicking required pressing ENTER
    return;
}

function navigateTo(path) {
    // Update browser history
    history.pushState(null, '', path);
    
    // Update current page
    currentPage = path;
    
    // Update active navigation
    updateActiveNavigation(path);
    
    // In a real implementation, this would load the appropriate page content
    // For now, we'll just show a notification
    showNotification(`Navigating to ${path}`, 'info');
}

function updateActiveNavigation(path) {
    const navLinks = document.querySelectorAll('.nav-link, .mobile-nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href === path || (path !== '/' && href.startsWith(path))) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// Handle browser back/forward
window.addEventListener('popstate', function() {
    const path = window.location.pathname;
    currentPage = path;
    updateActiveNavigation(path);
});

// Utility Functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Performance optimized scroll handler
const optimizedScrollHandler = throttle(handleScroll, 16);
window.addEventListener('scroll', optimizedScrollHandler);

// Navigation Dropdown Functionality
function initializeNavigationDropdowns() {
    // Prevent dropdown-only links from navigating
    const dropdownOnlyLinks = document.querySelectorAll('.nav-link.dropdown-only');
    dropdownOnlyLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            return false;
        });
    });

    // Enhanced mega menu functionality
    const navItems = document.querySelectorAll('.nav-item.has-dropdown');
    navItems.forEach(item => {
        const megaMenu = item.querySelector('.mega-menu');
        if (megaMenu) {
            let hoverTimeout;
            
            item.addEventListener('mouseenter', function() {
                clearTimeout(hoverTimeout);
                // Close other open menus
                document.querySelectorAll('.mega-menu').forEach(menu => {
                    if (menu !== megaMenu) {
                        menu.style.opacity = '0';
                        menu.style.visibility = 'hidden';
                        menu.style.transform = 'translateY(-10px)';
                    }
                });
                
                // Open current menu
                megaMenu.style.opacity = '1';
                megaMenu.style.visibility = 'visible';
                megaMenu.style.transform = 'translateY(0)';
                item.classList.add('active');
            });
            
            item.addEventListener('mouseleave', function() {
                hoverTimeout = setTimeout(() => {
                    megaMenu.style.opacity = '0';
                    megaMenu.style.visibility = 'hidden';
                    megaMenu.style.transform = 'translateY(-10px)';
                    item.classList.remove('active');
                }, 150);
            });

            // Keep menu open when hovering over it
            megaMenu.addEventListener('mouseenter', function() {
                clearTimeout(hoverTimeout);
            });

            megaMenu.addEventListener('mouseleave', function() {
                megaMenu.style.opacity = '0';
                megaMenu.style.visibility = 'hidden';
                megaMenu.style.transform = 'translateY(-10px)';
                item.classList.remove('active');
            });
        }
    });

    // Mobile menu functionality
    initializeMobileMenu();
}

function initializeMobileMenu() {
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (mobileMenuToggle && mobileMenu) {
        mobileMenuToggle.addEventListener('click', function() {
            mobileMenu.classList.toggle('active');
            this.classList.toggle('active');
        });

        // Close mobile menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!mobileMenu.contains(e.target) && !mobileMenuToggle.contains(e.target)) {
                mobileMenu.classList.remove('active');
                mobileMenuToggle.classList.remove('active');
            }
        });
    }
}

// Initialize navigation dropdowns
document.addEventListener('DOMContentLoaded', function() {
    // Delay initialization to ensure universal navigation is loaded
    setTimeout(() => {
        initializeNavigationDropdowns();
    }, 200);
});

// Sidebar Menu Functions
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.classList.toggle('active');
        // Prevent body scroll when sidebar is open
        if (sidebar.classList.contains('active')) {
            document.body.style.overflow = 'hidden';
        } else {
            document.body.style.overflow = '';
        }
    }
}

function closeSidebarMenu() {
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// Sidebar Dropdown Functions
function toggleSidebarDropdown(e) {
    e.preventDefault();
    e.stopPropagation();
    
    const button = e.target;
    const dropdown = button.parentElement;
    const dropdownContent = dropdown.querySelector('.sidebar-dropdown-content');
    
    if (dropdownContent) {
        dropdownContent.classList.toggle('active');
        button.classList.toggle('active');
    }
}

// Sidebar Nested Dropdown Functions (for REF events)
function toggleSidebarNestedDropdown(e) {
    e.preventDefault();
    e.stopPropagation();
    
    // Use currentTarget to ensure we always get the button element, not child elements like SVG
    const button = e.currentTarget;
    const nestedDropdown = button.parentElement;
    const nestedContent = nestedDropdown.querySelector('.sidebar-nested-content');
    
    if (nestedContent) {
        nestedContent.classList.toggle('active');
        button.classList.toggle('active');
    }
}

// Search functionality for mobile menu
function handleMobileSearch() {
    const searchInput = document.querySelector('.mobile-search-input');
    if (searchInput && searchInput.value.trim()) {
        // In a real implementation, this would perform actual search
        showNotification(`Searching for: ${searchInput.value}`, 'info');
        searchInput.value = '';
    }
}

// Add mobile search functionality
document.addEventListener('DOMContentLoaded', function() {
    const mobileSearchBtn = document.querySelector('.mobile-search-btn');
    const mobileSearchInput = document.querySelector('.mobile-search-input');
    
    if (mobileSearchBtn) {
        mobileSearchBtn.addEventListener('click', handleMobileSearch);
    }
    
    if (mobileSearchInput) {
        mobileSearchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                handleMobileSearch();
            }
        });
    }
});

// Export functions for external use
window.IChamber = {
    openSearch,
    closeSearchModal,
    toggleMobileMenu,
    toggleSidebar,
    closeSidebarMenu,
    switchTab,
    showNotification,
    navigateTo,
    initializeNavigationDropdowns
};