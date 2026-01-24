// Simple Client-Side Router for IChamber

class IChamberRouter {
    constructor() {
        this.routes = new Map();
        this.currentRoute = '/';
        this.isNavigating = false;
        
        // Initialize router
        this.init();
    }

    init() {
        // Handle initial page load
        this.handleLocationChange();
        
        // Handle browser navigation
        window.addEventListener('popstate', () => this.handleLocationChange());
        
        // Handle link clicks
        this.setupLinkHandlers();
    }

    // Add route configuration
    addRoute(path, handler) {
        this.routes.set(path, handler);
    }

    // Setup default routes
    setupDefaultRoutes() {
        // Home page
        this.addRoute('/', () => this.loadPage('home'));
        
        // About page
        this.addRoute('/about/', () => this.loadPage('about'));
        
        // Education page
        this.addRoute('/education/', () => this.loadPage('education'));
        
        // Platforms page
        this.addRoute('/platforms/', () => this.loadPage('platforms'));
        
        // Programs page
        this.addRoute('/programs/', () => this.loadPage('programs'));
        
        // Services page
        this.addRoute('/services/', () => this.loadPage('services'));
        
        // Events page
        this.addRoute('/events/', () => this.loadPage('events'));
        
        // Member directory
        this.addRoute('/member-directory/', () => this.loadPage('member-directory'));
        
        // News page
        this.addRoute('/news/', () => this.loadPage('news'));
        
        // Publications page
        this.addRoute('/publications/', () => this.loadPage('publications'));
        
        // Contact page
        this.addRoute('/contact/', () => this.loadPage('contact'));
        
        // Rural Economic Forum
        this.addRoute('/rural-economic-forum/', () => this.loadPage('rural-economic-forum'));
        
        // REF 2026 Summit
        this.addRoute('/ref-2026-summit/', () => this.loadPage('ref-2026-summit'));
        
        // Stories page
        this.addRoute('/stories/', () => this.loadPage('stories'));
        
        // Join page
        this.addRoute('/join/', () => this.loadPage('join'));
        
        // Centres page
        this.addRoute('/centres/', () => this.loadPage('centres'));
        
        // Meetings page
        this.addRoute('/meetings/', () => this.loadPage('meetings'));
        
        // Platform sub-pages
        this.addRoute('/platforms/policy-advocacy/', () => this.loadPage('platform-detail', { platform: 'policy-advocacy' }));
        this.addRoute('/platforms/certificate-origin/', () => this.loadPage('platform-detail', { platform: 'certificate-origin' }));
        this.addRoute('/platforms/foreign-collaboration/', () => this.loadPage('platform-detail', { platform: 'foreign-collaboration' }));
        this.addRoute('/platforms/msme-development/', () => this.loadPage('platform-detail', { platform: 'msme-development' }));
        
        // 404 page
        this.addRoute('/404/', () => this.loadPage('404'));
    }

    // Setup link click handlers
    setupLinkHandlers() {
        document.addEventListener('click', (e) => {
            const link = e.target.closest('a[href^="/"]');

            if (!link) return;

            const href = link.getAttribute('href');

            // Skip if external link or has target attribute
            if (link.getAttribute('target') || href.startsWith('http') || href.includes('#')) {
                return;
            }

            // DISABLED: Don't intercept ANY links - let Django handle ALL routing
            // This fixes the issue where clicking shows different content than direct URL access
            // e.preventDefault();
            // this.navigateTo(href);

            // FULLY DISABLED - All routes handled by Django server-side
            // if (this.routes.has(href)) {
            //     e.preventDefault();
            //     this.navigateTo(href);
            // }
            // Let browser handle all navigation normally (Django routing)
        });
    }

    // Navigate to a specific path
    navigateTo(path) {
        if (this.isNavigating || this.currentRoute === path) return;
        
        this.isNavigating = true;
        
        // Update browser history
        history.pushState({ path }, '', path);
        
        // Update current route
        this.currentRoute = path;
        
        // Handle the route
        this.handleRoute(path);
        
        // Update navigation state
        this.updateNavigation(path);
        
        this.isNavigating = false;
    }

    // Handle location change (back/forward buttons)
    handleLocationChange() {
        const path = window.location.pathname;
        this.currentRoute = path;
        this.handleRoute(path);
        this.updateNavigation(path);
    }

    // Handle route matching and execution
    handleRoute(path) {
        // Try exact match first
        if (this.routes.has(path)) {
            this.routes.get(path)();
            return;
        }

        // Try pattern matching for dynamic routes
        for (const [routePath, handler] of this.routes) {
            if (this.matchRoute(routePath, path)) {
                const params = this.extractParams(routePath, path);
                handler(params);
                return;
            }
        }

        // No route found - DO NOT redirect to 404
        // Let Django handle the routing instead
        // this.navigateTo('/404/');  // DISABLED - Django handles 404s
        console.log('No client-side route found for:', path, '- Using Django server-side routing');
    }

    // Simple route pattern matching
    matchRoute(pattern, path) {
        // Convert pattern to regex
        const regexPattern = pattern
            .replace(/\//g, '\\/')
            .replace(/:([^/]+)/g, '([^/]+)');
        
        const regex = new RegExp(`^${regexPattern}$`);
        return regex.test(path);
    }

    // Extract parameters from dynamic routes
    extractParams(pattern, path) {
        const patternParts = pattern.split('/');
        const pathParts = path.split('/');
        const params = {};
        
        for (let i = 0; i < patternParts.length; i++) {
            if (patternParts[i].startsWith(':')) {
                const paramName = patternParts[i].substring(1);
                params[paramName] = pathParts[i];
            }
        }
        
        return params;
    }

    // Update navigation active states
    updateNavigation(path) {
        const navLinks = document.querySelectorAll('.nav-link, .mobile-nav-link');
        
        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            
            if (href === path || (path !== '/' && path.startsWith(href))) {
                link.classList.add('active');
            } else {
                link.classList.remove('active');
            }
        });
    }

    // Load page content (simulated for now)
    loadPage(pageName, params = {}) {
        // Show loading state
        this.showPageLoading();
        
        // Simulate loading delay
        setTimeout(() => {
            this.hidePageLoading();
            this.renderPage(pageName, params);
        }, 300);
    }

    // Show page loading state
    showPageLoading() {
        const mainContent = document.getElementById('main-content');
        if (mainContent) {
            mainContent.classList.add('loading');
        }
    }

    // Hide page loading state
    hidePageLoading() {
        const mainContent = document.getElementById('main-content');
        if (mainContent) {
            mainContent.classList.remove('loading');
        }
    }

    // Render page content
    renderPage(pageName, params = {}) {
        const pageContent = this.getPageContent(pageName, params);
        const mainContent = document.getElementById('main-content');
        
        if (mainContent && pageContent) {
            // Fade out current content
            mainContent.style.opacity = '0';
            
            setTimeout(() => {
                mainContent.innerHTML = pageContent;
                
                // Reinitialize page-specific functionality
                this.initPageFunctionality(pageName);
                
                // Fade in new content
                mainContent.style.opacity = '1';
                
                // Scroll to top
                window.scrollTo({ top: 0, behavior: 'smooth' });
                
                // Update page title
                this.updatePageTitle(pageName);
                
            }, 150);
        }
    }

    // Get page content (in a real app, this would load from templates or API)
    getPageContent(pageName, params = {}) {
        const pages = {
            'home': this.getHomePageContent(),
            'about': this.getAboutPageContent(),
            'education': this.getEducationPageContent(),
            'platforms': this.getPlatformsPageContent(),
            'programs': this.getProgramsPageContent(),
            'services': this.getServicesPageContent(),
            'events': this.getEventsPageContent(),
            'member-directory': this.getMemberDirectoryPageContent(),
            'news': this.getNewsPageContent(),
            'publications': this.getPublicationsPageContent(),
            'contact': this.getContactPageContent(),
            'rural-economic-forum': this.getRuralEconomicForumPageContent(),
            'ref-2026-summit': this.getREF2026SummitPageContent(),
            'stories': this.getStoriesPageContent(),
            'join': this.getJoinPageContent(),
            'centres': this.getCentresPageContent(),
            'meetings': this.getMeetingsPageContent(),
            'platform-detail': this.getPlatformDetailPageContent(params),
            '404': this.get404PageContent()
        };
        
        return pages[pageName] || pages['404'];
    }

    // Page content templates (simplified versions)
    getHomePageContent() {
        // Return the current home page content (already loaded)
        return document.getElementById('main-content').innerHTML;
    }

    getAboutPageContent() {
        return `
            <section class="hero-section">
                <div class="hero-background">
                    <div class="hero-pattern"></div>
                    <div class="hero-gradient"></div>
                </div>
                <div class="hero-container">
                    <div class="hero-text-content">
                        <h1 class="hero-title">About IChamber</h1>
                        <p class="hero-description">
                            Learn about our mission, vision, and commitment to transforming India's economic landscape 
                            through innovative business platforms and strategic partnerships.
                        </p>
                        <div class="hero-actions">
                            <a href="/join/" class="btn btn-primary">Join Our Network</a>
                        </div>
                    </div>
                </div>
            </section>
            
            <section class="section-container">
                <div class="section-header">
                    <h2 class="section-title">Our Mission</h2>
                    <p class="section-description">
                        To catalyze economic growth and development across India by connecting businesses, 
                        facilitating trade, and driving innovation in rural and urban markets.
                    </p>
                </div>
            </section>
        `;
    }

    getPlatformsPageContent() {
        return `
            <section class="hero-section">
                <div class="hero-background">
                    <div class="hero-pattern"></div>
                    <div class="hero-gradient"></div>
                </div>
                <div class="hero-container">
                    <div class="hero-text-content">
                        <h1 class="hero-title">Business Platforms</h1>
                        <p class="hero-description">
                            Comprehensive business ecosystem connecting stakeholders across industries 
                            through specialized platforms and services.
                        </p>
                    </div>
                </div>
            </section>
            
            <section class="platform-partnership">
                <div class="section-container">
                    <div class="platforms-grid">
                        <div class="platform-card">
                            <div class="platform-icon">
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M12 2L2 7l10 5 10-5-10-5z"></path>
                                    <path d="M2 17l10 5 10-5"></path>
                                    <path d="M2 12l10 5 10-5"></path>
                                </svg>
                            </div>
                            <h3>Policy Advocacy Platform</h3>
                            <p>Government liaison services and policy impact analysis for industry representation</p>
                            <a href="/platforms/policy-advocacy/" class="platform-link">Learn More</a>
                        </div>
                        
                        <div class="platform-card">
                            <div class="platform-icon">
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <circle cx="12" cy="12" r="10"></circle>
                                    <path d="M9 12l2 2 4-4"></path>
                                </svg>
                            </div>
                            <h3>Certificate of Origin Services</h3>
                            <p>Digital and traditional COO services for export documentation and international trade</p>
                            <a href="/platforms/certificate-origin/" class="platform-link">Learn More</a>
                        </div>
                        
                        <div class="platform-card">
                            <div class="platform-icon">
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <circle cx="12" cy="12" r="10"></circle>
                                    <line x1="2" y1="12" x2="22" y2="12"></line>
                                    <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                                </svg>
                            </div>
                            <h3>Foreign Collaboration & Trade</h3>
                            <p>International business partnerships, trade fair participation and market facilitation</p>
                            <a href="/platforms/foreign-collaboration/" class="platform-link">Learn More</a>
                        </div>
                        
                        <div class="platform-card">
                            <div class="platform-icon">
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                                    <path d="M9 9h6v6H9z"></path>
                                </svg>
                            </div>
                            <h3>MSME Development Forum</h3>
                            <p>Micro, Small & Medium Enterprise financing, training and growth support programs</p>
                            <a href="/platforms/msme-development/" class="platform-link">Learn More</a>
                        </div>
                    </div>
                </div>
            </section>
        `;
    }

    get404PageContent() {
        return `
            <section class="hero-section">
                <div class="hero-background">
                    <div class="hero-pattern"></div>
                    <div class="hero-gradient"></div>
                </div>
                <div class="hero-container">
                    <div class="hero-text-content">
                        <h1 class="hero-title">404</h1>
                        <p class="hero-description">
                            The page you are looking for could not be found.
                        </p>
                        <div class="hero-actions">
                            <a href="/" class="btn btn-primary">Return Home</a>
                        </div>
                    </div>
                </div>
            </section>
        `;
    }

    // Initialize page-specific functionality
    initPageFunctionality(pageName) {
        // Reinitialize common functionality
        if (window.IChamber) {
            // Re-setup event listeners for new content
            setupEventListeners();
            initializeAnimations();
            initializeScrollReveal();
        }
        
        // Page-specific initialization
        switch (pageName) {
            case 'home':
                this.initHomePage();
                break;
            case 'platforms':
                this.initPlatformsPage();
                break;
            case 'about':
                this.initAboutPage();
                break;
            // Add more page-specific initializations as needed
        }
    }

    // Page-specific initialization methods
    initHomePage() {
        // Initialize home page specific functionality
        initializeTabs();
        initializeCounters();
    }

    initPlatformsPage() {
        // Initialize platforms page specific functionality
        console.log('Platforms page initialized');
    }

    initAboutPage() {
        // Initialize about page specific functionality
        console.log('About page initialized');
    }

    // Update page title
    updatePageTitle(pageName) {
        const titles = {
            'home': 'IChamber - Indian Chamber of Commerce',
            'about': 'About Us - IChamber',
            'education': 'Education - IChamber',
            'platforms': 'Business Platforms - IChamber',
            'programs': 'Programs - IChamber',
            'services': 'Services - IChamber',
            'events': 'Events - IChamber',
            'member-directory': 'Member Directory - IChamber',
            'news': 'News - IChamber',
            'publications': 'Publications - IChamber',
            'contact': 'Contact Us - IChamber',
            'rural-economic-forum': 'Rural Economic Forum - IChamber',
            'ref-2026-summit': 'REF 2026 Summit - IChamber',
            'stories': 'Stories - IChamber',
            'join': 'Join Us - IChamber',
            'centres': 'Centres - IChamber',
            'meetings': 'Meetings - IChamber',
            '404': 'Page Not Found - IChamber'
        };
        
        document.title = titles[pageName] || 'IChamber - Indian Chamber of Commerce';
    }

    // Additional page content methods would go here...
    getEducationPageContent() { return this.getGenericPageContent('Education', 'Educational programs and initiatives'); }
    getProgramsPageContent() { return this.getGenericPageContent('Programs', 'Training and development programs'); }
    getServicesPageContent() { return this.getGenericPageContent('Services', 'Business services and solutions'); }
    getEventsPageContent() { return this.getGenericPageContent('Events', 'Upcoming events and workshops'); }
    getMemberDirectoryPageContent() { return this.getGenericPageContent('Member Directory', 'Connect with our member network'); }
    getNewsPageContent() { return this.getGenericPageContent('News', 'Latest news and updates'); }
    getPublicationsPageContent() { return this.getGenericPageContent('Publications', 'Reports and research publications'); }
    getContactPageContent() { return this.getGenericPageContent('Contact Us', 'Get in touch with our team'); }
    getRuralEconomicForumPageContent() { return this.getGenericPageContent('Rural Economic Forum', 'Transforming rural India through economic innovation'); }
    getREF2026SummitPageContent() { return this.getGenericPageContent('REF 2026 Summit', 'Rural Economic Forum 2026 Summit'); }
    getStoriesPageContent() { return this.getGenericPageContent('Stories', 'Success stories and case studies'); }
    getJoinPageContent() { return this.getGenericPageContent('Join Us', 'Become part of our network'); }
    getCentresPageContent() { return this.getGenericPageContent('Centres', 'Regional centres and offices'); }
    getMeetingsPageContent() { return this.getGenericPageContent('Meetings', 'Board meetings and assemblies'); }

    getGenericPageContent(title, description) {
        return `
            <section class="hero-section">
                <div class="hero-background">
                    <div class="hero-pattern"></div>
                    <div class="hero-gradient"></div>
                </div>
                <div class="hero-container">
                    <div class="hero-text-content">
                        <h1 class="hero-title">${title}</h1>
                        <p class="hero-description">${description}</p>
                        <div class="hero-actions">
                            <a href="/" class="btn btn-primary">Back to Home</a>
                        </div>
                    </div>
                </div>
            </section>
        `;
    }

    getPlatformDetailPageContent(params) {
        const platform = params.platform;
        const platformTitles = {
            'policy-advocacy': 'Policy Advocacy Platform',
            'certificate-origin': 'Certificate of Origin Services',
            'foreign-collaboration': 'Foreign Collaboration & Trade',
            'msme-development': 'MSME Development Forum'
        };
        
        const title = platformTitles[platform] || 'Platform Details';
        
        return this.getGenericPageContent(title, `Detailed information about ${title}`);
    }
}

// Initialize router when DOM is ready
// DISABLED - Router was causing navigation issues
// The router was intercepting clicks and using pushState instead of actual navigation
// Django handles ALL routing server-side
// document.addEventListener('DOMContentLoaded', function() {
//     window.router = new IChamberRouter();
//     window.router.setupDefaultRoutes();
// });

// Export router for external use
window.IChamberRouter = IChamberRouter;