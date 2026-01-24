
// Universal Navigation System for IChamber
// This ensures consistent navigation across all pages

function createUniversalNavigation() {
    const navigationHTML = `
        <nav class="main-nav">
            <ul class="nav-list">
                <li class="nav-item home-nav">
                    <a href="/" class="nav-link">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right: 0.5rem;">
                            <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path>
                            <polyline points="9,22 9,12 15,12 15,22"></polyline>
                        </svg>
                        Home
                    </a>
                </li>
                <li class="nav-item">
                    <a href="/about/" class="nav-link">About</a>
                </li>
                <li class="nav-item has-dropdown">
                    <a href="javascript:void(0)" class="nav-link dropdown-only">
                        Platforms
                        <svg class="dropdown-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="6,9 12,15 18,9"></polyline>
                        </svg>
                    </a>
                    <div class="mega-menu">
                        <div class="mega-menu-content">
                            <div class="mega-menu-section">
                                <h3>Core Platforms</h3>
                                <ul>
                                    <li><a href="/platforms/brand-india/">Brand India</a></li>
                                    <li><a href="/platforms/exim/">EXIM Initiative</a></li>
                                    <li><a href="/platforms/healthcare/">Healthcare</a></li>
                                    <li><a href="/platforms/sustainability/">Sustainability</a></li>
                                </ul>
                            </div>
                            <div class="mega-menu-section">
                                <h3>Innovation & Technology</h3>
                                <ul>
                                    <li><a href="/platforms/technology/">Technology</a></li>
                                    <li><a href="/platforms/innovation/">Innovation Hub</a></li>
                                    <li><a href="/platforms/investments/">Investments</a></li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </li>
                <li class="nav-item has-dropdown">
                    <a href="javascript:void(0)" class="nav-link dropdown-only">
                        Programs
                        <svg class="dropdown-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="6,9 12,15 18,9"></polyline>
                        </svg>
                    </a>
                    <div class="mega-menu">
                        <div class="mega-menu-content">
                            <div class="mega-menu-section">
                                <h3>Training Programs</h3>
                                <ul>
                                    <li><a href="/programs/entrepreneurship/">Entrepreneurship</a></li>
                                    <li><a href="/rural-economic-forum/">Rural Economic Forum</a></li>
                                    <li><a href="/ref-2026-summit/">REF 2026 Summit</a></li>
                                </ul>
                            </div>
                            <div class="mega-menu-section">
                                <h3>Special Initiatives</h3>
                                <ul>
                                    <li><a href="/smart-sustainable-gaushala/">Smart Sustainable Gaushala</a></li>
                                    <li><a href="/india-health-dialogue/">India Health Dialogue</a></li>
                                    <li><a href="/india-investor-hub/">India Investor Hub</a></li>
                                    <li><a href="/project-one-future/">Project One Future</a></li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </li>
                <li class="nav-item">
                    <a href="/services/" class="nav-link">Services</a>
                </li>
                <li class="nav-item">
                    <a href="/events/" class="nav-link">Events</a>
                </li>
                <li class="nav-item">
                    <a href="/member-directory/" class="nav-link">Members</a>
                </li>
                <li class="nav-item">
                    <a href="/news/" class="nav-link">News</a>
                </li>
                <li class="nav-item">
                    <a href="/publications/" class="nav-link">Publications</a>
                </li>
            </ul>
        </nav>
    `;
    
    return navigationHTML;
}

function initializeUniversalNavigation() {
    // Find navigation container on any page
    const navContainer = document.querySelector('.main-nav');
    
    if (navContainer) {
        // Replace existing navigation with universal navigation
        navContainer.outerHTML = createUniversalNavigation();
    }
    
    // Initialize dropdown functionality after navigation is injected
    setTimeout(() => {
        if (window.IChamber && window.IChamber.initializeNavigationDropdowns) {
            window.IChamber.initializeNavigationDropdowns();
        } else {
            initializeNavigationDropdowns();
        }
        
        // Update active navigation based on current page
        updateActiveNavigation(window.location.pathname);
    }, 100);
}

function updateActiveNavigation(currentPath) {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        link.classList.remove('active');
        
        if (href === currentPath || 
           (currentPath !== '/' && href !== '/' && currentPath.startsWith(href))) {
            link.classList.add('active');
        }
    });
}

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializeUniversalNavigation();
});

// Export functions for external use
if (typeof window !== 'undefined') {
    window.UniversalNavigation = {
        init: initializeUniversalNavigation,
        updateActive: updateActiveNavigation,
        create: createUniversalNavigation
    };
}
